from django.contrib import admin
from .models import Order, OrderStatusUpdate


class OrderStatusUpdateInline(admin.TabularInline):
    model = OrderStatusUpdate
    extra = 0
    can_delete = False
    readonly_fields = ('status', 'payment_status', 'note', 'created_at')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'car', 'order_type', 'total_price', 'status', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_status', 'order_type')
    search_fields = ('buyer__username', 'car__brand', 'car__model')
    inlines = [OrderStatusUpdateInline]
