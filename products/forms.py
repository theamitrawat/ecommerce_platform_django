from django import forms

from .models import Order


class CheckoutForm(forms.Form):
    customer_name = forms.CharField(
        label='Full name',
        max_length=200,
        widget=forms.TextInput(attrs={'autocomplete': 'name', 'placeholder': 'Your full name'}),
    )
    email = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'you@example.com'}),
    )
    shipping_address = forms.CharField(
        label='Delivery address',
        max_length=1000,
        widget=forms.Textarea(attrs={
            'autocomplete': 'street-address',
            'placeholder': 'Street, city, postal code',
            'rows': 3,
        }),
    )
    payment_method = forms.ChoiceField(
        label='Payment method',
        choices=Order.PaymentMethod.choices,
        widget=forms.RadioSelect,
        initial=Order.PaymentMethod.DEMO,
    )
