from django.urls import path, include
from rest_framework import routers
from . import views

app_name = "ilustres"
router = routers.DefaultRouter()
router.register(r'ilustres', views.IlustresViewSet)

urlpatterns = [
    path("", views.index, name="index"),
    path("agregar/", views.agregar, name="agregar"),
    path("<int:pk>/editar/", views.editar, name="editar"),
    path("<int:pk>/eliminar/", views.eliminar, name="eliminar"),
    path("api/", include(router.urls)),
]