from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.contenttypes.models import ContentType
from .models import Room, Reservation, ContactUs, Payment
from datetime import datetime, date
from django.db.models import Sum
from decimal import Decimal

from .wallet_service import (
    get_or_create_wallet,
    credit_wallet,
    debit_wallet,
    InsufficientFunds,
)


def home_view(request):
    return render(request, "home.html")


def about_view(request):
    return render(request, "about.html")


def contact_view(request):
    if request.method == "POST":
        ContactUs.objects.create(
            first_name=request.POST.get("first_name"),
            email=request.POST.get("email"),
            message=request.POST.get("message"),
        )
        return render(
            request,
            "contact.html",
            {"success": "Your Message Sent Successfuly!"},
        )
    return render(request, "contact.html")


def room_list(request):
    rooms = Room.objects.all()
    return render(request, "room_list.html", {"rooms": rooms})


def room_detail(request, slug):
    room = Room.objects.get(slug=slug)
    return render(request, "room_detail.html", {"room": room})


def validate_arrival(room, arrival):
    return not Reservation.objects.filter(
        room=room,
        arrival=arrival,
        is_canceled=False,
    ).exists()


def cancel_res(request, pk):
    reservation = get_object_or_404(
        Reservation,
        id=pk,
        user=request.user,
    )


    room = reservation.room
    ct = ContentType.objects.get_for_model(reservation)
    refund_amount = Decimal("0.00")

    if reservation.is_paid:
        payment = Payment.objects.filter(
            reservation=reservation,
            status="paid",
        ).first()

        if payment:
            refund_amount = payment.amount
            credit_wallet(
                user=request.user,
                amount=refund_amount,
                description=f"Refund for canceled reservation #{reservation.id}",
                reservation_id=reservation.id,
            )
            payment.status = "refunded"
            payment.save(update_fields=["status"])

    reservation.is_canceled = True
    reservation.canceled_date = datetime.now()
    reservation.save()

    room.is_booked = False
    room.save()

    if refund_amount > 0:
        messages.success(
            request,
            f"Reservation canceled. ${refund_amount} refunded to your wallet.",
        )
    else:
        messages.success(
    request,
    f"Your {ct.model} #{reservation.id} was canceled."
)

    return redirect("dashboard")


def reserve_room(request, slug):
    if not request.user.is_authenticated:
        return redirect("login")

    room = get_object_or_404(Room, slug=slug)
    error = None

    if request.method == "POST":
        if validate_arrival(room, request.POST["arrival"]):
            reservation = Reservation.objects.create(
                user=request.user,
                room=room,
                arrival=request.POST.get("arrival"),
                departure=request.POST.get("departure"),
                first_name=request.POST.get("first_name"),
                last_name=request.POST.get("last_name"),
                birth_date=request.POST.get("birth_date"),
                email=request.POST.get("email"),
                phone=request.POST.get("phone"),
                national_id=request.POST.get("national_id"),
                salutation=request.POST.get("salutation"),
            )
            return redirect("payment", reservation_id=reservation.id)
        else:
            error = "This room is reserved for this date."

    return render(
        request,
        "reservation.html",
        {"room": room, "error": error},
    )


@login_required
def dashboard_view(request):
    noshow_count = _cancel_noshows_for_user(request.user)
    if noshow_count:
        messages.warning(
            request,
            f"{noshow_count} reservation(s) auto-canceled (no-show).",
        )

    active_reservations = Reservation.objects.filter(
        user=request.user,
        is_canceled=False,
    )
    canceled_reservations = Reservation.objects.filter(
        user=request.user,
        is_canceled=True,
    )
    payments = Payment.objects.filter(user=request.user, status="paid")
    total_paid = payments.aggregate(Sum("amount"))["amount__sum"] or 0
    recent_payments = payments.order_by("-created_at")[:5]

    wallet = get_or_create_wallet(request.user)

    context = {
        "active_reservations": active_reservations,
        "canceled_reservations": canceled_reservations,
        "recent_payments": recent_payments,
        "total_paid": total_paid,
        "wallet_balance": wallet.balance,
    }
    return render(request, "dashboard.html", context)


