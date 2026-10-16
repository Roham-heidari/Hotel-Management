from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from decimal import Decimal

from .models import Food, Order, OrderItem, RestaurantPayment
from main.wallet_service import get_or_create_wallet, debit_wallet, InsufficientFunds
from main.models import Reservation
from datetime import date


def _get_session_cart(request):
    """Return cart dict from session: {food_id_str: quantity}"""
    return request.session.get("cart", {})


def _save_session_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def _build_cart_items(cart):
    """
    Build list of cart item dicts from session cart.
    Returns (cart_items, total_price)
    """
    cart_items = []
    total_price = Decimal("0")

    for food_id, quantity in cart.items():
        try:
            food = Food.objects.get(id=int(food_id), is_available=True)
        except (Food.DoesNotExist, ValueError, TypeError):
            continue

        quantity = int(quantity)
        if quantity <= 0:
            continue

        subtotal = food.price * quantity
        total_price += subtotal

        cart_items.append({
            "food": food,
            "quantity": quantity,
            "subtotal": subtotal,
            "total_price": subtotal,
        })

    return cart_items, total_price


def menu_view(request):
    category = request.GET.get("category")
    foods = Food.objects.filter(is_available=True)

    if category:
        foods = foods.filter(category=category)

    context = {
        "foods": foods,
        "selected_category": category,
    }
    return render(request, "restaurant_menu.html", context)


@require_POST
def update_cart(request):
    """
    Session-based cart.
    POST: food_id, action (add|increase|decrease|delete), optional next
    """
    food_id = request.POST.get("food_id")
    action = request.POST.get("action", "add")

    if not food_id:
        messages.error(request, "Invalid request.")
        return redirect("restaurant")

    # Validate food exists
    food = get_object_or_404(Food, id=food_id, is_available=True)

    cart = _get_session_cart(request)
    key = str(food.id)

    if key not in cart:
        cart[key] = 0

    if action in ("add", "increase"):
        cart[key] = cart.get(key, 0) + 1
        messages.success(request, f"{food.name} added to cart.")

    elif action == "decrease":
        cart[key] = cart.get(key, 0) - 1
        if cart[key] <= 0:
            del cart[key]
        messages.info(request, f"{food.name} quantity updated.")

    elif action == "delete":
        if key in cart:
            del cart[key]
        messages.info(request, f"{food.name} removed from cart.")

    _save_session_cart(request, cart)

    next_url = request.POST.get("next") or "cart"
    return redirect(next_url)


def cart_view(request):
    cart = _get_session_cart(request)
    cart_items, total_price = _build_cart_items(cart)

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
    }
    return render(request, "restaurant_cart.html", context)


@login_required
def checkout_view(request):
    cart = _get_session_cart(request)
    cart_items, total_price = _build_cart_items(cart)

    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect("restaurant")

    if request.method == "POST":
        delivery_address = request.POST.get("delivery_address", "").strip()
        phone = request.POST.get("phone", "").strip()
        notes = request.POST.get("notes", "").strip()

        if not delivery_address or not phone:
            messages.error(request, "Delivery address and phone are required.")
            return render(request, "restaurant_checkout.html", {
                "cart_items": cart_items,
                "total_price": total_price,
            })

        # Create Order
        order = Order.objects.create(
            user=request.user,
            total_price=total_price,
            delivery_address=delivery_address,
            phone=phone,
            notes=notes,
            status="pending",
        )

        # Create OrderItems from session cart
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                food=item["food"],
                quantity=item["quantity"],
                price=item["food"].price,
            )

        # Clear session cart
        _save_session_cart(request, {})

        return redirect(f"/resturant/payment/{order.id}/")

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
    }
    return render(request, "restaurant_checkout.html", context)


@login_required
def checkout_res_view(request):
    cart = _get_session_cart(request)
    cart_items, total_price = _build_cart_items(cart)

    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect("restaurant")

    reservation = (
        Reservation.objects.filter(
            user=request.user,
            is_canceled=False,
            is_paid=True,
            arrival__lte=date.today(),
            departure__gte=date.today(),
        )
        .select_related("room")
        .first()
    )

    if request.method == "POST":
        if not reservation:
            messages.error(request, "No active reservation found.")
            return redirect("checkout")

        delivery_time = request.POST.get("delivery_time", "").strip()
        notes = request.POST.get("notes", "").strip()

        if not delivery_time:
            messages.error(request, "Please select a delivery time.")
            return render(request, "restaurant_checkout_guest.html", {
                "cart_items": cart_items,
                "total_price": total_price,
                "reservation": reservation,
            })

        delivery_address = f"Room {reservation.room.number}"
        phone = reservation.phone
        full_notes = f"Delivery time: {delivery_time}"
        if notes:
            full_notes = f"{full_notes} | {notes}"

        order = Order.objects.create(
            user=request.user,
            total_price=total_price,
            delivery_address=delivery_address,
            phone=phone,
            notes=full_notes,
            status="pending",
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                food=item["food"],
                quantity=item["quantity"],
                price=item["food"].price,
            )

        _save_session_cart(request, {})
        return redirect(f"/resturant/payment/{order.id}/")

    return render(request, "restaurant_checkout_guest.html", {
        "cart_items": cart_items,
        "total_price": total_price,
        "reservation": reservation,
    })

@login_required
def payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if hasattr(order, "payment") and order.payment.status == "paid":
        messages.info(request, "This order has already been paid.")
        return redirect(f"/resturant/payment/success/{order.id}/")

    wallet = get_or_create_wallet(request.user)

    if request.method == "POST":
        payment_method = request.POST.get("payment_method", "cash")

        if payment_method not in ["card", "cash", "wallet"]:
            messages.error(request, "Invalid payment method.")
            return render(request, "restaurant_payment.html", {
                "order": order,
                "wallet_balance": wallet.balance,
            })

        # پرداخت با کیف پول
        if payment_method == "wallet":
            try:
                debit_wallet(
                    user=request.user,
                    amount=order.total_price,
                    description=f"Payment for restaurant order #{order.id}",
                    restaurant_order_id=order.id,
                )
            except InsufficientFunds as e:
                messages.error(request, str(e))
                return render(request, "restaurant_payment.html", {
                    "order": order,
                    "wallet_balance": wallet.balance,
                })

        payment, created = RestaurantPayment.objects.get_or_create(
            order=order,
            defaults={
                "user": request.user,
                "amount": order.total_price,
                "payment_method": payment_method,
                "status": "paid",
            },
        )

        if not created:
            payment.payment_method = payment_method
            payment.status = "paid"
            payment.save()

        order.status = "preparing"
        order.save()

        messages.success(request, "Payment successful!")
        return redirect(f"/resturant/payment/success/{order.id}/")

    return render(request, "restaurant_payment.html", {
        "order": order,
        "wallet_balance": wallet.balance,
    })


@login_required
def payment_success_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "restaurant_payment_success.html", {"order": order})


@login_required
def orders_view(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items__food", "payment")
        .order_by("-created_at")
    )
    return render(request, "restaurant_orders.html", {"orders": orders})
