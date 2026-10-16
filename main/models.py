from django.db import models
from account.models import User
from decimal import Decimal


class Room(models.Model):
    type = models.CharField(max_length=50)
    number = models.IntegerField()
    area_by_meter = models.IntegerField()
    picture = models.ImageField(upload_to='images/')
    price = models.IntegerField()
    description = models.TextField()
    is_booked = models.BooleanField(default=False)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return f'Room {self.number} - {self.type}'
    

class Reservation(models.Model):

    SALUTATION_CHOICES = [
        ('Mr', 'Mr'),
        ('Mrs', 'Mrs'),
        ('Ms', 'Ms'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reservations')

    arrival = models.DateField()
    departure = models.DateField()

    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    birth_date = models.DateField()

    email = models.EmailField()
    phone = models.CharField(max_length=15)
    national_id = models.CharField(max_length=10)

    salutation = models.CharField(max_length=5, choices=SALUTATION_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)
    is_canceled = models.BooleanField(default=False)
    is_paid = models.BooleanField(default=False)

    canceled_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.first_name} {self.last_name} | {self.arrival}'
    

class Payment(models.Model):

    PAYMENT_METHODS = [
        ("card", "Credit/Debit Card"),
        ("paypal", "PayPal"),
        ("cash", "Cash"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("failed", "Failed"),
    ]

    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name="payment"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default="card"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    paid_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.email} - {self.status}"


class ContactUs(models.Model):
    first_name = models.CharField(max_length=50)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.first_name


class Wallet(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="wallet",
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} — ${self.balance}"


class WalletTransaction(models.Model):
    TYPE_CHOICES = [
        ("credit", "Credit"),
        ("debit", "Debit"),
    ]

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    reservation_id = models.PositiveIntegerField(null=True, blank=True)
    restaurant_order_id = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        sign = "+" if self.transaction_type == "credit" else "-"
        return f"{sign}${self.amount} | {self.description}"