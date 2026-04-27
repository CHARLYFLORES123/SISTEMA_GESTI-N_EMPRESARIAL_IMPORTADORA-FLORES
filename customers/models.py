from django.db import models
from django.conf import settings

#Create your models here.
class Customer (models.Model):
    id_customer = models.CharField(max_length=50, null=True, unique=True, verbose_name="Customer ID")
    legal_nombre = models.CharField(max_length=150,blank=True, verbose_name="Nombre Legal")
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    id_fiscal = models.CharField(max_length=30, verbose_name="Id Fiscal")
    pais = models.CharField(max_length=60, verbose_name="País")
    estado_provincia = models.TextField(max_length=60, verbose_name="Estado/Provincia")
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    direccion = models.CharField(max_length=150, verbose_name="Dirección")
    codigo_postal = models.IntegerField(verbose_name="Código Postal")
    telefono = models.IntegerField(verbose_name="Teléfono")
    email = models.EmailField(max_length=150, verbose_name="Email")
    nombre_contacto = models.CharField(max_length=150, verbose_name="Nombre de Contacto")
    rol_contacto = models.CharField(max_length=150, verbose_name="Rol de Contacto")
    categoria = models.CharField(max_length=150, verbose_name="Categoría")
    condiciones_pago = models.CharField(max_length=150, verbose_name="Condiciones de Pago")
    moneda = models.CharField(max_length=150, verbose_name="Moneda")
    metodo_pago = models.CharField(max_length=150, verbose_name="Método de Pago")
    cuenta_bancaria = models.CharField(max_length=150, verbose_name="Cuenta Bancaria")
    
    estado = models.CharField(max_length=50, verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return self.nombre
