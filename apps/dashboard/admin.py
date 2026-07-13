from django.contrib import admin
from .models import Car


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "category", "price_per_day", "status", "created_at")
    list_filter = ("status", "brand", "category")
    search_fields = ("name", "brand", "category")