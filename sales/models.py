from django.db import models
from django.conf import settings
from customers.models import Customer
from materials.models import Material, Tipo_Material, Unidad
from inventory.models import Locacion_Inventario

class Estado_venta(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de venta"
        verbose_name_plural = "Estados de ventas"
    def __str__(self):
        return self.nombre

class Orden_venta(models.Model):
    id_orden_venta = models.CharField(max_length=10, verbose_name="ID Orden de Venta")
    id_customer = models.ForeignKey(Customer, default=1, on_delete=models.PROTECT, verbose_name="Cliente")
    fecha_asunto = models.DateField(auto_now_add=True)
    fecha_de_entrega_estimada = models.DateField(verbose_name="Fecha de Entrega Estimada")
    Estado = models.ForeignKey(Estado_venta, default=1, on_delete=models.PROTECT, verbose_name="Estado de la Venta")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Orden de Venta"
        verbose_name_plural = "Órdenes de Venta"
    def __str__(self):
        return self.id_orden_venta

class Orden_venta_líneas(models.Model):
    id_línea_orden_venta = models.CharField(max_length=20, verbose_name="ID Linea Orden de Venta")
    id_orden_venta = models.ForeignKey(Orden_venta, default=1, on_delete=models.PROTECT, verbose_name="Orden de Venta", related_name="orden_venta_lineas")
    id_material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.PROTECT, verbose_name="Material", related_name="orden_venta_lineas")
    posicion = models.IntegerField(default=1, verbose_name="Posicion")
    cantidad  = models.IntegerField(default=0, verbose_name="Cantidad")
    unidad_material =models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Unidad de Material")
    precio = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Precio")
    moneda_cliente = models.CharField(max_length=150, verbose_name="Moneda Cliente")
    cantidad_entregada = models.IntegerField(default=0, verbose_name="Cantidad Entregada")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Orden venta líneas"
        verbose_name_plural="Ordenes de venta líneas"
    def __str__(self):
        return self.id_línea_orden_venta

class Estado_entrega_mercancia(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de entrega de mercancia"
        verbose_name_plural = "Estados de entrega de mercancias"
    def __str__(self):
        return self.nombre

class Entrega_mercancia(models.Model):
    id_entrega_mercancia = models.CharField(max_length=20, verbose_name="ID Entrega de Mercancia")
    id_orden_venta = models.ForeignKey(Orden_venta, on_delete=models.PROTECT, verbose_name="ID Orden de Venta")
    fecha_entrega = models.DateField(verbose_name="Fecha de Entrega")
    nota_entrega_cliente = models.CharField(max_length=200,blank=True,null=True, verbose_name="Nota de Entrega del Cliente")
    Estado = models.ForeignKey(Estado_entrega_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Estado de Entrega de Mercancia")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Entrega de Mercancia"
        verbose_name_plural = "Entregas de Mercancias"
    def __str__(self):
        return self.id_entrega_mercancia

class Lineas_entrega_mercancia(models.Model):
    id_línea_entrega_mercancia = models.CharField(max_length=20, verbose_name="ID Linea Entrega de Mercancia")
    id_entrega_mercancia = models.ForeignKey(Entrega_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Entrega de Mercancia", related_name="lineas_entrega_mercancia")
    id_línea_orden_venta = models.ForeignKey(Orden_venta_líneas, default=1, on_delete=models.PROTECT, verbose_name="ID Linea Orden de Venta")
    id_material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.PROTECT, verbose_name="Material", related_name="lineas_entrega")
    cantidad_entregada = models.IntegerField(default=0, verbose_name="Cantidad Entregada")
    unidad_material =models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Unidad de Material")
    id_ubicacion = models.ForeignKey(Locacion_Inventario, on_delete=models.PROTECT, verbose_name="Ubicación de Inventario")
    referencia_movimiento_inventario = models.CharField(max_length=20, blank=True, null=True, verbose_name="Referencia Movimiento de Inventario")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Linea Entrega de Mercancia"
        verbose_name_plural="Lineas Entrega de Mercancias"
    def __str__(self):
        return self.id_línea_entrega_mercancia

class Estado_factura_venta(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de factura venta"
        verbose_name_plural = "Estados de facturas venta"
    def __str__(self):
        return self.simbolo

class Factura_venta(models.Model):
    id_factura = models.CharField(max_length=20, verbose_name="ID Factura")
    id_orden_venta = models.ForeignKey(Orden_venta, on_delete=models.PROTECT, verbose_name="ID Orden de Venta")
    fecha_factura = models.DateField(auto_now_add=True, verbose_name="Fecha de factura")
    fecha_vencimiento = models.DateField(verbose_name="Fecha de Vencimiento")
    cantidad_total = models.FloatField(verbose_name="Cantidad Total", default=0.0)
    moneda_factura = models.CharField(max_length=150, verbose_name="Moneda de la Factura")
    Estado = models.ForeignKey(Estado_entrega_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Estado de Entrega de Mercancia")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Factura de Venta"
        verbose_name_plural = "Facturas de Ventas"
    def __str__(self):
        return self.id_factura

class Líneas_Factura_Venta(models.Model):
    id_linea_factura = models.CharField(max_length=20, verbose_name="ID Linea Factura")
    id_factura_venta = models.ForeignKey(Factura_venta, on_delete=models.PROTECT, verbose_name="Factura de Venta", related_name='lineas_factura_venta')
    id_linea_orden_venta = models.ForeignKey(Orden_venta_líneas, on_delete=models.PROTECT, verbose_name='ID Linea Orden de Venta')
    precio = models.FloatField(verbose_name='Precio unitario')
    línea_factura_moneda = models.CharField(max_length=20, verbose_name="ID Moneda Linea Factura")
    cantidad = models.IntegerField(verbose_name="Cantidad facturada")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Líneas de Factura de Venta"
        verbose_name_plural="Líneas de Facturas de Ventas"
    def __str__(self):
        return self.id_linea_factura
