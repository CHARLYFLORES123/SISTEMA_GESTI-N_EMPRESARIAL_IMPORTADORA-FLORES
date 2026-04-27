import json
import io
import qrcode
import base64
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import models, transaction
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import get_template
from .models import Orden_venta, Orden_venta_líneas, Estado_venta
from users.models import UserRole
from customers.models import Customer
from materials.models import Material, Unidad
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from xhtml2pdf import pisa
from datetime import datetime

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
def ventas_list(request):
    permissions = get_user_permissions(request.user)
    
    if permissions['sales'] < 1:
        return redirect('dashboard')
    
    ordenes = Orden_venta.objects.select_related('id_customer', 'Estado', 'created_by').annotate(
        total_pedido=models.Sum('orden_venta_lineas__cantidad'),
        total_entregado=models.Sum('orden_venta_lineas__cantidad_entregada')
    ).all().order_by('-created_at')

    id_orden_venta = request.GET.get('id_orden_venta')
    customer_id = request.GET.get('id_customer__id_customer')
    estado = request.GET.get('estado')
    
    if id_orden_venta:
        ordenes = ordenes.filter(id_orden_venta__icontains=id_orden_venta)
    if customer_id:
        ordenes = ordenes.filter(id_customer__id_customer__icontains=customer_id)
    if estado is not None and estado != '':
        ordenes = ordenes.filter(Estado=estado)

    # Exportar a Excel
    if request.GET.get('export') == 'excel':
        wb = Workbook()
        ws = wb.active
        ws.title = "Lista de Ventas"

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # Encabezados
        headers = [
            'ID Venta', 'ID Cliente', 'Cliente', 'Fecha', 
            'Entrega Estimada', 'Estado', 'Uds. Pedidas', 'Uds. Entregadas', '% Progreso'
        ]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Datos
        for row_num, sale in enumerate(ordenes, 2):
            total_p = sale.total_pedido or 0
            total_e = sale.total_entregado or 0
            progreso = (total_e / total_p * 100) if total_p > 0 else 0

            ws.cell(row=row_num, column=1, value=sale.id_orden_venta)
            ws.cell(row=row_num, column=2, value=sale.id_customer.id_customer)
            ws.cell(row=row_num, column=3, value=sale.id_customer.nombre)
            ws.cell(row=row_num, column=4, value=sale.fecha_asunto.strftime('%d/%m/%Y') if sale.fecha_asunto else '')
            ws.cell(row=row_num, column=5, value=sale.fecha_de_entrega_estimada.strftime('%d/%m/%Y') if sale.fecha_de_entrega_estimada else '')
            ws.cell(row=row_num, column=6, value=sale.Estado.nombre if sale.Estado else '')
            ws.cell(row=row_num, column=7, value=total_p)
            ws.cell(row=row_num, column=8, value=total_e)
            ws.cell(row=row_num, column=9, value=f"{round(progreso, 1)}%")

        # Ajustar ancho de columnas automáticamente
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Crear respuesta HTTP
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="Ventas.xlsx"'
        wb.save(response)
        return response

    # Exportar a Word
    if request.GET.get('export') == 'word':
        response = HttpResponse(content_type='application/vnd.ms-word')
        response['Content-Disposition'] = 'attachment; filename="lista_ventas.doc"'
        
        html_content = f"""
        <html>
        <head><meta charset="utf-8"></head>
        <body>
            <h2>Reporte de Ventas</h2>
            <table border="1">
                <tr>
                    <th>ID Venta</th>
                    <th>Cliente</th>
                    <th>Fecha</th>
                    <th>Estado</th>
                </tr>
        """
        for sale in ordenes:
            html_content += f"""
                <tr>
                    <td>{sale.id_orden_venta}</td>
                    <td>{sale.id_customer.nombre}</td>
                    <td>{sale.fecha_asunto.strftime('%d/%m/%Y')}</td>
                    <td>{sale.Estado.nombre}</td>
                </tr>
            """
        html_content += """
            </table>
        </body>
        </html>
        """
        response.write(html_content)
        return response

    paginator = Paginator(ordenes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'page_obj': page_obj, 
        'permissions': permissions, 
        'estados_venta': Estado_venta.objects.all()
    }
    return render(request, 'sales/sales_list.html', context)

@login_required
def venta_edit(request, pk):
    """Vista para cargar el formulario de edición con los datos de la venta."""
    permissions = get_user_permissions(request.user)
    if permissions['sales'] < 2:
        return redirect('sales:ventas_list')
    
    orden = get_object_or_404(Orden_venta, pk=pk)
    # Obtenemos las líneas usando el related_name definido en el modelo ForeignKey
    lineas = orden.orden_venta_lineas.all().select_related('id_material', 'unidad_material').order_by('posicion')
    
    context = {
        'title': f'Editar Orden de Venta {orden.id_orden_venta}',
        'orden': orden,
        'lineas_orden': lineas,
        'customers': Customer.objects.all(),
        'materials': Material.objects.all(),
        'unidades': Unidad.objects.all(),
        'estados_venta': Estado_venta.objects.all(),
        'permissions': permissions,
        'is_edit': True
    }
    return render(request, 'sales/sales_form.html', context)

