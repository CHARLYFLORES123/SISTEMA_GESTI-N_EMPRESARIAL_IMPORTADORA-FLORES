from django.contrib import admin
from .models import (
    Estado_venta, Orden_venta, Orden_venta_líneas,
    Estado_entrega_mercancia, Entrega_mercancia,
    Estado_factura_venta, Factura_venta, Líneas_Factura_Venta
)

@admin.register(Estado_venta)
class Estado_ventaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

class Orden_venta_líneasInline(admin.TabularInline):
    model = Orden_venta_líneas
    extra = 0

@admin.register(Orden_venta)
class Orden_ventaAdmin(admin.ModelAdmin):
    list_display = ('id_orden_venta', 'id_customer', 'fecha_asunto', 'Estado')
    search_fields = ('id_orden_venta', 'id_customer__nombre')
    inlines = [Orden_venta_líneasInline]

@admin.register(Estado_entrega_mercancia)
class Estado_entrega_mercanciaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

@admin.register(Estado_factura_venta)
class Estado_factura_ventaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

@admin.register(Factura_venta)
class Factura_ventaAdmin(admin.ModelAdmin):
    list_display = ('id_factura', 'id_orden_venta', 'fecha_factura', 'cantidad_total', 'Estado')

@admin.register(Líneas_Factura_Venta)
class Líneas_Factura_VentaAdmin(admin.ModelAdmin):
    list_display = ('id_linea_factura', 'id_factura_venta', 'cantidad', 'precio')
