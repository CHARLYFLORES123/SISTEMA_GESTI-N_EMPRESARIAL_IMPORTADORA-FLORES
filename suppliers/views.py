from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Supplier
from .forms import SupplierForm, CsvUploadForm
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db import models
from users.models import UserRole
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from django.contrib import messages
import csv
import re
import io

PAISES = sorted([
    "Afganistán", "Albania", "Alemania", "Andorra", "Angola", "Antigua y Barbuda", "Arabia Saudita", "Argelia", "Argentina", "Armenia", "Australia", "Austria", "Azerbaiyán", "Bahamas", "Bangladés", "Barbados", "Baréin", "Bélgica", "Belice", "Benín", "Bielorrusia", "Birmania", "Bolivia", "Bosnia y Herzegovina", "Botsuana", "Brasil", "Brunéi", "Bulgaria", "Burkina Faso", "Burundi", "Bután", "Cabo Verde", "Camboya", "Camerún", "Canadá", "Catar", "Chad", "Chile", "China", "Chipre", "Ciudad del Vaticano", "Colombia", "Comoras", "Corea del Norte", "Corea del Sur", "Costa de Marfil", "Costa Rica", "Croacia", "Cuba", "Dinamarca", "Dominica", "Ecuador", "Egipto", "El Salvador", "Emiratos Árabes Unidos", "Eritrea", "Eslovaquia", "Eslovenia", "España", "Estados Unidos", "Estonia", "Etiopía", "Filipinas", "Finlandia", "Fiyi", "Francia", "Gabón", "Gambia", "Georgia", "Ghana", "Granada", "Grecia", "Guatemala", "Guyana", "Guinea", "Guinea ecuatorial", "Guinea-Bisáu", "Haití", "Honduras", "Hungría", "India", "Indonesia", "Irak", "Irán", "Irlanda", "Islandia", "Islas Marshall", "Islas Salomón", "Israel", "Italia", "Jamaica", "Japón", "Jordania", "Kazajistán", "Kenia", "Kirguistán", "Kiribati", "Kuwait", "Laos", "Lesoto", "Letonia", "Líbano", "Liberia", "Libia", "Liechtenstein", "Lituania", "Luxemburgo", "Macedonia del Norte", "Madagascar", "Malasia", "Malaui", "Maldivas", "Malí", "Malta", "Marruecos", "Mauricio", "Mauritania", "México", "Micronesia", "Moldavia", "Mónaco", "Mongolia", "Montenegro", "Mozambique", "Namibia", "Nauru", "Nepal", "Nicaragua", "Níger", "Nigeria", "Noruega", "Nueva Zelanda", "Omán", "Países Bajos", "Pakistán", "Palaos", "Panamá", "Papúa Nueva Guinea", "Paraguay", "Perú", "Polonia", "Portugal", "Reino Unido", "República Centroafricana", "República Checa", "República del Congo", "República Democrática del Congo", "República Dominicana", "Ruanda", "Rumania", "Rusia", "Samoa", "San Cristóbal y Nieves", "San Marino", "San Vicente y las Granadinas", "Santa Lucía", "Santo Tomé y Príncipe", "Senegal", "Serbia", "Seychelles", "Sierra Leona", "Singapur", "Siria", "Somalia", "Sri Lanka", "Suazilandia", "Sudáfrica", "Sudán", "Sudán del Sur", "Suecia", "Suiza", "Surinam", "Tailandia", "Tanzania", "Tayikistán", "Timor Oriental", "Togo", "Tonga", "Trinidad y Tobago", "Túnez", "Turkmenistán", "Turquía", "Tuvalu", "Ucrania", "Uganda", "Uruguay", "Uzbekistán", "Vanuatu", "Venezuela", "Vietnam", "Yemen", "Yibuti", "Zambia", "Zimbabue"
])

MONEDAS = sorted([
    "AED", "AFN", "ALL", "AMD", "ANG", "AOA", "ARS", "AUD", "AWG", "AZN", "BAM", "BBD", "BDT", "BGN", "BHD", "BIF", "BMD", "BND", "BOB", "BRL", "BSD", "BTN", "BWP", "BYN", "BZD", "CAD", "CDF", "CHF", "CLP", "CNY", "COP", "CRC", "CUP", "CVE", "CZK", "DJF", "DKK", "DOP", "DZD", "EGP", "ERN", "ETB", "EUR", "FJD", "FKP", "GBP", "GEL", "GHS", "GIP", "GMD", "GNF", "GTQ", "GYD", "HKD", "HNL", "HRK", "HTG", "HUF", "IDR", "ILS", "INR", "IQD", "IRR", "ISK", "JMD", "JOD", "JPY", "KES", "KGS", "KHR", "KMF", "KPW", "KRW", "KWD", "KYD", "KZT", "LAK", "LBP", "LKR", "LRD", "LSL", "LYD", "MAD", "MDL", "MGA", "MKD", "MMK", "MNT", "MOP", "MRU", "MUR", "MVR", "MWK", "MXN", "MYR", "MZN", "NAD", "NGN", "NIO", "NOK", "NPR", "NZD", "OMR", "PAB", "PEN", "PGK", "PHP", "PKR", "PLN", "PYG", "QAR", "RON", "RSD", "RUB", "RWF", "SAR", "SBD", "SCR", "SDG", "SEK", "SGD", "SHP", "SLL", "SOS", "SRD", "SSP", "STN", "SVC", "SYP", "SZL", "THB", "TJS", "TMT", "TND", "TOP", "TRY", "TTD", "TWD", "TZS", "UAH", "UGX", "USD", "UYU", "UZS", "VES", "VND", "VUV", "WST", "XAF", "XCD", "XOF", "XPF", "YER", "ZAR", "ZMW", "ZWL"
])

