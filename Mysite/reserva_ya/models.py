from django.db import models
from django.contrib.auth.models import User


class Negocio(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=256)
    slug = models.SlugField(max_length=256, unique=True)
    google_place_id = models.CharField(max_length=256, blank=True)
    direccion = models.CharField(max_length=512, blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    horario = models.JSONField(default=dict)
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Servicio(models.Model):
    negocio = models.ForeignKey(Negocio, on_delete=models.CASCADE, related_name='servicios')
    nombre = models.CharField(max_length=256)
    duracion_minutos = models.PositiveIntegerField()
    precio = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"{self.nombre} ({self.duracion_minutos} min)"


class Empleado(models.Model):
    negocio = models.ForeignKey(Negocio, on_delete=models.CASCADE, related_name='empleados')
    nombre = models.CharField(max_length=256)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Reservacion(models.Model):
    STATUS = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
    ]
    negocio = models.ForeignKey(Negocio, on_delete=models.CASCADE)
    servicio = models.ForeignKey(Servicio, on_delete=models.CASCADE)
    empleado = models.ForeignKey(Empleado, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    celular = models.CharField(max_length=20, blank=True)
    nombre_cliente = models.CharField(max_length=256, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pendiente')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.negocio} — {self.fecha} {self.hora_inicio}"
