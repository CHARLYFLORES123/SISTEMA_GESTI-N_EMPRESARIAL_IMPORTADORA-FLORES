from django.contrib import admin
from.models import Unidad, Tipo_Material

@admin.register(Unidad)
class UnidadAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
@admin.register(Tipo_Material)
class Tipo_MaterialAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
