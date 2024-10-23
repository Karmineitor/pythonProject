from django.db import models

# Create your models here.
class ilustres(models.Model):
    objects = models.Manager()
    src_image = models.CharField(max_length=512)
    nombre_completo_iluste = models.CharField(max_length=128)
    descripcion_ilustre = models.CharField(max_length=2048)