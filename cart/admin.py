from django.contrib import admin
from .models import Cart, CartItem
# Register your models here.


class CartItemManager(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'created', 'is_active')

class CartManager(admin.ModelAdmin):
    list_display = ('key', 'created')

admin.site.register(CartItem, CartItemManager)
admin.site.register(Cart, CartManager)
