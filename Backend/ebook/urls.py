
from django.urls import path
from . import views

urlpatterns = [

    # Public APIs
    path('', views.get_ebook, name='get_ebooks'),

    # Admin APIs
    path('add/', views.add_ebook, name='add_ebook'),

    path('update/<int:id>/', views.update_ebook),
    path('delete/<int:id>/', views.delete_ebook),

    # Ebook download
    path('<int:id>/download/', views.download_ebook),

    # Alternative update/delete URLs
    path('<int:id>/update/', views.update_ebook),
    path('<int:id>/delete/', views.delete_ebook),

    # Ebook details (keep this last)
    path('<int:id>/', views.get_ebook_detail, name='get_ebook_detail'),

]
