from django import forms
from django.core.exceptions import ValidationError
from .models import User

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm = forms.CharField(widget=forms.PasswordInput)
    
    # NGO fields
    organization_name = forms.CharField(max_length=200, required=False)
    registration_no = forms.CharField(max_length=100, required=False)
    capacity = forms.IntegerField(min_value=1, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'phone', 'address']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm = cleaned_data.get('confirm')

        if password and confirm and password != confirm:
            raise ValidationError("Passwords do not match.")
            
        role = cleaned_data.get('role')
        if role == 'ngo':
            org_name = cleaned_data.get('organization_name')
            reg_no = cleaned_data.get('registration_no')
            cap = cleaned_data.get('capacity')
            
            if not org_name:
                self.add_error('organization_name', "Organization Name is required for NGOs.")
            if not reg_no:
                self.add_error('registration_no', "Registration Number is required for NGOs.")
            if cap is None:
                self.add_error('capacity', "Capacity is required for NGOs.")

        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'address', 'profile_picture']

# To avoid circular import, we won't import NGO at top level if not needed, 
# but it's safe if we don't cause circular dependency.
# Actually, it's safer to just define the form conditionally or import it locally inside the view, 
# but let's just import it at the top as we did in views. Wait, forms.py doesn't depend on donations yet.
# Let's import NGO inside the form or file.
from donations.models import NGO
class NGOProfileForm(forms.ModelForm):
    class Meta:
        model = NGO
        fields = ['organization_name', 'registration_no', 'service_area', 'capacity']

