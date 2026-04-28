from django.contrib import admin
from .models import Negocio, Servicio, Empleado, Reservacion


@admin.register(Negocio)
class NegocioAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'usuario', 'activo', 'created_at']
    search_fields = ['nombre', 'direccion']
    prepopulated_fields = {'slug': ('nombre',)}


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'negocio', 'duracion_minutos']
    search_fields = ['nombre', 'negocio__nombre']


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'negocio', 'activo']
    search_fields = ['nombre', 'negocio__nombre']


@admin.register(Reservacion)
class ReservacionAdmin(admin.ModelAdmin):
    list_display = ['negocio', 'servicio', 'fecha', 'hora_inicio', 'nombre_cliente', 'status']
    list_filter = ['status', 'fecha', 'negocio']
    search_fields = ['nombre_cliente', 'celular']
