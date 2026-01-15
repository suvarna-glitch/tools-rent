from django.contrib import admin
from .models import CustomUser, Product, Booking, ToolItem

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'phone', 'is_staff')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_per_day', 'get_stock_count')
    
    def get_stock_count(self, obj):
        return obj.items.filter(is_active=True).count()
    get_stock_count.short_description = 'Stock Count'

@admin.register(ToolItem)
class ToolItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'serial_number', 'is_active')
    list_filter = ('product', 'is_active')
    search_fields = ('serial_number', 'product__name')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'tool_item', 'start_date', 'end_date', 'status')
    list_filter = ('status', 'start_date', 'end_date')
    search_fields = ('user__username', 'product__name', 'tool_item__serial_number')
    autocomplete_fields = ['tool_item']
