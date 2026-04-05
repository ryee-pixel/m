from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
import qrcode
import io
import base64

from .models import Book, Category, Cart, CartItem, Order, OrderItem
from .forms import RegisterForm, CheckoutForm


def home(request):
    """Trang chủ"""
    featured_books = Book.objects.filter(is_featured=True)[:4]
    new_books = Book.objects.all()[:8]
    categories = Category.objects.all()
    
    context = {
        'featured_books': featured_books,
        'new_books': new_books,
        'categories': categories,
    }
    return render(request, 'home.html', context)


def book_list(request):
    """Danh sách sách với tìm kiếm và lọc"""
    books = Book.objects.all()
    categories = Category.objects.all()
    
    # Tìm kiếm theo tên
    search_query = request.GET.get('q', '')
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) | 
            Q(author__icontains=search_query)
        )
    
    # Lọc theo thể loại
    category_slug = request.GET.get('category', '')
    if category_slug:
        books = books.filter(category__slug=category_slug)
    
    # Phân trang
    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'search_query': search_query,
        'current_category': category_slug,
    }
    return render(request, 'books.html', context)


def book_detail(request, book_id):
    """Chi tiết sách"""
    book = get_object_or_404(Book, id=book_id)
    related_books = Book.objects.filter(category=book.category).exclude(id=book_id)[:4]
    
    context = {
        'book': book,
        'related_books': related_books,
    }
    return render(request, 'book_detail.html', context)


@login_required
def add_to_cart(request, book_id):
    """Thêm sách vào giỏ hàng"""
    book = get_object_or_404(Book, id=book_id)
    
    # Lấy hoặc tạo giỏ hàng cho user
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Kiểm tra sách đã có trong giỏ chưa
    cart_item, item_created = CartItem.objects.get_or_create(
        cart=cart,
        book=book,
        defaults={'quantity': 1}
    )
    
    if not item_created:
        # Nếu đã có, tăng số lượng
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f'Đã cập nhật số lượng "{book.title}" trong giỏ hàng!')
    else:
        messages.success(request, f'Đã thêm "{book.title}" vào giỏ hàng!')
    
    # Redirect về trang trước đó hoặc trang chi tiết sách
    return redirect(request.META.get('HTTP_REFERER', 'book_detail'), book_id=book_id)


@login_required
def cart_view(request):
    """Xem giỏ hàng"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    context = {
        'cart': cart,
    }
    return render(request, 'cart.html', context)


@login_required
def update_cart(request, item_id):
    """Cập nhật số lượng trong giỏ hàng"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'increase':
            cart_item.quantity += 1
            cart_item.save()
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()
                messages.info(request, 'Đã xóa sản phẩm khỏi giỏ hàng!')
                return redirect('cart')
        elif action == 'remove':
            cart_item.delete()
            messages.info(request, 'Đã xóa sản phẩm khỏi giỏ hàng!')
            return redirect('cart')
    
    return redirect('cart')


@login_required
def checkout(request):
    """Trang thanh toán"""
    cart = get_object_or_404(Cart, user=request.user)
    
    if cart.items.count() == 0:
        messages.warning(request, 'Giỏ hàng của bạn đang trống!')
        return redirect('cart')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Tạo đơn hàng
            order = Order.objects.create(
                user=request.user,
                full_name=form.cleaned_data['full_name'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                total_price=cart.get_total_price()
            )
            
            # Chuyển items từ cart sang order
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    book=item.book,
                    quantity=item.quantity,
                    price=item.book.price
                )
            
            # Xóa giỏ hàng
            cart.items.all().delete()
            
            # Chuyển đến trang QR thanh toán
            return redirect('payment_qr', order_id=order.id)
    else:
        # Pre-fill form với thông tin user
        initial_data = {
            'full_name': f'{request.user.first_name} {request.user.last_name}'.strip(),
        }
        form = CheckoutForm(initial=initial_data)
    
    context = {
        'form': form,
        'cart': cart,
    }
    return render(request, 'checkout.html', context)


@login_required
def payment_qr(request, order_id):
    """Hiển thị QR Code thanh toán"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Tạo nội dung QR Code
    qr_content = f"BookVersion - Don hang #{order.id} - {int(order.total_price)} VND"
    
    # Tạo QR Code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_content)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Chuyển sang base64 để hiển thị trong HTML
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    context = {
        'order': order,
        'qr_code': qr_base64,
    }
    return render(request, 'payment_qr.html', context)


@login_required
def confirm_payment(request, order_id):
    """Xác nhận đã thanh toán"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.status = 'paid'
    order.save()
    messages.success(request, 'Cảm ơn bạn đã mua hàng! Đơn hàng đang được xử lý.')
    return redirect('order_history')


