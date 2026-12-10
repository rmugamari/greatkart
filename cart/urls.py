from django.urls import path
from . import views

urlpatterns = [
    path('', views.cart, name='cart'),
    path('addcartitem/<str:product_id>/', views.add_cart_item, name='addcartitem'),
    path('removecartitem/<str:product_id>/<str:item_id>/', views.remove_cart_item, name='removecartitem'),
    path('deletecartitem/<str:product_id>/<str:item_id>/', views.delete_cart_item, name='deletecartitem'),
    path('checkout/', views.checkout, name='checkout'),
]