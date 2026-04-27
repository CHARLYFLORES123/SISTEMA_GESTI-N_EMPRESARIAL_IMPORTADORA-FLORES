from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Customer
from .forms import CustomerForm, CsvUploadForm, PAISES, MONEDAS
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
def customer_list(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['customers'] < 1:
        return redirect('dashboard')
    
    customers_list = Customer.objects.all()

    id_customer = request.GET.get('id_customer')
    nombre = request.GET.get('nombre')
    pais = request.GET.get('pais')
    moneda = request.GET.get('moneda')
    estado = request.GET.get('estado')
    
    if id_customer:
        customers_list = customers_list.filter(id_customer__icontains=id_customer)
    if nombre:
        customers_list = customers_list.filter(nombre__icontains=nombre)
    if pais:
        customers_list = customers_list.filter(pais=pais)
    if moneda:
        customers_list = customers_list.filter(moneda=moneda)
    if estado is not None and estado != '':
        customers_list = customers_list.filter(estado=estado)
    if request.GET.get('export') == 'excel':
        # Crear workbook de Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Customers"

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # Encabezados
        headers = ['ID Customer','Legal Nombre', 'Nombre', 'Id Fiscal', 'País', 'Estado/Provincia', 'Ciudad', 'Dirección', 'Código Postal', 'Teléfono', 'Email', 'Nombre de Contacto', 'Rol de Contacto', 'Categoría', 'Condiciones de Pago', 'Moneda', 'Método de Pago', 'Cuenta Bancaria', 'Estado', 'Creado Por', 'Fecha Creación', 'Última Actualización']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Datos
        for row_num, customer in enumerate(customers_list, 2):
            ws.cell(row=row_num, column=1, value=customer.id_customer)
            ws.cell(row=row_num, column=2, value=customer.legal_nombre)
            ws.cell(row=row_num, column=3, value=customer.nombre)
            ws.cell(row=row_num, column=4, value=customer.id_fiscal)
            ws.cell(row=row_num, column=5, value=customer.pais)
            ws.cell(row=row_num, column=6, value=customer.estado_provincia)
            ws.cell(row=row_num, column=7, value=customer.ciudad)
            ws.cell(row=row_num, column=8, value=customer.direccion)
            ws.cell(row=row_num, column=9, value=customer.codigo_postal)
            ws.cell(row=row_num, column=10, value=customer.telefono)
            ws.cell(row=row_num, column=11, value=customer.email)
            ws.cell(row=row_num, column=12, value=customer.nombre_contacto)
            ws.cell(row=row_num, column=13, value=customer.rol_contacto)
            ws.cell(row=row_num, column=14, value=customer.categoria)
            ws.cell(row=row_num, column=15, value=customer.condiciones_pago)
            ws.cell(row=row_num, column=16, value=customer.moneda)
            ws.cell(row=row_num, column=17, value=customer.metodo_pago)
            ws.cell(row=row_num, column=18, value=customer.cuenta_bancaria)
            ws.cell(row=row_num, column=19, value=customer.estado)
            ws.cell(row=row_num, column=20, value=customer.created_by.username if customer.created_by else 'N/A')
            ws.cell(row=row_num, column=21, value=customer.created_at.strftime('%Y-%m-%d %H:%M:%S'))
            ws.cell(row=row_num, column=22, value=customer.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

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
        response['Content-Disposition'] = 'attachment; filename="Customers.xlsx"'
        wb.save(response)
        return response

    paginator = Paginator(customers_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'customers/customers_list.html', {
        'page_obj': page_obj, 
        'permissions': permissions,
        'paises': PAISES,
        'monedas': MONEDAS
    })

@login_required
def customer_create(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['customers'] < 2:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            messages.success(request, 'El proveedor ha sido creado correctamente.')
            return redirect('customers:customers_list')
    else:
        form = CustomerForm()
    return render(request, 'customers/customer_form.html', {
        'form': form, 
        'permissions': permissions,
        'paises': PAISES,
        'monedas': MONEDAS
    })

@login_required
def customer_edit(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['customers'] < 2:
        return redirect('dashboard')

    customer = get_object_or_404(Customer, pk=pk)

    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            customer = form.save(commit=False)
            messages.success (request, "Modificado correctamente")
            customer.save()
            return redirect('customers:customers_list')
    else:
        form = CustomerForm(instance=customer)

    context = {
        'form': form,
        'customer': customer,
        'permissions': permissions,
        'is_edit': True,  # Para diferenciar entre crear y editar en el template
        'paises': PAISES,
        'monedas': MONEDAS,
    }

    return render(request, 'customers/customer_form.html', context)


@login_required
def customer_delete(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de eliminación (generalmente 3 o 2)
    if permissions['customers'] < 2:
        return redirect('customers:customers_list')

    customer = get_object_or_404(Customer, pk=pk)

    if request.method == 'POST':
        customer.delete()
        messages.success (request, "Eliminado correctamente")
        return redirect('customers:customers_list')

    # Si es GET, mostrar página de confirmación
    context = {
        'customer': customer,
        'permissions': permissions,
    }

    return render(request, 'customers/customer_confirm_delete.html', context)

@login_required
def customer_bulk_create(request):
    permissions = get_user_permissions(request.user)
    if permissions['customers'] < 2:
        return redirect('customers:customers_list')
    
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
                    return render(request, 'customers/customer_bulk_upload.html', {'form': form, 'permissions': permissions})
                
            io_string = io.StringIO(data_set)
            reader = csv.DictReader(io_string)
            if reader.fieldnames:
                # Limpieza de BOM y espacios en encabezados
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                reader.fieldnames = [key.strip().lower() for key in reader.fieldnames]
            
            successful_records = []
            error_records = []
            customers_to_create = []

            for i, row in enumerate(reader):
                row_number = i + 2
                form_data = {key: value.strip() if isinstance(value, str) else value for key, value in row.items()}

                # Usamos el formulario para validar cada fila
                row_form = CustomerForm(form_data)
                if row_form.is_valid():
                    customer = row_form.save(commit=False)
                    customer.created_by = request.user
                    customers_to_create.append(customer)
                    successful_records.append({'row': row_number, 'data': form_data})
                else:
                    errors = {field: ', '.join(err) for field, err in row_form.errors.items()}
                    error_records.append({
                        'row': row_number,
                        'data': form_data,
                        'errors': errors
                    })

            if customers_to_create:
                Customer.objects.bulk_create(customers_to_create)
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
            return render(request, 'customers/customer_bulk_upload.html', context)
    else:
        form = CsvUploadForm()
    
    return render(request, 'customers/customer_bulk_upload.html', {'form': form, 'permissions': permissions})
    
@login_required
def download_template_customers (request):
    header_fields = ['id_customer', 'legal_nombre', 'nombre', 'id_fiscal', 'pais', 'estado_provincia', 'ciudad', 'direccion', 'codigo_postal', 'telefono', 'email', 'nombre_contacto', 'rol_contacto', 'categoria', 'condiciones_pago', 'moneda', 'metodo_pago', 'cuenta_bancaria', 'estado']
    response = HttpResponse (content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="customer_template.csv"'
    writer = csv.writer(response)
    writer.writerow(header_fields)
    return response