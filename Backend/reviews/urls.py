from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_review, name='add_review'),
    path('<int:ebook_id>/', views.get_reviews, name='get_reviews'),
    path('update/<int:id>/', views.update_review, name='update_review'),
    path('delete/<int:id>/', views.delete_review, name='delete_review'),
]