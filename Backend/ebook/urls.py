from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_ebook),            # GET /api/ebooks/
    path('<int:id>/', views.get_ebook_details),   # GET /api/ebooks/1/
    path('add/', views.add_ebook),        # POST /api/ebooks/add/
    path('update/<int:id>/',views.update_ebook), # PUT,PATCH /api/ebooks/update/
    path('delete/<int:id>/',views.delete_ebook),
    path('<int:id>/download/', views.download_ebook), # GET /api/ebooks/1/download/

    
]