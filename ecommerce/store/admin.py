from django.contrib import admin
from django.utils.html import format_html

from .models import Product, Cart, CartItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'category', 'price', 'stock_quantity',
        'rating', 'is_featured', 'created_at',
    )
    search_fields = ('name', 'description')
    list_filter = ('category', 'is_featured')
    list_editable = ('price', 'stock_quantity', 'is_featured')
    readonly_fields = ('image_preview',)
    fieldsets = (
        ('Product details', {
            'fields': ('name', 'category', 'description'),
        }),
        ('Pricing and stock', {
            'fields': ('price', 'stock_quantity', 'rating', 'review_count', 'is_featured'),
        }),
        ('Product image', {
            'fields': ('image', 'image_preview', 'image_url'),
            'description': (
                'Upload a JPG, PNG, or WebP image to use it on the storefront. '
                'The optional image URL is only used when no file is uploaded.'
            ),
        }),
    )

    @admin.display(description='Current image')
    def image_preview(self, obj):
        if not obj or not obj.pk:
            return 'Save the product, then upload an image to preview it.'
        src = obj.display_image
        if not src:
            return 'No image uploaded or linked yet.'
        return format_html(
            '<img src="{}" alt="" style="max-width: 260px; max-height: 180px; '
            'border-radius: 10px; object-fit: cover; border: 1px solid #ddd;">',
            src,
        )


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity')
