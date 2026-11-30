from django.contrib import admin

# Register your models here.

from .models import Category, ColorVariant, Order, OrderItem, Product, ProductImage, SizeVariant




admin.site.register(Category)

class ProductImageAdmin(admin.StackedInline):
    model =ProductImage

class ProductAdmin(admin.ModelAdmin):
    list_display = ['product_name' , 'price' ]
    inlines = [ProductImageAdmin]


@admin.register(ColorVariant)
class ColorVariantAdmin(admin.ModelAdmin):
    list_display = ['color_name' , 'price']
    model = ColorVariant

@admin.register(SizeVariant)
class SizeVariantAdmin(admin.ModelAdmin):
    list_display = ['size_name' , 'price']

    model = SizeVariant


admin.site.register(Product ,ProductAdmin)


admin.site.register(ProductImage)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_name', 'unit_price', 'quantity', 'size_name', 'color_name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('uid', 'customer_name', 'email', 'total', 'payment_method', 'payment_status', 'created_at')
    list_filter = ('payment_method', 'payment_status', 'created_at')
    search_fields = ('customer_name', 'email')
    readonly_fields = ('uid', 'created_at', 'updated_at')
    inlines = [OrderItemInline]