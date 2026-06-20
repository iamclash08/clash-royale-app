from django.urls import path
from . import views

urlpatterns = [
    path('<str:tag>/suggest/', views.get_suggestion, name='get_suggestion'),
    path('<str:tag>/suggestions/', views.list_suggestions, name='list_suggestions'),
]