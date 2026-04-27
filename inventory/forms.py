from django import forms
from .models import Tipo_movimiento, Locacion_Inventario, Movimiento_Inventario

class MovimientoInventarioForm(forms.ModelForm):
    target_location = forms.ModelChoiceField(
        queryset=Locacion_Inventario.objects.all(), 
        required=False, 
        label="Target Location"
    )

    class Meta:
        model = Movimiento_Inventario
        fields = ['tipo_movimiento', 'id_material', 'id_locacion', 'cantidad', 'target_location', 'centro_costos', 'descripcion']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'tipo_movimiento' in self.fields:
            self.fields['tipo_movimiento'].queryset = Tipo_movimiento.objects.all().order_by('nombre')
        
        css_class = 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#233b6e]'
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': css_class})
            if name == 'descripcion':
                field.widget.attrs.update({'rows': '3'})

    def clean(self):
        data = super().clean()
        m_type = data.get('tipo_movimiento')
        symbol = m_type.simbolo if m_type else None
        
        validations = {
            'INT_USE': [
                ('centro_costos', 'Critical: Cost Center is required.'),
                ('descripcion', 'Justification required for consumption.')
            ],
            'LOSS': [('descripcion', 'A description is required for LOSS.')],
        }
        
        if symbol in validations:
            for field_name, msg in validations[symbol]:
                if not data.get(field_name):
                    self.add_error(field_name, msg)
        return data