def get_user_permissions(user):
    """Función auxiliar para obtener todos los permisos necesarios para el sidebar."""
    perms = UserRole.objects.filter(user=user).aggregate(
        materials=models.Max('role__materials'),
        customers=models.Max('role__customers'),
        suppliers=models.Max('role__suppliers'),
        purchases=models.Max('role__purchases'),
        sales=models.Max('role__sales'),
        inventory=models.Max('role__inventory'),
        accounting=models.Max('role__accounting'),
        reporting=models.Max('role__reporting'),
    )
    # Convertimos valores None a 0
    return {k: v or 0 for k, v in perms.items()}

@login_required
def supplier_list(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['suppliers'] < 1:
        return redirect('dashboard')
    
    suppliers_list = Supplier.objects.all()

    id_supplier = request.GET.get('id_supplier')
    nombre = request.GET.get('nombre')
    pais = request.GET.get('pais')
    moneda = request.GET.get('moneda')
    estado = request.GET.get('estado')
    
    if id_supplier:
        suppliers_list = suppliers_list.filter(id_supplier__icontains=id_supplier)
    if nombre:
        suppliers_list = suppliers_list.filter(nombre__icontains=nombre)
    if moneda:
        suppliers_list = suppliers_list.filter(moneda=moneda)
    if pais:
        suppliers_list = suppliers_list.filter(pais__icontains=pais)
    if estado is not None and estado != '':
        suppliers_list = suppliers_list.filter(estado=estado)
    if request.GET.get('export') == 'excel':
        # Crear workbook de Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Suppliers"

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # Encabezados
        headers = ['ID Supplier','Legal Nombre', 'Nombre', 'Id Fiscal', 'País', 'Estado/Provincia', 'Ciudad', 'Dirección', 'Código Postal', 'Teléfono', 'Email', 'Nombre de Contacto', 'Rol de Contacto', 'Categoría', 'Condiciones de Pago', 'Moneda', 'Método de Pago', 'Cuenta Bancaria', 'Estado', 'Creado Por', 'Fecha Creación', 'Última Actualización']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Datos
        for row_num, supplier in enumerate(suppliers_list, 2):
            ws.cell(row=row_num, column=1, value=supplier.id_supplier)
            ws.cell(row=row_num, column=2, value=supplier.legal_nombre)
            ws.cell(row=row_num, column=3, value=supplier.nombre)
            ws.cell(row=row_num, column=4, value=supplier.id_fiscal)
            ws.cell(row=row_num, column=5, value=supplier.pais)
            ws.cell(row=row_num, column=6, value=supplier.estado_provincia)
            ws.cell(row=row_num, column=7, value=supplier.ciudad)
            ws.cell(row=row_num, column=8, value=supplier.direccion)
            ws.cell(row=row_num, column=9, value=supplier.codigo_postal)
            ws.cell(row=row_num, column=10, value=supplier.telefono)
            ws.cell(row=row_num, column=11, value=supplier.email)
            ws.cell(row=row_num, column=12, value=supplier.nombre_contacto)
            ws.cell(row=row_num, column=13, value=supplier.rol_contacto)
            ws.cell(row=row_num, column=14, value=supplier.categoria)
            ws.cell(row=row_num, column=15, value=supplier.condiciones_pago)
            ws.cell(row=row_num, column=16, value=supplier.moneda)
            ws.cell(row=row_num, column=17, value=supplier.metodo_pago)
            ws.cell(row=row_num, column=18, value=supplier.cuenta_bancaria)
            ws.cell(row=row_num, column=19, value=supplier.estado)
            ws.cell(row=row_num, column=20, value=supplier.created_by.username if supplier.created_by else 'N/A')
            ws.cell(row=row_num, column=21, value=supplier.created_at.strftime('%Y-%m-%d %H:%M:%S'))
            ws.cell(row=row_num, column=22, value=supplier.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

        # Ajustar ancho de columnas
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # Máximo 50 caracteres
            ws.column_dimensions[column_letter].width = adjusted_width

        # Crear respuesta HTTP
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="Suppliers.xlsx"'
        wb.save(response)
        return response

    paginator = Paginator(suppliers_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'suppliers/suppliers_list.html', {'page_obj': page_obj, 'permissions': permissions, 'paises': PAISES, 'monedas': MONEDAS})

@login_required
def supplier_create(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['suppliers'] < 2:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save(commit=False)
            supplier.created_by = request.user
            supplier.save()
            messages.success(request, 'El proveedor ha sido creado correctamente.')
            return redirect('suppliers:suppliers_list')
    else:
        form = SupplierForm()
    return render(request, 'suppliers/supplier_form.html', {'form': form, 'permissions': permissions, 'paises': PAISES, 'monedas': MONEDAS})

@login_required
def supplier_edit(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['suppliers'] < 2:
        return redirect('dashboard')

    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            supplier = form.save(commit=False)
            messages.success (request, "Modificado correctamente")
            supplier.save()
            return redirect('suppliers:suppliers_list')
    else:
        form = SupplierForm(instance=supplier)

    context = {
        'form': form,
        'supplier': supplier,
        'permissions': permissions,
        'is_edit': True,  # Para diferenciar entre crear y editar en el template
        'paises': PAISES,
        'monedas': MONEDAS,
    }

    return render(request, 'suppliers/supplier_form.html', context)


@login_required
def supplier_delete(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de eliminación (generalmente 3 o 2)
    if permissions['suppliers'] < 2:
        return redirect('suppliers:suppliers_list')

    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == 'POST':
        supplier.delete()
        messages.success (request, "Eliminado correctamente")
        return redirect('suppliers:suppliers_list')

    # Si es GET, mostrar página de confirmación
    context = {
        'supplier': supplier,
        'permissions': permissions,
    }

    return render(request, 'suppliers/supplier_confirm_delete.html', context)

@login_required
def supplier_bulk_create(request):
    permissions = get_user_permissions(request.user)
    if permissions['suppliers'] < 2:
        return redirect('suppliers:suppliers_list')
    
    if request.method == 'POST':
        form = CsvUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            try:
                data_set = csv_file.read().decode('UTF-8')
            except UnicodeDecodeError:
                try:
                    csv_file.seek(0)
                    data_set = csv_file.read().decode('ISO-8859-1')
                except Exception:
                    messages.error(request, "Error al decodificar el archivo CSV.")
                    return render(request, 'suppliers/supplier_bulk_upload.html', {'form': form, 'permissions': permissions})
                
            io_string = io.StringIO(data_set)
            reader = csv.DictReader(io_string)
            if reader.fieldnames:
                # Limpieza de BOM y espacios en encabezados
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                reader.fieldnames = [key.strip().lower() for key in reader.fieldnames]
            
            successful_records = []
            error_records = []
            suppliers_to_create = []

            for i, row in enumerate(reader):
                row_number = i + 2
                form_data = {key: value.strip() if isinstance(value, str) else value for key, value in row.items()}

                # Usamos el formulario para validar cada fila
                row_form = SupplierForm(form_data)
                if row_form.is_valid():
                    supplier = row_form.save(commit=False)
                    supplier.created_by = request.user
                    suppliers_to_create.append(supplier)
                    successful_records.append({'row': row_number, 'data': form_data})
                else:
                    errors = {field: ', '.join(err) for field, err in row_form.errors.items()}
                    error_records.append({
                        'row': row_number,
                        'data': form_data,
                        'errors': errors
                    })

            if suppliers_to_create:
                Supplier.objects.bulk_create(suppliers_to_create)
                messages.success(request, f'Proceso finalizado. {len(successful_records)} proveedores creados exitosamente.')
            
            context = {
                'form': form,
                'successful_count': len(successful_records),
                'error_count': len(error_records),
                'total_rows': len(successful_records) + len(error_records),
                'error_records': error_records,
                'successful_records': successful_records,
                'report_generated': True,
                'permissions': permissions
            }
            return render(request, 'suppliers/supplier_bulk_upload.html', context)
    else:
        form = CsvUploadForm()
    
    return render(request, 'suppliers/supplier_bulk_upload.html', {'form': form, 'permissions': permissions})
    
@login_required
def download_template_suppliers (request):
    header_fields = ['id_supplier', 'legal_nombre', 'nombre', 'id_fiscal', 'pais', 'estado_provincia', 'ciudad', 'direccion', 'codigo_postal', 'telefono', 'email', 'nombre_contacto', 'rol_contacto', 'categoria', 'condiciones_pago', 'moneda', 'metodo_pago', 'cuenta_bancaria', 'estado']
    response = HttpResponse (content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="supplier_template.csv"'
    writer = csv.writer(response)
    writer.writerow(header_fields)
    return response