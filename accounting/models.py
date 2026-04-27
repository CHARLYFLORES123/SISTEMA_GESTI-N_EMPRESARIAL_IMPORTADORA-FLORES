from django.db import models
from django.conf import settings
from major.models import Estado

class Naturaleza_cuenta (models.Model):
    id_naturaleza_cuenta = models.CharField(verbose_name="ID Naturaleza cuenta", max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name="Nombre", max_length=50)
    simbolo = models.CharField(verbose_name="Simbolo", max_length=10)
    efecto_equilibrio = models.TextField(verbose_name="Efecto en el Balance")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Naturaleza de Cuenta"
        verbose_name_plural = "Naturalezas de Cuentas"
    def __str__(self):
        return self.nombre
    
class Grupo_cuentas(models.Model):
    id_grupo_cuentas = models.CharField(verbose_name="ID Grupo de Cuentas", max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name="Nombre", max_length=100)
    codigo_prefijo = models.CharField(verbose_name="Codigo de Prefijo", max_length=10)
    descripcion = models.TextField(verbose_name="Descripcion", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey (settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Naturaleza de Cuenta"
        verbose_name_plural = "Naturalezas de Cuentas"
    def __str__(self):
        return self.nombre
    
class Tipo_cuentas(models.Model):
    id_tipo_cuenta = models.CharField(verbose_name="ID Tipo de Cuenta", max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name="Nombre", max_length=50)
    descripcion = models.TextField(verbose_name="Descripcion", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Tipo de Cuenta"
        verbose_name_plural = "Tipos de Cuentas"
    def __str__(self):
        return self.nombre
    
class Cuenta_cuenta (models.Model):
    id_cuenta = models.CharField(verbose_name="ID Cuenta", max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name="Nombre", max_length=100)
    codigo = models.CharField(verbose_name="Código", max_length=20)
    descripcion = models.TextField(verbose_name="Descripcion", blank=True)
    tipo_cuenta = models.ForeignKey (Tipo_cuentas, verbose_name="Tipo de Cuenta", on_delete=models.PROTECT)
    grupo_de_cuenta = models. ForeignKey (Grupo_cuentas, verbose_name="Grupo de Cuenta", on_delete=models.PROTECT)
    naturaleza = models. ForeignKey (Naturaleza_cuenta, verbose_name="Naturaleza de Cuenta", on_delete=models.PROTECT)
    moneda = models.CharField(max_length=150, verbose_name="Moneda")
    pais = models.CharField(max_length=60, verbose_name="País")
    control_cuenta = models.BooleanField(verbose_name="Control Cuenta", default=False)
    cuenta_padre = models.ForeignKey('self', verbose_name="Cuenta Padre", on_delete=models.SET_NULL, null=True, blank=True)
   
    Estado = models.ForeignKey(Estado, default=1, on_delete=models.PROTECT, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey (settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Cuenta"
        verbose_name_plural = "Cuentas"
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

class Diario(models.Model):
    id_diario = models.CharField(verbose_name='Diario ID', max_length=10, primary_key=True)
    group_diario = models.CharField (verbose_name='Group Diario ID', max_length=10)
    referencia = models.CharField(verbose_name="Referencia", max_length=100)
    id_cuenta = models.ForeignKey(Cuenta_cuenta, verbose_name='Account ID', on_delete=models.PROTECT)
    credito =models.FloatField(verbose_name='Credito', default=0.0)
    debito = models.FloatField(verbose_name='Debito', default=0.0)
    moneda = models.CharField(max_length=150, verbose_name="Moneda")

    centro_costos= models.ForeignKey('Centro_costos', verbose_name='Centro costos', on_delete=models.PROTECT, null=True, blank=True)
    descripcion = models.TextField(verbose_name='Descripcion', blank=True)

    estado = models.ForeignKey (Estado, default=1, on_delete=models.PROTECT, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Diario"
        verbose_name_plural = "Diarios"
    def __str__(self):
        return self.id_diario
    
class Centro_costos(models.Model):
    id_centro_costos = models.CharField(verbose_name="ID Centro Costos", max_length=10, primary_key=True)
    nombre =  models.CharField(verbose_name="Nombre", max_length=100)
    descripcion = models.TextField(verbose_name="Description", blank=True)
    estado = models.ForeignKey (Estado, default=1, on_delete=models.PROTECT, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models. ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name="Centro Costos"
        verbose_name_plural = "Centros Costos"
    def __str__(self):
        return f"{self.id_centro_costos}- {self.nombre}"