@login_required
def cancel_order(request, order_id):
    """Hủy đơn hàng"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'pending':
        order.status = 'cancelled'
        order.save()
        messages.info(request, 'Đơn hàng đã được hủy.')
    return redirect('order_history')


@login_required
def order_history(request):
    """Lịch sử đơn hàng"""
    orders = Order.objects.filter(user=request.user)
    
    context = {
        'orders': orders,
    }
    return render(request, 'order_history.html', context)


def user_login(request):
    """Đăng nhập"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Chào mừng {user.username} quay trở lại!')
            
            # Redirect đến trang đã yêu cầu hoặc trang chủ
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
    
    return render(request, 'login.html')


def user_register(request):
    """Đăng ký tài khoản"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký thành công! Chào mừng bạn đến với BookVersion!')
            return redirect('home')
    else:
        form = RegisterForm()
    
    context = {
        'form': form,
    }
    return render(request, 'register.html', context)


def user_logout(request):
    """Đăng xuất"""
    logout(request)
    messages.info(request, 'Bạn đã đăng xuất!')
    return redirect('home')

# Them vao cuoi file store/views.py (truoc dong cuoi cung)

from .models import Review, Wishlist
from .forms import ProfileForm, ReviewForm, CustomPasswordChangeForm
from django.contrib.auth import update_session_auth_hash

# === TIM KIEM NHANH ===
def search(request):
    """Tim kiem nhanh tu navbar"""
    query = request.GET.get('q', '')
    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) | 
            Q(author__icontains=query)
        )
    else:
        books = Book.objects.none()
    
    context = {
        'books': books,
        'query': query,
    }
    return render(request, 'search_results.html', context)


# === QUAN LY TAI KHOAN ===
@login_required
def profile(request):
    """Trang quan ly tai khoan"""
    context = {
        'user': request.user,
    }
    return render(request, 'profile.html', context)


@login_required
def edit_profile(request):
    """Cap nhat thong tin ca nhan"""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cap nhat thong tin thanh cong!')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'edit_profile.html', context)


@login_required
def change_password(request):
    """Doi mat khau"""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Doi mat khau thanh cong!')
            return redirect('profile')
    else:
        form = CustomPasswordChangeForm(request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'change_password.html', context)


# Đánh giá sách
@login_required
def add_review(request, book_id):
    """Them danh gia sach"""
    book = get_object_or_404(Book, id=book_id)
    
    # Kiem tra da danh gia chua
    existing_review = Review.objects.filter(book=book, user=request.user).first()
    if existing_review:
        messages.warning(request, 'Ban da danh gia sach nay roi!')
        return redirect('book_detail', book_id=book_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            Review.objects.create(
                book=book,
                user=request.user,
                rating=form.cleaned_data['rating'],
                comment=form.cleaned_data['comment']
            )
            messages.success(request, 'Cam on ban da danh gia!')
            return redirect('book_detail', book_id=book_id)
    
    return redirect('book_detail', book_id=book_id)


@login_required
def delete_review(request, review_id):
    """Xóa đánh giá"""
    review = get_object_or_404(Review, id=review_id, user=request.user)
    book_id = review.book.id
    review.delete()
    messages.info(request, 'Đã xóa đánh giá!')
    return redirect('book_detail', book_id=book_id)


# === WISHLIST ===
@login_required
def wishlist(request):
    """Xem danh sách yêu thích"""
    wishlists = Wishlist.objects.filter(user=request.user)
    
    context = {
        'wishlists': wishlists,
    }
    return render(request, 'wishlist.html', context)


@login_required
def add_to_wishlist(request, book_id):
    """Thêm vào wishlist"""
    book = get_object_or_404(Book, id=book_id)
    
    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user,
        book=book
    )
    
    if created:
        messages.success(request, f'Đã thêm "{book.title}" vào danh sách yêu thích!')
    else:
        messages.info(request, f'"{book.title}" đã có trong danh sách yêu thích!')
    
    return redirect(request.META.get('HTTP_REFERER', 'book_detail'), book_id=book_id)


@login_required
def remove_from_wishlist(request, book_id):
    """xóa sách khỏi wishlist"""
    book = get_object_or_404(Book, id=book_id)
    Wishlist.objects.filter(user=request.user, book=book).delete()
    messages.info(request, f'đã xóa "{book.title}" khỏi danh sách yêu thích!')
    
    return redirect(request.META.get('HTTP_REFERER', 'wishlist'))

def book_detail(request, book_id):
    """chi tiết sách"""
    book = get_object_or_404(Book, id=book_id)
    related_books = Book.objects.filter(category=book.category).exclude(id=book_id)[:4]
    
    # Kiem tra user da danh gia chua
    user_reviewed = False
    if request.user.is_authenticated:
        user_reviewed = Review.objects.filter(book=book, user=request.user).exists()
    
    context = {
        'book': book,
        'related_books': related_books,
        'user_reviewed': user_reviewed,
    }
    return render(request, 'book_detail.html', context)