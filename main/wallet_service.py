from decimal import Decimal
from django.db import transaction
from .models import Wallet, WalletTransaction


class InsufficientFunds(Exception):
    pass


def get_or_create_wallet(user):
    wallet, _ = Wallet.objects.get_or_create(user=user)
    return wallet


@transaction.atomic
def credit_wallet(user, amount, description, reservation_id=None, restaurant_order_id=None):
    amount = Decimal(str(amount))
    if amount <= 0:
        return get_or_create_wallet(user)

    wallet = get_or_create_wallet(user)
    wallet.balance = wallet.balance + amount
    wallet.save(update_fields=["balance", "updated_at"])

    WalletTransaction.objects.create(
        wallet=wallet,
        amount=amount,
        transaction_type="credit",
        description=description,
        reservation_id=reservation_id,
        restaurant_order_id=restaurant_order_id,
    )
    return wallet


@transaction.atomic
def debit_wallet(user, amount, description, reservation_id=None, restaurant_order_id=None):
    amount = Decimal(str(amount))
    if amount <= 0:
        return get_or_create_wallet(user)

    wallet = get_or_create_wallet(user)
    if wallet.balance < amount:
        raise InsufficientFunds(
            f"Insufficient balance. Need ${amount}, have ${wallet.balance}"
        )

    wallet.balance = wallet.balance - amount
    wallet.save(update_fields=["balance", "updated_at"])

    WalletTransaction.objects.create(
        wallet=wallet,
        amount=amount,
        transaction_type="debit",
        description=description,
        reservation_id=reservation_id,
        restaurant_order_id=restaurant_order_id,
    )
    return wallet
