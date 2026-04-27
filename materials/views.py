from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Material, Unidad, Tipo_Material
from major.models import Estado
from .forms import MaterialForm, CsvUploadForm
import csv
import io
import re
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db import models
from users.models import UserRole
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment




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
def material_list(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['materials'] < 1:
        return redirect('dashboard')
    
    materials_list = Material.objects.all()

    id_material = request.GET.get('id_material')
    nombre = request.GET.get('nombre')
    tipo_material = request.GET.get('tipo_material')
    estado = request.GET.get('estado')
    
    if id_material:
        materials_list = materials_list.filter(id_material__icontains=id_material)
    if nombre:
        materials_list = materials_list.filter(nombre__icontains=nombre)
    if tipo_material:
        try:
            tipo_material_obj = Tipo_Material.objects.get(nombre__iexact=tipo_material)
            materials_list = materials_list.filter(tipo_material=tipo_material_obj)
        except Tipo_Material.DoesNotExist:
            materials_list = materials_list.none()

    if estado:
        try:
            estado_obj = Estado.objects.get(nombre__iexact=estado)
            materials_list = materials_list.filter(estado=estado_obj)
        except Estado.DoesNotExist:
            materials_list = materials_list.none()
    if request.GET.get('export') == 'excel':
        # Crear workbook de Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Materiales"

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # Encabezados
        headers = ['ID Material', 'Nombre', 'Descripción', 'Unidad', 'Tipo Material', 'Estado', 'Creado Por', 'Fecha Creación', 'Última Actualización']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Datos
        for row_num, material in enumerate(materials_list, 2):
            ws.cell(row=row_num, column=1, value=material.id_material)
            ws.cell(row=row_num, column=2, value=material.nombre)
            ws.cell(row=row_num, column=3, value=material.descripcion)
            ws.cell(row=row_num, column=4, value=material.unidad.nombre if material.unidad else "")
            ws.cell(row=row_num, column=5, value=material.tipo_material.nombre if material.tipo_material else "")
            ws.cell(row=row_num, column=6, value=material.estado.nombre if material.estado else "")
            ws.cell(row=row_num, column=7, value=material.created_by.username if material.created_by else 'N/A')
            ws.cell(row=row_num, column=8, value=material.created_at.strftime('%Y-%m-%d %H:%M:%S'))
            ws.cell(row=row_num, column=9, value=material.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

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
        response['Content-Disposition'] = 'attachment; filename="materiales.xlsx"'
        wb.save(response)
        return response

    paginator = Paginator(materials_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    try:
        todos_estados = Estado.objects.all().order_by('nombre')
    except NameError:
        todos_estados = []
    try:
        todos_tipos_materiales = Tipo_Material.objects.all().order_by('nombre')
    except NameError:
        todos_tipos_materiales = []
    context = {
        'page_obj': page_obj,
        'permissions': permissions,
        'todos_estados': todos_estados,
        'todos_tipos_materiales': todos_tipos_materiales,
    }

    return render(request, 'materials/materials_list.html', context)

@login_required
def material_create(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['materials'] < 2:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = MaterialForm(request.POST)
        if form.is_valid():
            material = form.save(commit=False)
            material.created_by = request.user
            material.save()
            messages.success(request, 'El material ha sido creado correctamente.')
            return redirect('materials:materials_list')
    else:
        form = MaterialForm()
    return render(request, 'materials/material_form.html', {'form': form, 'permissions': permissions})

@login_required
def material_edit(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de escritura (generalmente 2)
    if permissions['materials'] < 2:
        return redirect('dashboard')

    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            material = form.save(commit=False)
            material.save()
            messages.success(request, 'El material ha sido actualizado correctamente.')
            return redirect('materials:materials_list')
    else:
        form = MaterialForm(instance=material)

    context = {
        'form': form,
        'material': material,
        'permissions': permissions,
        'is_edit': True,  # Para diferenciar entre crear y editar en el template
    }

    return render(request, 'materials/material_form.html', context)


@login_required
def material_delete(request, pk):
    permissions = get_user_permissions(request.user)

    # Validamos que tenga permiso de eliminación (generalmente 3 o 2)
    if permissions['materials'] < 2:
        return redirect('materials:materials_list')

    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        material.delete()
        messages.success(request, 'El material ha sido eliminado exitosamente.')
        return redirect('materials:materials_list')

    # Si es GET, mostrar página de confirmación
    context = {
        'material': material,
        'permissions': permissions,
    }

    return render(request, 'materials/material_confirm_delete.html', context)

@login_required
def material_bulk_create(request):
    permissions = get_user_permissions(request.user)
    if permissions['materials'] < 2:
        return redirect('materials:materials_list')
    
    if request.method == 'POST':
        form = CsvUploadForm(request.POST, request.FILES)

        if form.is_valid():
            csv_file = request.FILES['csv_file']

            estado_map = {
            estado.nombre.strip().lower(): estado
            for estado in Estado.objects.all()
        }
            unidad_map = {
            unidad.simbolo.strip().lower(): unidad
            for unidad in Unidad.objects.all()
        }
            unidad_map.update({unidad.nombre.strip().lower(): unidad 
                for unidad in Unidad.objects.all()
            })
        
            tipo_material_map = {
            tipo_material.simbolo.strip().lower(): tipo_material
            for tipo_material in Tipo_Material.objects.all()
        }
            tipo_material_map.update({tipo_material.nombre.strip().lower(): tipo_material 
                for tipo_material in Tipo_Material.objects.all()
            })
            try:
                data_set = csv_file.read().decode('UTF-8')
            except UnicodeDecodeError:
                try:
                    csv_file.seek(0)
                    data_set = csv_file.read().decode('ISO-8859-1')
                except Exception:
                    messages.error(request, "Error al decodificar el archivo CSV.")
                    return render(request, 'materials/material_bulk_upload.html', {'form': form, 'permissions': permissions})
                
            io_string = io.StringIO(data_set)
            reader = csv.DictReader(io_string)
            if reader.fieldnames:
                # Limpieza de BOM y espacios en encabezados
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                reader.fieldnames = [key.strip().lower() for key in reader.fieldnames]
            
            successful_records = []
            error_records = []
            materials_to_create = []

            for i, row in enumerate(reader):
                row_number = i + 2
                form_data = {key: value.strip() if isinstance(value, str) else value for key, value in row.items()}

                unidad_val = form_data.get('unidad','').strip().lower()
                unidad_obj = unidad_map.get(unidad_val)

                if unidad_obj:
                    form_data['unidad'] = unidad_obj.pk
                else:
                    error_records.append({
                    'row': row_number,
                    "data": row,
                    'errors': {'unidad': f'Unidad "{unidad_val}" not found or invalid.'}
                    })
                    continue
                tip_mat_val = form_data.get('tipo_material','').strip().lower()
                tipo_material_obj = tipo_material_map.get(tip_mat_val)
                if tipo_material_obj:
                    form_data['tipo_material'] = tipo_material_obj.pk
                else:
                    error_records.append({
                        'row': row_number,
                        'data': row,
                        'errors': {'tipo_material': f'Tipo de material "{tip_mat_val}" not found or invalid.'}
                    })
                    continue
                estado_val = form_data.get('estado','').strip().lower()
                estado_obj = estado_map.get(estado_val)
                if estado_obj:
                    form_data['estado'] = estado_obj.pk
                else:
                    error_records.append({
                        'row': row_number,
                        'data': row,
                        'errors': {'estado': f'Estado "{estado_val}" not found or invalid.'}
                    })
                    continue
                # Usamos el formulario para validar cada fila
                row_form = MaterialForm(form_data)
                if row_form.is_valid():
                    material = row_form.save(commit=False)
                    material.created_by = request.user
                    materials_to_create.append(material)
                    successful_records.append({'row': row_number, 'data': form_data})
                else:
                    errors = {field: ', '.join(err) for field, err in row_form.errors.items()}
                    error_records.append({
                        'row': row_number,
                        'data': form_data,
                        'errors': errors
                    })

            if materials_to_create:
                Material.objects.bulk_create(materials_to_create)
                messages.success(request, f'Proceso finalizado. {len(successful_records)} materiales creados exitosamente.')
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
            return render(request, 'materials/material_bulk_upload.html', context)
    else:
        form = CsvUploadForm()
    
    return render(request, 'materials/material_bulk_upload.html', {'form': form, 'permissions': permissions})
    
@login_required
def download_template_materials (request):
    header_fields = ['id_material', 'nombre', 'descripcion', 'unidad', 'tipo_material', 'estado']
    response = HttpResponse (content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="material_template.csv"'
    writer = csv.writer(response)
    writer.writerow(header_fields)
    return response