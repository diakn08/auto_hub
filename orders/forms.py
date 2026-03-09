from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    """Form for creating and editing orders"""
    
    class Meta:
        model = Order
        fields = ['car', 'order_type', 'delivery_cost', 'customs_cost']
        widgets = {
            'car': forms.Select(attrs={'class': 'form-control'}),
            'order_type': forms.Select(attrs={'class': 'form-control'}),
            'delivery_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'customs_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        from cars.models import Car
        # Keep list broad and validate availability in clean_car for better errors.
        self.fields['car'].queryset = Car.objects.exclude(seller=self.user)

    def clean_car(self):
        car = self.cleaned_data['car']
        if self.user and car.seller_id == self.user.id:
            raise forms.ValidationError('You cannot order your own car.')
        if car.status != 'available':
            raise forms.ValidationError('This car is no longer available.')
        return car
    
    def save(self, commit=True):
        order = super().save(commit=False)
        # Calculate total price
        order.total_price = order.car.price + order.delivery_cost + order.customs_cost
        if commit:
            order.save()
        return order


class ManagerOrderUpdateForm(forms.ModelForm):
    """Manager form for changing order and payment state with timeline note."""

    status_note = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Comment for buyer timeline'}),
    )

    class Meta:
        model = Order
        fields = ['status', 'payment_status', 'delivery_cost', 'customs_cost']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'payment_status': forms.Select(attrs={'class': 'form-control'}),
            'delivery_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'customs_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def save(self, commit=True):
        order = super().save(commit=False)
        order.total_price = order.car.price + order.delivery_cost + order.customs_cost
        note = self.cleaned_data.get('status_note', '').strip()
        if note:
            order._status_update_note = note  # consumed in Order.save()
        if commit:
            order.save()
        return order
