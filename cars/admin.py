from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Car, CarImage, CarReport

class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 1

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_verified', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Fields', {'fields': ('role', 'phone', 'is_verified')}),
    )

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model', 'year', 'price', 'seller', 'status', 'created_at')
    list_filter = ('status', 'engine_type', 'transmission', 'brand')
    search_fields = ('brand', 'model', 'vin', 'description')
    inlines = [CarImageInline]

admin.site.register(CarReport)