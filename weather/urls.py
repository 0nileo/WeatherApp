from django.urls import path
from .views import weather_view, home_view

urlpatterns = [
    path('', home_view, name = 'home'),
    path('weather/', weather_view , name = 'weather'),
]