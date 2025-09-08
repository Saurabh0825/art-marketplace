
from django.contrib import admin
from .models import Artwork, CartItem, Order, OrderItem, OrderStatus, OrderStatusHistory
@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    list_display = ('id','title','price','created_at')
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id','user','artwork','quantity','added_at')
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user','total','status','created_at')
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id','order','artwork','quantity','price')
@admin.register(OrderStatus)
class OrderStatusAdmin(admin.ModelAdmin):
    list_display = ('id','name')
@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('id','order','status','changed_by','changed_at')
