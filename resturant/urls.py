from django.urls import path
from . import views

urlpatterns = [
    path("", views.menu_view, name="restaurant"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/update/", views.update_cart, name="update-cart"),
    path("checkout/", views.checkout_view, name="checkout"),
    path("checkout/room/", views.checkout_res_view, name="checkout-res"),
    path("payment/<int:order_id>/", views.payment_view, name="restaurant-payment"),
    path("payment/success/<int:order_id>/", views.payment_success_view, name="restaurant-payment-success"),
    path("orders/", views.orders_view, name="orders"),
]
