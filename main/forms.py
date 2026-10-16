from django import forms
from .models import Reservation

class ReservationForm(forms.ModelForm):
    
    class Meta:
        model = Reservation
        fields = '__all__'

                
# form without a model
# class ReservationForm(forms.Form):
#     pass