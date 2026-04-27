from django.db import models
from django.conf import settings
from suppliers.models import Supplier
from materials.models import Material, Tipo_Material, Unidad
from inventory.models import  Locacion_Inventario

class Estado_pedido(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de pedido"
        verbose_name_plural = "Estados de pedidos"
    def __str__(self):
        return self.nombre

class Orden_compra(models.Model):
    id_orden_compra = models.CharField(max_length=10, verbose_name="ID Orden de Compra")
    id_supplier = models.ForeignKey(Supplier, default=1, on_delete=models.PROTECT, verbose_name="Proveedor")
    fecha_asunto = models.DateField(auto_now_add=True)
    fecha_de_entrega_estimada = models.DateField(verbose_name="Fecha de Entrega Estimada")
    Estado = models.ForeignKey(Estado_pedido, default=1, on_delete=models.PROTECT, verbose_name="Estado del Pedido")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Orden de Compra"
        verbose_name_plural = "Órdenes de Compra"
    def __str__(self):
        return self.id_orden_compra


class Orden_compra_líneas(models.Model):
    id_línea_orden_compra = models.CharField(max_length=20, verbose_name="ID Linea Orden de Compra")
    id_orden_compra = models.ForeignKey(Orden_compra, default=1, on_delete=models.PROTECT, verbose_name="Orden de Compra")
    id_material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.PROTECT, verbose_name="Material", related_name="orden_compra_lineas")
    posicion = models.IntegerField(default=1, verbose_name="Posicion")
    cantidad  = models.IntegerField(default=0, verbose_name="Cantidad")
    unidad_material =models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Unidad de Material")
    precio = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Precio")
    moneda_proveedor = models.CharField(max_length=150, verbose_name="Moneda Proveedor")
    cantidad_recibida = models.IntegerField(default=0, verbose_name="cantidad recibida")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Orden compra líneas"
        verbose_name_plural="Ordenes de compra líneas"
    def __str__(self):
        return self.id_línea_orden_compra
    
class Estado_recepcion_mercancia(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de recepcion de mercancia"
        verbose_name_plural = "Estados de recepcion de mercancias"
    def __str__(self):
        return self.nombre
    
class Recepcion_mercancia(models.Model):
    id_recepcion_mercancia = models.CharField(max_length=20, verbose_name="ID Recepcion de Mercancia")
    id_orden_compra = models.ForeignKey(Orden_compra, on_delete=models.PROTECT, verbose_name="ID Orden de Compra")
    fecha_recepcion = models.DateField(verbose_name="Fecha de Recepcion")
    nota_entrega_proveedor = models.CharField(max_length=200,blank=True,null=True, verbose_name="Nota de Entrega del Proveedor")

    Estado = models.ForeignKey(Estado_recepcion_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Estado de Recepcion de Mercancia")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Recepcion de Mercancia"
        verbose_name_plural = "Recepciones de Mercancias"
    def __str__(self):
        return self.id_recepcion_mercancia
    
class Lineas_recepcion_mercancia(models.Model):
    id_línea_recepcion_mercancia = models.CharField(max_length=20, verbose_name="ID Linea Recepcion de Mercancia")
    id_recepcion_mercancia = models.ForeignKey(Recepcion_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Recepcion de Mercancia", related_name="lineas_recepcion_mercancia")
    id_línea_orden_compra = models.ForeignKey(Orden_compra_líneas, default=1, on_delete=models.PROTECT, verbose_name="ID Linea Orden de Compra")
    id_material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.PROTECT, verbose_name="Material", related_name="lineas_recepcion")
    cantidad_recibida = models.IntegerField(default=0, verbose_name="Cantidad Recibida")
    unidad_material =models.ForeignKey(Unidad, on_delete=models.PROTECT, verbose_name="Unidad de Material")
    id_ubicacion = models.ForeignKey(Locacion_Inventario, on_delete=models.PROTECT, verbose_name="Ubicación de Inventario")
    referencia_movimiento_inventario = models.CharField(max_length=20, blank=True, null=True, verbose_name="Referencia Movimiento de Inventario")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Linea Recepcion de Mercancia"
        verbose_name_plural="Lineas Recepcion de Mercancias"
    def __str__(self):
        return self.id_línea_recepcion_mercancia
    
class Estado_factura(models.Model):
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    simbolo = models.CharField(max_length=100, blank=True, verbose_name="Simbolo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Estado de factura"
        verbose_name_plural = "Estados de facturas"
    def __str__(self):
        return self.simbolo
    
class Factura_compra(models.Model):
    id_factura = models.CharField(max_length=20, verbose_name="ID Factura")
    id_orden_compra = models.ForeignKey(Orden_compra, on_delete=models.PROTECT, verbose_name="ID Orden de Compra")
    fecha_factura = models.DateField(auto_now_add=True, verbose_name="Fecha de factura")
    fecha_vencimiento = models.DateField(verbose_name="Fecha de Vencimiento")
    cantidad_total = models.FloatField(verbose_name="Cantidad Total", default=0.0)
    moneda_factura = models.CharField(max_length=150, verbose_name="Moneda de la Factura")
    
    Estado = models.ForeignKey(Estado_recepcion_mercancia, default=1, on_delete=models.PROTECT, verbose_name="Estado de Recepcion de Mercancia")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = "Factura de Compra"
        verbose_name_plural = "Facturas de Compras"
    def __str__(self):
        return self.id_factura
    
class Líneas_Factura_Compra(models.Model):
    id_linea_factura = models.CharField(max_length=20, verbose_name="ID Linea Factura")
    id_factura_compra = models.ForeignKey(Factura_compra, on_delete=models.PROTECT, verbose_name="Factura de Compra", related_name='lineas_factura_compra')
    id_linea_orden_compra = models.ForeignKey(Orden_compra_líneas, on_delete=models.PROTECT, verbose_name='ID Linea Orden de Compra')
    precio = models. FloatField(verbose_name='Precio unitario')
    línea_factura_moneda = models.CharField(max_length=20, verbose_name="ID Moneda Linea Factura")
    cantidad = models.IntegerField(verbose_name="Cantidad facturada")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name="Líneas de Factura de Compra"
        verbose_name_plural="Líneas de Facturas de Compras"
    def __str__(self):
        return self.id_linea_factura
