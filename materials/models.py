from django.db import models
from django.conf import settings
from major.models import Estado

class Unidad(models.Model):
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre unidad")
    simbolo = models.CharField(max_length=10, unique=True, verbose_name='Simbolo')
    class Meta:
        verbose_name = "Unidad"
        verbose_name_plural = "Unidades"
    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"
class Tipo_Material (models.Model):
    nombre = models.CharField(max_length=50, unique=True, verbose_name='Nombre tipo de material')
    simbolo = models.CharField(max_length=10, unique=True, verbose_name="Simbolo")
    class Meta:
        verbose_name = "Tipo de Material"
        verbose_name_plural = "Tipos de Materiales"
    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"
#Create your models here.
class Material (models.Model):
    id_material = models.CharField(max_length=5, null=True, unique=True, verbose_name="Material ID")
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    descripcion = models.TextField(max_length=250, blank=True, verbose_name="Descripcion")
    unidad = models.ForeignKey(Unidad, default=1, on_delete=models.PROTECT, verbose_name="Unidad de Medida")
    tipo_material = models.ForeignKey(Tipo_Material,default=1, on_delete=models.PROTECT, verbose_name="Tipo de Material")
    estado = models.ForeignKey(Estado,default=1, on_delete=models.PROTECT, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materials"

    def __str__(self):
        return self.id_material
