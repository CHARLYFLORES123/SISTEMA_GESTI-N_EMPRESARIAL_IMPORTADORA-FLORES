from django.contrib import admin
from .models import Tipo_movimiento, Locacion_Inventario, Movimiento_Inventario, Stock

@admin.register(Tipo_movimiento)
class Tipo_movimientoAdmin (admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')
@admin.register(Locacion_Inventario)
class Locacion_InventarioAdmin(admin.ModelAdmin):
    list_display = ('id_locacion', 'nombre', 'codigo', 'Estado', 'locacion_principal', 'ubicacion')
@admin.register(Movimiento_Inventario)
class Movimiento_InventarioAdmin(admin.ModelAdmin):
    list_display = ('id_movimiento_inventario', 'id_locacion', 'id_material', 'cantidad', 'tipo_unidad', 'precio','tipo_cambio', 'moneda',  'tipo_movimiento', 'created_at')
@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('fecha','tipo_unidad', 'id_locacion', 'id_material', 'cantidad','precio_promedio_USD','valor_total_usd')