from django.db import models
from django.conf import settings


class Order(models.Model):
    ORDER_TYPES = [
        ('local', 'Local'),
        ('import', 'Import'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    car = models.ForeignKey('cars.Car', on_delete=models.CASCADE)
    order_type = models.CharField(max_length=10, choices=ORDER_TYPES)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    customs_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.buyer.username} - {self.car.model} - {self.order_type}"

    @property
    def tracking_progress(self):
        progress_map = {
            'pending': 20,
            'processing': 60,
            'completed': 100,
            'cancelled': 100,
        }
        return progress_map.get(self.status, 20)

    @property
    def status_theme(self):
        status_map = {
            'pending': 'pending',
            'processing': 'active',
            'completed': 'success',
            'cancelled': 'danger',
        }
        return status_map.get(self.status, 'pending')

    @property
    def status_note(self):
        note_map = {
            'pending': 'Заявка получена, ожидаем оплату и подтверждение.',
            'processing': 'Авто готовится к выдаче или доставке.',
            'completed': 'Заказ завершен. Спасибо за покупку!',
            'cancelled': 'Заказ отменен. Можно выбрать другое авто.',
        }
        return note_map.get(self.status, '')

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        previous = None
        if not is_new:
            previous = Order.objects.filter(pk=self.pk).values('status', 'payment_status').first()

        super().save(*args, **kwargs)

        if is_new:
            OrderStatusUpdate.objects.create(
                order=self,
                status=self.status,
                payment_status=self.payment_status,
                note='Заказ создан.',
            )
            return

        if previous and (previous['status'] != self.status or previous['payment_status'] != self.payment_status):
            auto_note_map = {
                'pending': 'Ожидаем подтверждение от менеджера.',
                'processing': 'Заказ взят в работу.',
                'completed': 'Авто передано покупателю.',
                'cancelled': 'Заказ отменен.',
            }
            custom_note = getattr(self, '_status_update_note', None)
            OrderStatusUpdate.objects.create(
                order=self,
                status=self.status,
                payment_status=self.payment_status,
                note=auto_note_map.get(self.status, '') if custom_note is None else custom_note,
            )
            if hasattr(self, '_status_update_note'):
                delattr(self, '_status_update_note')


class OrderStatusUpdate(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_updates')
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    payment_status = models.CharField(max_length=20, choices=Order.PAYMENT_STATUS)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.order_id}: {self.status}/{self.payment_status}'
