from django import forms
from django.core.exceptions import ValidationError
from .models import Donation, DonationRequest, NGO

class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ['category', 'food_name', 'quantity', 'prepared_at', 'expiry_time', 'pickup_address', 'image']
        widgets = {
            'prepared_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'expiry_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'pickup_address': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        prepared_at = cleaned_data.get('prepared_at')
        expiry_time = cleaned_data.get('expiry_time')

        if prepared_at and expiry_time and expiry_time <= prepared_at:
            raise ValidationError("Expiry time must be after the prepared time.")
        return cleaned_data

class DonationRequestForm(forms.ModelForm):
    class Meta:
        model = DonationRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }

class NGORegistrationForm(forms.ModelForm):
    class Meta:
        model = NGO
        fields = ['organization_name', 'registration_no', 'service_area', 'capacity']
