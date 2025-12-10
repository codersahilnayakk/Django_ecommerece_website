from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Review, CartItem, Order, OrderItem, Payment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'image_preview', 'created_at']
    list_filter = ['category', 'created_at', 'stock']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'image_preview']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'stock')
        }),
        ('Image', {
            'fields': ('image', 'image_preview')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Preview'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['user__username', 'product__name', 'comment']
    list_editable = ['is_approved']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Review Details', {
            'fields': ('user', 'product', 'rating', 'comment', 'is_approved')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'product__name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['get_total_price']
    fields = ['product', 'quantity', 'price', 'get_total_price']

    def get_total_price(self, obj):
        if obj.pk:
            return f'${obj.get_total_price()}'
        return '-'
    get_total_price.short_description = 'Total'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'id', 'address', 'phone']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [OrderItemInline]
    fieldsets = (
        ('Order Information', {
            'fields': ('user', 'total_amount', 'status')
        }),
        ('Shipping Address', {
            'fields': ('address', 'city', 'state', 'zip_code', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'stripe_payment_id', 'amount', 'status', 'timestamp']
    list_filter = ['status', 'timestamp']
    search_fields = ['order__id', 'stripe_payment_id']
    readonly_fields = ['timestamp']
    fieldsets = (
        ('Payment Information', {
            'fields': ('order', 'stripe_payment_id', 'amount', 'status')
        }),
        ('Timestamp', {
            'fields': ('timestamp',)
        }),
    )


# Customize admin site
admin.site.site_header = 'Online Shopping Cart Admin'
admin.site.site_title = 'Shopping Cart Admin'
admin.site.index_title = 'Welcome to Shopping Cart Administration'



