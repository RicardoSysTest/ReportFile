from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('import/', views.import_csv, name='import_csv'),
    path('edit/<int:pk>/', views.edit_result, name='edit_result'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),
    path('export/html/', views.export_html, name='export_html'),
]
