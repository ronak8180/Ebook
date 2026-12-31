from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_payment),
    path('verify/', views.verify_payment),
    path('failed/', views.fail_payment, name='fail_payment'),
    path('webhook/', views.razorpay_webhook, name='razorpay_webhook'),

    
]