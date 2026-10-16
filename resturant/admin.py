from django.contrib import admin
from .models import Food, Cart, CartItem, Order, OrderItem, RestaurantPayment


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_available")
    list_filter = ("category", "is_available")
    search_fields = ("name", "description")
    list_editable = ("price", "is_available")


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "updated_at")
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("food", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_price", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "phone", "delivery_address")
    list_editable = ("status",)
    inlines = [OrderItemInline]
    readonly_fields = ("user", "total_price", "created_at")


@admin.register(RestaurantPayment)
class RestaurantPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "user", "amount", "payment_method", "status", "paid_at")
    list_filter = ("status", "payment_method")
    search_fields = ("order__id", "user__username")
