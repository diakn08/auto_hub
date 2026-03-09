from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Car, CarImage


class CustomUserCreationForm(UserCreationForm):
    """Custom user creation form that works with CustomUser model"""
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    role = forms.ChoiceField(choices=[
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
    ])

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone', 'role')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data.get('phone', '')
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class CarForm(forms.ModelForm):
    """Form for creating and editing car listings"""
    
    class Meta:
        model = Car
        fields = ['brand', 'model', 'year', 'mileage', 'price', 'vin', 
                  'engine_type', 'transmission', 'country', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'min': 1900, 'max': 2030, 'class': 'form-control'}),
            'mileage': forms.NumberInput(attrs={'min': 0, 'class': 'form-control'}),
            'brand': forms.TextInput(attrs={'class': 'form-control'}),
            'model': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'min': 0, 'step': '0.01', 'class': 'form-control'}),
            'vin': forms.TextInput(attrs={'class': 'form-control', 'maxlength': '17'}),
            'engine_type': forms.Select(attrs={'class': 'form-control'}),
            'transmission': forms.Select(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CarImageForm(forms.ModelForm):
    """Form for uploading car images"""
    
    class Meta:
        model = CarImage
        fields = ['image', 'is_primary']
        widgets = {
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
