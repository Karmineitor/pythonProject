from django.db import models
from django.contrib.auth.models import User


class IlustresModel(models.Model):
    objects = models.Manager()
    src_image = models.CharField(max_length=1024)
    nombre_completo_iluste = models.CharField(max_length=256)
    descripcion_ilustre = models.CharField(max_length=2048)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='personajes')

    def __str__(self):
        return self.nombre_completo_iluste

    def image_alt_text(self):
        return "imagen " + self.nombre_completo_iluste