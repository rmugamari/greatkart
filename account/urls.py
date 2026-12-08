from django.urls import path
from . import views

urlpatterns =[
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('forgotpassword/', views.forgotpassword, name='forgotpassword'),
    path('resetpasswordvalidate/<uidb64>/<token>/', views.resetpasswordvalidate, name='resetpasswordvalidate'),
    path('resetpassword/', views.resetpassword, name='resetpassword'),
]