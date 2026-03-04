from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    
    class Meta:
        model = Order
        fields = [
            'shipping_address',
            'shipping_city',
            'shipping_state',
            'shipping_phone',
        ]
        widgets = {
            'shipping_address': forms.Textarea(attrs={'rows': 3}),
        }
