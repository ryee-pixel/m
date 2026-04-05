from django.urls import path
from . import views

urlpatterns = [
    # Trang chu
    path('', views.home, name='home'),
    
    # Tim kiem
    path('search/', views.search, name='search'),
    
    # Sach
    path('books/', views.book_list, name='book_list'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    
    # Danh gia
    path('book/<int:book_id>/review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    
    # Wishlist
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/add/<int:book_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:book_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    
    # Gio hang
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    
    # Thanh toan
    path('checkout/', views.checkout, name='checkout'),
    path('payment/<int:order_id>/', views.payment_qr, name='payment_qr'),
    path('payment/<int:order_id>/confirm/', views.confirm_payment, name='confirm_payment'),
    path('payment/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    
    # Don hang
    path('orders/', views.order_history, name='order_history'),
    
    # Tai khoan
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/password/', views.change_password, name='change_password'),
    
    # Authentication
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
]