from django.urls import path
from . import views

urlpatterns = [
    path('placeorder/', views.placeorder, name='placeorder'),
    path('payment/', views.payment, name='payment'),
    path('ordercomplete/', views.ordercomplete, name='ordercomplete'),
]