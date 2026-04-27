from django.contrib import admin
from . models import Naturaleza_cuenta, Grupo_cuentas,Tipo_cuentas, Cuenta_cuenta, Diario, Centro_costos

@admin.register(Naturaleza_cuenta)
class NaturalezaCuentaAdmin(admin.ModelAdmin):
    list_display = ('id_naturaleza_cuenta', 'nombre', 'simbolo', 'efecto_equilibrio')
@admin.register(Grupo_cuentas)
class GrupoCuentasAdmin (admin.ModelAdmin):
    list_display = ('id_grupo_cuentas', 'nombre', 'codigo_prefijo', 'descripcion')
@admin.register(Tipo_cuentas)
class TipoCuentasAdmin(admin.ModelAdmin):
    list_display = ('id_tipo_cuenta', 'nombre', 'descripcion')
@admin.register(Cuenta_cuenta)
class CuentaCuentaAdmin(admin.ModelAdmin):
    list_display = ('id_cuenta', 'nombre', 'codigo', 'tipo_cuenta', 'grupo_de_cuenta', 'naturaleza', 'control_cuenta', 'Estado')
# Register your models here.
@admin.register(Diario)
class DiarioAdmin(admin.ModelAdmin):
    list_display = ('id_diario', 'group_diario', 'referencia', 'id_cuenta', 'credito', 'debito', 'moneda','centro_costos','descripcion', 'estado', 'created_at', 'updated_at', 'created_by')

@admin.register(Centro_costos)
class CentroCostosAdmin(admin.ModelAdmin):
    list_display = ('id_centro_costos','nombre', 'descripcion', 'estado', 'created_at', 'updated_at', 'created_by')
