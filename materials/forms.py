from django import forms
from .models import Material

class MaterialForm(forms.ModelForm):

    class Meta:
        model = Material
        fields = ['id_material', 'nombre', 'descripcion', 'unidad', 'tipo_material', 'estado']

class CsvUploadForm(forms.Form):
    csv_file=forms.FileField(
    label='Material CSV File',
    help_text='The file must contain headers that match the model fields.'
    )