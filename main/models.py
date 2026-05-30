from django.db import models
from django.contrib.auth.models import User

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
    room_count = models.PositiveIntegerField(default=1)

    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    birth_date = models.DateField()

    email = models.EmailField()
    phone = models.CharField(max_length=15)
    national_id = models.CharField(max_length=10)

    salutation = models.CharField(max_length=5, choices=SALUTATION_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)
    is_canceled = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.first_name} {self.last_name} | {self.arrival}'


class Food(models.Model):
    type = models.CharField(max_length=50)
    image = models.ImageField(upload_to='images')
    price = models.PositiveIntegerField()
    description = models.TextField()

    def __str__(self):
        return self.type