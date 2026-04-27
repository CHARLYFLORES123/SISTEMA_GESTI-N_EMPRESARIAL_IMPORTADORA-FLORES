from django.db import models

class Estado (models.Model):
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre del Estado")
    esta_activo = models.BooleanField(default=True, verbose_name="Esta Activo")
    
    class Meta:
        verbose_name = "Estado"
        verbose_name_plural = "Estados"
    def __str__(self):
        return self.nombre


class Tipo_cambio(models.Model):
    moneda = models.CharField(max_length=150, verbose_name="Moneda")
    fecha = models.DateField(verbose_name="fecha")
    tasa = models. DecimalField(max_digits=18, decimal_places=6, verbose_name="tipo de cambio")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models. DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Tipo de Cambio"
        verbose_name_plural = "Tipos de Cambio"
        unique_together = ('moneda', 'fecha')
        ordering = ['-fecha']
    def __str__(self):
        return f"{self.moneda} ({self.fecha}): {self.tasa}"