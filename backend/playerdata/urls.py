from django.urls import path
from . import views

urlpatterns = [
    path('<str:tag>/', views.get_player, name='get_player'),
    path('<str:tag>/battles/', views.get_battles, name='get_battles'),
]