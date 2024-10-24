from django.db import models

# Create your models here.
class IlustresModel(models.Model):
    objects = models.Manager()
    src_image = models.CharField(max_length=1024)
    nombre_completo_iluste = models.CharField(max_length=256)
    descripcion_ilustre = models.CharField(max_length=2048)
    
    def __str__(self):
        return self.nombre_completo_iluste
    def image_alt_text(self):
        return "imagen " + self.nombre_completo_iluste