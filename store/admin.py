from django.contrib import admin
from .models import Category, Book, Cart, CartItem, Order, OrderItem, Review, Wishlist


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'price', 'category', 'is_featured', 'created_at']
    list_filter = ['category', 'is_featured', 'created_at']
    search_fields = ['title', 'author']
    list_editable = ['is_featured', 'price']
    
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('title', 'author', 'category')
        }),
        ('Chi tiết', {
            'fields': ('price', 'description', 'image', 'is_featured')
        }),
    )


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    verbose_name = 'Sản phẩm'
    verbose_name_plural = 'Các sản phẩm trong giỏ'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'get_total_price', 'get_total_items']
    search_fields = ['user__username']
    inlines = [CartItemInline]
    
    def get_total_items(self, obj):
        return obj.get_total_items()
    get_total_items.short_description = 'Số lượng'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['book', 'quantity', 'price']
    verbose_name = 'Sản phẩm'
    verbose_name_plural = 'Các sản phẩm trong đơn'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'full_name', 'phone', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['full_name', 'phone', 'user__username']
    list_editable = ['status']
    inlines = [OrderItemInline]
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Thông tin khách hàng', {
            'fields': ('user', 'full_name', 'phone', 'address')
        }),
        ('Thông tin đơn hàng', {
            'fields': ('total_price', 'status', 'created_at')
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['book__title', 'user__username', 'comment']
    readonly_fields = ['created_at']


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'book__title']
    readonly_fields = ['created_at']