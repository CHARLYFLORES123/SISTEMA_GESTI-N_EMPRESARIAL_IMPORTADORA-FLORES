from django.contrib import admin
from.models import Estado_pedido, Estado_recepcion_mercancia, Estado_factura, Factura_compra, Líneas_Factura_Compra
@admin.register(Estado_pedido)
class Estado_pedidoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

@admin.register(Estado_recepcion_mercancia)
class Estado_recepcion_mercanciaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

@admin.register(Estado_factura)
class InvoiceStatusAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')
@admin.register(Factura_compra)
class PurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display = ('id_factura', 'id_orden_compra', 'fecha_factura', 'fecha_vencimiento', 'cantidad_total', 'moneda_factura', 'Estado', 'created_at', 'updated_at', 'created_by')
@admin.register(Líneas_Factura_Compra)
class LinesPurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display = ('id_linea_factura', 'id_factura_compra', 'id_linea_orden_compra', 'precio', 'línea_factura_moneda', 'cantidad', 'created_at', 'updated_at', 'created_by')