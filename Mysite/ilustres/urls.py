from django.urls import path
from . import views

app_name = "ilustres"
urlpatterns = [
    path("", views.index, name="index"),
]