from django.urls import path
from . import views

urlpatterns = [
    path('<str:tag>/report/', views.generate_report, name='generate_report'),
    path('reports/', views.list_reports, name='list_reports'),
    path('reports/<int:report_id>/', views.get_report, name='get_report'),
]