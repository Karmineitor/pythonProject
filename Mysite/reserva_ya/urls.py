from django.urls import path
from . import views

app_name = 'reserva_ya'

urlpatterns = [
    path('', views.index, name='index'),
    path('alta/', views.alta_negocio, name='alta_negocio'),
    path('buscar/', views.buscar_negocio, name='buscar_negocio'),
    path('<slug:slug>/editar/', views.editar_negocio, name='editar_negocio'),
    path('<slug:slug>/', views.detalle_negocio, name='detalle_negocio'),
    path('<slug:slug>/horarios/', views.obtener_horarios, name='obtener_horarios'),
    path('<slug:slug>/reservar/', views.crear_reservacion, name='crear_reservacion'),
    path('<slug:slug>/confirmacion/<int:pk>/', views.confirmacion_reservacion, name='confirmacion'),
]
