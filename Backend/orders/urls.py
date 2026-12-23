from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_order),
    path('', views.get_orders),
    path('<int:id>/', views.get_order_details),
]