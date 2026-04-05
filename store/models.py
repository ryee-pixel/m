from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    """Model thể loại sách"""
    name = models.CharField(max_length=100, verbose_name='Tên thể loại')
    slug = models.SlugField(unique=True)
    
    class Meta:
        verbose_name = 'Thể loại'
        verbose_name_plural = 'Thể loại'
    
    def __str__(self):
        return self.name


class Book(models.Model):
    """Model sách"""
    title = models.CharField(max_length=200, verbose_name='Tên sách')
    author = models.CharField(max_length=100, verbose_name='Tác giả')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Giá')
    description = models.TextField(verbose_name='Mô tả')
    image = models.ImageField(upload_to='books/', verbose_name='Ảnh bìa')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, 
                                  related_name='books', verbose_name='Thể loại')
    is_featured = models.BooleanField(default=False, verbose_name='Nổi bật')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    
    class Meta:
        verbose_name = 'Sách'
        verbose_name_plural = 'Sách'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Cart(models.Model):
    """Model giỏ hàng"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, 
                                 related_name='cart', verbose_name='Người dùng')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    
    class Meta:
        verbose_name = 'Giỏ hàng'
        verbose_name_plural = 'Giỏ hàng'
    
    def __str__(self):
        return f'Giỏ hàng của {self.user.username}'
    
    def get_total_price(self):
        """Tính tổng tiền giỏ hàng"""
        return sum(item.get_subtotal() for item in self.items.all())
    
    def get_total_items(self):
        """Đếm tổng số lượng sản phẩm"""
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """Model sản phẩm trong giỏ hàng"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, 
                              related_name='items', verbose_name='Giỏ hàng')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='Sách')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Số lượng')
    
    class Meta:
        verbose_name = 'Sản phẩm trong giỏ'
        verbose_name_plural = 'Sản phẩm trong giỏ'
    
    def __str__(self):
        return f'{self.quantity} x {self.book.title}'
    
    def get_subtotal(self):
        """Tính thành tiền"""
        return self.book.price * self.quantity


class Order(models.Model):
    """Model đơn hàng"""
    STATUS_CHOICES = [
        ('pending', 'Chờ thanh toán'),
        ('paid', 'Đã thanh toán'),
        ('cancelled', 'Đã hủy'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, 
                              related_name='orders', verbose_name='Người dùng')
    full_name = models.CharField(max_length=100, verbose_name='Họ tên')
    phone = models.CharField(max_length=15, verbose_name='Số điện thoại')
    address = models.TextField(verbose_name='Địa chỉ')
    total_price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name='Tổng tiền')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, 
                               default='pending', verbose_name='Trạng thái')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    
    class Meta:
        verbose_name = 'Đơn hàng'
        verbose_name_plural = 'Đơn hàng'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Đơn hàng #{self.id} - {self.user.username}'


class OrderItem(models.Model):
    """Model sản phẩm trong đơn hàng"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, 
                               related_name='items', verbose_name='Đơn hàng')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='Sách')
    quantity = models.PositiveIntegerField(verbose_name='Số lượng')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Giá')
    
    class Meta:
        verbose_name = 'Sản phẩm trong đơn'
        verbose_name_plural = 'Sản phẩm trong đơn'
    
    def __str__(self):
        return f'{self.quantity} x {self.book.title}'
    
    def get_subtotal(self):
        return self.price * self.quantity


class Review(models.Model):
    """Model đánh giá sách"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, 
                              related_name='reviews', verbose_name='Sách')
    user = models.ForeignKey(User, on_delete=models.CASCADE, 
                              related_name='reviews', verbose_name='Người dùng')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], 
                                  verbose_name='Số sao')
    comment = models.TextField(verbose_name='Bình luận')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày tạo')
    
    class Meta:
        verbose_name = 'Đánh giá'
        verbose_name_plural = 'Đánh giá'
        ordering = ['-created_at']
        unique_together = ['book', 'user']
    
    def __str__(self):
        return f'{self.user.username} - {self.book.title} - {self.rating} sao'


class Wishlist(models.Model):
    """Model danh sách yêu thích"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, 
                              related_name='wishlists', verbose_name='Người dùng')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, 
                              related_name='wishlists', verbose_name='Sách')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày thêm')
    
    class Meta:
        verbose_name = 'Yêu thích'
        verbose_name_plural = 'Yêu thích'
        unique_together = ['user', 'book']
    
    def __str__(self):
        return f'{self.user.username} - {self.book.title}'