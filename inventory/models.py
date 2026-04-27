from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from major.models import Estado
from materials.models import Material, Tipo_Material, Unidad
from accounting.models import Centro_costos
from datetime import date

# Creando clases para tipos de movimientos, ubicaciones de inventario y el modelo principal de inventario.
class Tipo_movimiento(models.Model):
    nombre = models.CharField(verbose_name="Nombre", max_length=50)
    simbolo = models.CharField(verbose_name="Simbolo", max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Tipo de Movimiento"
        verbose_name_plural = "Tipos de Movimientos"
    def __str__(self):
        return f"{self.simbolo} {self.nombre}"

class Locacion_Inventario(models.Model):
    id_locacion = models.CharField(verbose_name="ID_Locacion", max_length=10, primary_key=True)
    nombre = models. CharField(verbose_name="Nombre", max_length=100)
    codigo = models.CharField (verbose_name="Codigo", max_length=20)
    locacion_principal= models.BooleanField(verbose_name="Locacion Principal", default=False)
    ubicacion = models.TextField(verbose_name="Ubicacion", blank=True)
    Estado = models.ForeignKey(Estado, default=1,on_delete=models.PROTECT, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Locacion de Inventario"
        verbose_name_plural = "Locaciones de Inventario"
    def __str__(self):
        return f"{self.codigo} {self.nombre}"
    
class Movimiento_Inventario(models.Model):
    id_movimiento_inventario = models.CharField (verbose_name="ID_Movimiento_Inventario", max_length=20, primary_key=True)
    id_locacion = models.ForeignKey(Locacion_Inventario, on_delete=models.PROTECT, verbose_name="ID_Locacion")
    id_material = models.ForeignKey(Material, on_delete=models.PROTECT, verbose_name="Material ID")
    cantidad = models.IntegerField(verbose_name="Cantidad")
    tipo_unidad = models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Tipo de Unidad")
    
    precio= models.FloatField(verbose_name="Precio", default=0.0)
    moneda = models.CharField(max_length=150, verbose_name="Moneda")

    tipo_cambio = models.DecimalField(max_digits=18, decimal_places=6, default=1.0, verbose_name='Tipo cambio')

    tipo_movimiento = models.ForeignKey(Tipo_movimiento, on_delete=models.PROTECT, verbose_name="Id Tipo de Movimiento")
    
    centro_costos= models.ForeignKey(Centro_costos, verbose_name='Centro costos', on_delete=models.PROTECT, null=True, blank=True)
    descripcion = models.TextField(verbose_name='Descripcion', blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Movimiento de Inventario"
        verbose_name_plural = "Movimientos de Inventario"
    def __str__(self):
        return f"{self.id_material} {self.cantidad} {self.tipo_unidad}"
    
class Stock(models.Model):
    id_locacion= models. ForeignKey(Locacion_Inventario, on_delete=models.CASCADE)
    id_material= models. ForeignKey (Material, on_delete=models.CASCADE)
    fecha = models.DateField(verbose_name='Journal Date', default=date.today)

    tipo_unidad = models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Tipo de Unidad")
    cantidad = models. IntegerField(verbose_name="Cantidad", default=0)
    precio_promedio_USD = models. DecimalField(max_digits=18,decimal_places=6, default=0.0)
    valor_total_usd = models. DecimalField(max_digits=18, decimal_places=4, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name="Stock"
        verbose_name_plural = "Stocks"
        unique_together = ('fecha', 'id_locacion', 'id_material')
    def save(self, *args, **kwargs):
        self.valor_total_usd = float(self.cantidad) * float(self.precio_promedio_USD)
        super().save(*args, **kwargs)