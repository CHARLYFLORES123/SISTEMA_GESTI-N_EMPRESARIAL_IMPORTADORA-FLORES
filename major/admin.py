from django.contrib import admin
from.models import Estado, Tipo_cambio

@admin.register(Estado)
class EstadoAdmin(admin.ModelAdmin):
    list_display = ('nombre',)

@admin.register(Tipo_cambio)
class Tipo_cambioAdmin (admin.ModelAdmin):
    list_display = ('moneda', 'fecha', 'tasa')