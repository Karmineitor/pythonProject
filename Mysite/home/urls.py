from django.urls import path

from . import views

app_name = 'home'
urlpatterns = [
    path("", views.home, name="default_home"),
    path("home/", views.home, name="default_home"),
]