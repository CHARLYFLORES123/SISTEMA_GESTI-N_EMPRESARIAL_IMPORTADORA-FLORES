from django import forms
from .models import Supplier

class SupplierForm(forms.ModelForm):

    class Meta:
        model = Supplier
        fields = ['id_supplier', 'legal_nombre', 'nombre', 'id_fiscal', 'pais', 'estado_provincia', 'ciudad', 'direccion', 'codigo_postal', 'telefono', 'email', 'nombre_contacto', 'rol_contacto', 'categoria', 'condiciones_pago', 'moneda', 'metodo_pago', 'cuenta_bancaria', 'estado']

class CsvUploadForm(forms.Form):
    csv_file=forms.FileField(
    label='Supplier CSV File',
    help_text='The file must contain headers that match the model fields.'
    )