@login_required
def payment_view(request, reservation_id):
    reservation = get_object_or_404(
        Reservation,
        id=reservation_id,
        user=request.user,
    )

    if reservation.is_paid:
        messages.info(request, "This reservation is already paid.")
        return redirect("dashboard")

    nights = (reservation.departure - reservation.arrival).days
    if nights < 1:
        nights = 1

    total_price = nights * reservation.room.price
    wallet = get_or_create_wallet(request.user)

    return render(
        request,
        "payment.html",
        {
            "reservation": reservation,
            "nights": nights,
            "total_price": total_price,
            "wallet_balance": wallet.balance,
        },
    )


@login_required
@require_POST
def payment_success(request, reservation_id):
    reservation = get_object_or_404(
        Reservation,
        id=reservation_id,
        user=request.user,
    )

    if Payment.objects.filter(reservation=reservation, status="paid").exists():
        return redirect("dashboard")

    nights = (reservation.departure - reservation.arrival).days
    if nights < 1:
        nights = 1

    total_price = Decimal(str(nights * reservation.room.price))
    payment_method = request.POST.get("payment_method", "cash")

    if payment_method not in ("card", "cash", "wallet"):
        payment_method = "cash"


    if payment_method == "wallet":
        try:
            debit_wallet(
                user=request.user,
                amount=total_price,
                description=f"Payment for reservation #{reservation.id}",
                reservation_id=reservation.id,
            )
        except InsufficientFunds as e:
            messages.error(request, str(e))
            return redirect("payment", reservation_id=reservation.id)

    Payment.objects.create(
        reservation=reservation,
        user=request.user,
        amount=total_price,
        payment_method=payment_method,
        status="paid",
        paid_at=datetime.now(),
    )

    reservation.room.is_booked = True
    reservation.is_paid = True
    reservation.save()
    reservation.room.save()

    messages.success(request, "Payment successful!")
    return redirect("dashboard")


@login_required
def wallet_view(request):
    wallet = get_or_create_wallet(request.user)

    if request.method == "POST":
        amount_raw = request.POST.get("amount", "").strip()
        try:
            amount = Decimal(amount_raw)
            if amount <= 0:
                raise ValueError("Amount must be positive")
            if amount > Decimal("10000"):
                raise ValueError("Maximum top-up is $10000")
        except Exception:
            messages.error(request, "Please enter a valid amount.")
            return redirect("wallet")

        credit_wallet(
            user=request.user,
            amount=amount,
            description=f"Wallet top-up ${amount}",
        )
        messages.success(request, f"${amount} added to your wallet.")
        return redirect("wallet")

    transactions = wallet.transactions.all()[:50]
    return render(request, "wallet.html", {
        "wallet": wallet,
        "transactions": transactions,
    })


def _cancel_noshows_for_user(user):

    today = date.today()
    noshows = list(Reservation.objects.filter(
        user=user,
        is_canceled=False,
        arrival__lt=today,
    ))
    for reservation in noshows:
        if reservation.is_paid:
            payment = Payment.objects.filter(
                reservation=reservation,
                status="paid",
            ).first()
            if payment:
                refund = (payment.amount * Decimal("0.5")).quantize(Decimal("0.01"))
                credit_wallet(
                    user=user,
                    amount=refund,
                    description=f"No-show refund 50% for reservation #{reservation.id}",
                    reservation_id=reservation.id,
                )
                payment.status = "partial_refund"
                payment.save(update_fields=["status"])

        reservation.is_canceled = True
        reservation.canceled_date = datetime.now()
        reservation.save(update_fields=["is_canceled", "canceled_date"])
        room = reservation.room
        room.is_booked = False
        room.save(update_fields=["is_booked"])
    return len(noshows)


def cinema_view(request):
    return render(request, "cinema.html")


def pool_view(request):
    return render(request, "pool.html")


def gym_view(request):
    return render(request, "gym.html")


def game_view(request):
    return render(request, "game_zone.html")
