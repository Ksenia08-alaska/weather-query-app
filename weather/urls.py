from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('history/', views.history, name='history'),
    path('export/', views.export_csv, name='export_csv'),
    path('health/', views.health_check, name='health'),
]