@csrf_exempt
@require_POST
@login_required
@transaction.atomic
def actualizar_orden_de_venta(request, pk):
    """API para actualizar una orden de venta existente."""
    try:
        data = json.loads(request.body)
        permissions = get_user_permissions(request.user)
        if permissions['sales'] < 2:
            return JsonResponse({'error': 'No tiene permisos para editar ventas.'}, status=403)

        orden = get_object_or_404(Orden_venta, pk=pk)
        
        customer_id = data.get('id_customer')
        fecha_entrega = data.get('fecha_de_entrega_estimada')
        estado_id = data.get('estado')
        lineas_datos = data.get('lineas', [])

        if not customer_id or not fecha_entrega or not lineas_datos:
            return JsonResponse({'error': 'Faltan campos obligatorios.'}, status=400)

        customer = get_object_or_404(Customer, id_customer=customer_id)
        estado_obj = get_object_or_404(Estado_venta, pk=estado_id)

        # Actualizar cabecera
        orden.id_customer = customer
        orden.fecha_de_entrega_estimada = fecha_entrega
        orden.Estado = estado_obj
        orden.save()

        # Sincronizar líneas: eliminar las que ya no están
        current_line_pks = [l['pk'] for l in lineas_datos if l.get('pk')]
        orden.orden_venta_lineas.exclude(pk__in=current_line_pks).delete()

        for i, line_data in enumerate(lineas_datos, start=1):
            line_pk = line_data.get('pk')
            material_id = line_data.get('id_material')
            cantidad = line_data.get('quantity')
            cantidad_entregada = line_data.get('quantity_delivered', 0)
            precio = line_data.get('price')
            simbolo_unidad = line_data.get('unidad_material')
            
            material_obj = get_object_or_404(Material, id_material=material_id)
            unidad_obj = get_object_or_404(Unidad, simbolo=simbolo_unidad)

            if line_pk:
                linea = get_object_or_404(Orden_venta_líneas, pk=line_pk)
                linea.id_material = material_obj
                linea.cantidad = cantidad
                linea.cantidad_entregada = cantidad_entregada
                linea.unidad_material = unidad_obj
                linea.precio = precio
                linea.posicion = i
                linea.save()
            else:
                line_id = f"{orden.id_orden_venta}-{str(i).zfill(3)}"
                Orden_venta_líneas.objects.create(
                    id_línea_orden_venta=line_id,
                    id_orden_venta=orden,
                    id_material=material_obj,
                    posicion=i,
                    cantidad=cantidad,
                    cantidad_entregada=cantidad_entregada,
                    unidad_material=unidad_obj,
                    precio=precio,
                    moneda_cliente=customer.moneda,
                    created_by=request.user
                )

        return JsonResponse({
            'success': True,
            'message': f"Venta {orden.id_orden_venta} actualizada exitosamente.",
            'redirect_url': reverse('sales:ventas_list')
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def numero_a_letras(n):
    """Convierte un número a letras (versión simplificada para ticket en español)."""
    def _convertir(n):
        unidades = ["", "UN", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO", "NUEVE"]
        decenas = ["", "DIEZ", "VEINTE", "TREINTA", "CUARENTA", "CINCUENTA", "SESENTA", "SETENTA", "OCHENTA", "NOVENTA"]
        especiales = {10: "DIEZ", 11: "ONCE", 12: "DOCE", 13: "TRECE", 14: "CATORCE", 15: "QUINCE", 20: "VEINTE", 30: "TREINTA", 40: "CUARENTA", 50: "CINCUENTA", 60: "SESENTA", 70: "SETENTA", 80: "OCHENTA", 90: "NOVENTA"}
        if n == 0: return ""
        if n in especiales: return especiales[n]
        if n < 10: return unidades[n]
        if n < 20: return "DIECI" + unidades[n-10]
        if n < 30: return "VEINTI" + unidades[n-20]
        if n < 100:
            d, u = divmod(n, 10)
            return decenas[d] + (" Y " + unidades[u] if u > 0 else "")
        if n == 100: return "CIEN"
        if n < 1000:
            c, resto = divmod(n, 100)
            centenas = ["", "CIENTO", "DOSCIENTOS", "TRESCIENTOS", "CUATROCIENTOS", "QUINIENTOS", "SEISCIENTOS", "SETECIENTOS", "OCHOCIENTOS", "NOVECIENTOS"]
            return centenas[c] + (" " + _convertir(resto) if resto > 0 else "")
        if n < 1000000:
            m, resto = divmod(n, 1000)
            return (_convertir(m) + " MIL" if m > 1 else "MIL") + (" " + _convertir(resto) if resto > 0 else "")
        return str(n)

    entero = int(n)
    decimal = int(round((n - entero) * 100))
    letras = _convertir(entero) if entero > 0 else "CERO"
    return f"{letras} CON {decimal:02d}/100"

@login_required
def generar_factura_pdf(request, pk):
    """Genera una factura en formato PDF para una venta específica."""
    orden = get_object_or_404(Orden_venta, pk=pk)
    lineas = orden.orden_venta_lineas.all().select_related('id_material', 'unidad_material')
    
    # Calculamos subtotales y total general
    total_general = 0
    for linea in lineas:
        linea.subtotal = linea.cantidad * linea.precio
        total_general += linea.subtotal
    
    # Cálculos para desglose tipo Boleta (ejemplo con 18% IGV)
    subtotal_gravado = float(total_general) / 1.18
    igv = float(total_general) - subtotal_gravado

    # Texto de monto en letras
    total_letras = numero_a_letras(float(total_general))
    
    # Generar QR con datos de la factura
    qr_content = f"Factura: {orden.id_orden_venta}\nCliente: {orden.id_customer.nombre}\nTotal: {orden.id_customer.moneda} {total_general:.2f}\nFecha: {datetime.now().strftime('%d/%m/%Y')}"
    qr_img = qrcode.make(qr_content)
    buffer = io.BytesIO()
    qr_img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()

    context = {
        'orden': orden,
        'lineas': lineas,
        'total_general': total_general,
        'subtotal_gravado': subtotal_gravado,
        'igv': igv,
        'total_letras': total_letras,
        'qr_code': qr_base64,
        'today': datetime.now(),
    }
    
    # Procesamiento del PDF
    template = get_template('sales/factura_pdf.html')
    html = template.render(context)
    result = io.BytesIO()
    pdf = pisa.pisaDocument(io.BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="factura_{orden.id_orden_venta}.pdf"'
        return response
    
    return HttpResponse("Error al generar el PDF", status=400)

@login_required
def formulario_orden_venta(request):
    permissions = get_user_permissions(request.user)
    if permissions['sales'] < 2:
        return redirect('sales:ventas_list')
    
    context = {
        'title': 'Crear nueva orden de venta',
        'customers': Customer.objects.all(),
        'materials': Material.objects.all(),
        'unidades': Unidad.objects.all(),
        'permissions': permissions
    }
    return render(request, 'sales/sales_form.html', context)

@login_required
def detalles_del_cliente(request, customer_id):
    cliente = get_object_or_404(Customer, id_customer=customer_id)
    data = {
        'id_customer': cliente.id_customer,
        'nombre': cliente.nombre,
        'moneda': cliente.moneda,
        'direccion': cliente.direccion,
    }
    return JsonResponse(data)

@csrf_exempt
@require_POST
@login_required
@transaction.atomic
def crear_orden_de_venta(request):
    try:
        data = json.loads(request.body)
        permissions = get_user_permissions(request.user)
        if permissions['sales'] < 2:
            return JsonResponse({'error': 'No tiene permisos para crear ventas.'}, status=403)

        customer_id_str = data.get('id_customer')
        fecha_entrega = data.get('fecha_de_entrega_estimada')
        lineas_datos = data.get('lineas', [])

        if not customer_id_str or not fecha_entrega or not lineas_datos:
            return JsonResponse({'error': 'Faltan campos obligatorios.'}, status=400)

        customer = get_object_or_404(Customer, id_customer=customer_id_str)
        estado_obj = Estado_venta.objects.filter(simbolo='CONFIRMADO').first() or Estado_venta.objects.first()

        if not estado_obj:
            return JsonResponse({'error': 'No se encontró ningún Estado de Venta configurado. Por favor, asegúrese de haber creado al menos un estado (ej: con símbolo "CONFIRMADO") en el panel de administración.'}, status=400)

        # Generar ID correlativo
        resultado_max = Orden_venta.objects.aggregate(max_id=models.Max('id_orden_venta'))
        last_id = resultado_max.get('max_id')
        next_id = str(int(last_id) + 1) if last_id and last_id.isdigit() else "1"

        orden = Orden_venta.objects.create(
            id_orden_venta=next_id,
            id_customer=customer,
            fecha_de_entrega_estimada=fecha_entrega,
            Estado=estado_obj,
            created_by=request.user,
        )

        for i, line_data in enumerate(lineas_datos, start=1):
            material_id = line_data.get('id_material')
            cantidad = line_data.get('quantity')
            precio = line_data.get('price')
            simbolo_unidad = line_data.get('unidad_material')
            
            material_obj = get_object_or_404(Material, id_material=material_id)
            unidad_obj = get_object_or_404(Unidad, simbolo=simbolo_unidad)

            line_id = f"{next_id}-{str(i).zfill(3)}"
            
            Orden_venta_líneas.objects.create(
                id_línea_orden_venta=line_id,
                id_orden_venta=orden,
                id_material=material_obj,
                posicion=i,
                cantidad=cantidad,
                unidad_material=unidad_obj,
                precio=precio,
                moneda_cliente=customer.moneda,
                created_by=request.user
            )

        return JsonResponse({
            'success': True,
            'message': f"Venta {next_id} creada exitosamente.",
            'redirect_url': reverse('sales:ventas_list')
        }, status=201)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
