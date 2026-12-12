from django import forms
from .models import Order

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["surname", "firstname", "lastname", "phone", "email", "payment_method", "address"]
        labels = {
            "surname": "Прізвище",
            "firstname": "Ім'я",
            "lastname": "По батькові",
            "phone": "Телефон",
            "email": "Email",
            "payment_method": "Спосіб оплати",
            "address": "Адреса доставки",
        }
        widgets = {
            "phone": forms.TextInput(attrs={"placeholder": "0501234567"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "payment_method": forms.RadioSelect,
            "address": forms.TextInput(attrs={"placeholder": "Місто, вулиця, будинок або відділення НП"}),
        }
