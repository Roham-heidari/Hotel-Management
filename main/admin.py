from django.contrib import admin
from .models import Room, Reservation, ContactUs


admin.site.register(Room)
admin.site.register(Reservation)
admin.site.register(ContactUs)
