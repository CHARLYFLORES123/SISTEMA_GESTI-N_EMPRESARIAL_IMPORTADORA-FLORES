from django import forms
from .models import Orden_venta, Orden_venta_líneas

class OrdenVentaForm(forms.ModelForm):
    class Meta:
        model = Orden_venta
        fields = ['id_orden_venta', 'id_customer', 'fecha_de_entrega_estimada', 'Estado']
        widgets = {
            'fecha_de_entrega_estimada': forms.DateInput(attrs={'type': 'date'}),
        }

class OrdenVentaLineasForm(forms.ModelForm):
    class Meta:
        model = Orden_venta_líneas
        fields = ['id_material', 'posicion', 'cantidad', 'unidad_material', 'precio']