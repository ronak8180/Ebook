from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_wishlist),
    path('', views.get_wishlist),
    path('remove/<int:id>/', views.remove_wishlist),
]