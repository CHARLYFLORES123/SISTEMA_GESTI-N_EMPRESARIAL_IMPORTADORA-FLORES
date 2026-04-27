import json
from users.models import UserRole
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
# from django.shortcuts import render 
from django.db.models import Max
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Orden_compra, Orden_compra_líneas, Estado_pedido, Estado_recepcion_mercancia, Recepcion_mercancia, Lineas_recepcion_mercancia,Estado_factura, Factura_compra, Líneas_Factura_Compra
from suppliers.models import Supplier
from materials.models import Material, Tipo_Material, Unidad
from django.db import transaction, models
from users.models import User
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from django.urls import reverse
from inventory.models import Locacion_Inventario, Movimiento_Inventario, Tipo_movimiento
from accounting.models import Diario, Cuenta_cuenta, Estado
from major.models import Tipo_cambio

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
def orden_compras_list(request):
    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['purchases'] < 1:
        return redirect('dashboard')
    
    # Renombramos la variable para no entrar en conflicto con el nombre de la función
    ordenes = Orden_compra.objects.select_related('id_supplier', 'Estado', 'created_by').annotate(
        total_pedido=models.Sum('orden_compra_líneas__cantidad'),
        total_recibido=models.Sum('orden_compra_líneas__cantidad_recibida')
    ).all().order_by('-created_at')

    id_orden_compra = request.GET.get('id_orden_compra')
    supplier_id = request.GET.get('id_supplier__id_supplier')
    estado = request.GET.get('estado')
    
    if id_orden_compra:
        ordenes = ordenes.filter(id_orden_compra__icontains=id_orden_compra)
    if supplier_id:
        ordenes = ordenes.filter(id_supplier__id_supplier__icontains=supplier_id)
    if estado is not None and estado != '':
        ordenes = ordenes.filter(Estado=estado)

    if request.GET.get('export') == 'excel':
        # Crear workbook de Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Ordenes de Compra"

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        # Encabezados
        headers = [
            'ID Orden Compra', 'ID Proveedor', 'Nombre Proveedor', 'Fecha Asunto', 
            'Fecha Entrega Estimada', 'Estado', 'Creado Por', 'Fecha Creación', 'Última Actualización'
        ]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Datos
        for row_num, po in enumerate(ordenes, 2):
            ws.cell(row=row_num, column=1, value=po.id_orden_compra)
            ws.cell(row=row_num, column=2, value=po.id_supplier.id_supplier)
            ws.cell(row=row_num, column=3, value=po.id_supplier.nombre)
            ws.cell(row=row_num, column=4, value=po.fecha_asunto.strftime('%Y-%m-%d') if po.fecha_asunto else '')
            ws.cell(row=row_num, column=5, value=po.fecha_de_entrega_estimada.strftime('%Y-%m-%d') if po.fecha_de_entrega_estimada else '')
            ws.cell(row=row_num, column=6, value=po.Estado.nombre if po.Estado else '')
            ws.cell(row=row_num, column=7, value=po.created_by.username if po.created_by else 'N/A')
            ws.cell(row=row_num, column=8, value=po.created_at.strftime('%Y-%m-%d %H:%M:%S'))
            ws.cell(row=row_num, column=9, value=po.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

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
        response['Content-Disposition'] = 'attachment; filename="Ordenes_de_Compra.xlsx"'
        wb.save(response)
        return response

    # Paginación
    paginator = Paginator(ordenes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'page_obj': page_obj, 
        'permissions': permissions, 
        'estados_pedido': Estado_pedido.objects.all()
    }
    return render(request, 'purchases/orden_compras_list.html', context)

@login_required
def detalles_del_proveedor(request, supplier_id):
    proveedor = get_object_or_404(Supplier, id_supplier=supplier_id)
    data = {
    'id_supplier': proveedor.id_supplier,
    'nombre': proveedor.nombre,
    'legal_nombre': proveedor.legal_nombre,
    'id_fiscal': proveedor.id_fiscal,
    'direccion': proveedor.direccion,
    'ciudad': proveedor.ciudad,
    'estado_provincia': proveedor.estado_provincia,
    'pais': proveedor.pais,
    'codigo_postal': proveedor.codigo_postal,
    'telefono': proveedor.telefono,
    'email': proveedor.email,
    'nombre_contacto': proveedor.nombre_contacto,
    'condiciones_pago': proveedor.condiciones_pago,
    'moneda': proveedor.moneda,
    }
    return JsonResponse(data)

@login_required
def detalles_materiales(request, material_id):
    materiales = get_object_or_404(Material, id_material=material_id)
    data = {
    'id_material': materiales.id_material,
    'unidad': materiales.unidad.simbolo,
    'descripcion': materiales.descripcion,
    }
    return JsonResponse(data)

@login_required
def formulario_orden_compra(request):

    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['purchases'] < 2:
        return redirect('purchases:orden_compras_list')
    context = {
    'is_detail': False,
    'title': 'Crear nueva orden de compra'
    }
    return render(request, 'purchases/creación_orden_compra.html', context)

@login_required
def purchase_order_detail (request,pk):
    orden_compras_list = get_object_or_404(Orden_compra, pk=pk)
    # Optimización: select_related para traer datos de material y unidad en una sola consulta
    # Aseguramos que traiga id_material para acceder a sus atributos en el template
    lineas_qs = Orden_compra_líneas.objects.filter(
        id_orden_compra=orden_compras_list
    ).select_related('id_material', 'unidad_material').order_by('posicion')
    
    lineas_orden = list(lineas_qs)
    total_pedido = sum(line.cantidad for line in lineas_orden)
    total_recibido = sum(line.cantidad_recibida for line in lineas_orden)
    context = {
    'orden_compras': orden_compras_list,
    'lineas_orden': lineas_orden,
    'is_detail': True,
    'total_pedido': total_pedido,
    'total_recibido': total_recibido,
    'is_parcialmente_recibido': total_recibido > 0 and total_recibido < total_pedido,
    'goods_receipt_url_name': 'purchases:creación_de_recibo_de_mercancías',
    'invoice_url_name': 'purchases:creación_de_factura_de_compra',
    'post_invoice_url': 'purchases:post_factura_compra',
    }
    return render(request, 'purchases/creación_orden_compra.html', context)


                  
@csrf_exempt
@require_POST
@login_required
@transaction.atomic
def crear_orden_de_compra(request):
    try:
        data = json.loads(request.body)
        
        # Verificación de permisos para creación (nivel 2)
        permissions = get_user_permissions(request.user)
        if permissions['purchases'] < 2:
            return JsonResponse({'error': 'No tiene permisos para crear órdenes de compra.'}, status=403)

        supplier_id_str = data.get('id_supplier')
        fecha_de_entrega_estimada = data.get('fecha_de_entrega_estimada')
        lineas_datos = data.get('lineas', [])

        if not supplier_id_str or not fecha_de_entrega_estimada or not lineas_datos:
            return JsonResponse({'error': 'Faltan campos obligatorios (ID del proveedor, fecha de entrega o artículos de la línea).'}, status=400)
        try:
            supplier_id_value = supplier_id_str
            supplier = Supplier.objects.get(id_supplier=supplier_id_value)
            estado_obj = Estado_pedido.objects.filter(simbolo='CONFIRMADO').first() or Estado_pedido.objects.filter(pk=2).first() or Estado_pedido.objects.first()
        except Supplier.DoesNotExist:
            return JsonResponse({'error': f'El proveedor con ID {supplier_id_str} no existe.'}, status=400)
        
        resultado_id_máximo = Orden_compra.objects.aggregate(max_id=Max('id_orden_compra'))
        last_id_str = resultado_id_máximo.get('max_id')

        if last_id_str:
            try:
                siguiente_orden_compra = int(last_id_str) + 1
            except ValueError:
                siguiente_orden_compra = 1
        else:
            siguiente_orden_compra = 1

        next_po_id = str(siguiente_orden_compra)
        pedido_compra = Orden_compra.objects.create(
            id_orden_compra=next_po_id,
            id_supplier=supplier,
            fecha_de_entrega_estimada=fecha_de_entrega_estimada,
            Estado=estado_obj,
            created_by=request.user,
        )

        for i, line_data in enumerate(lineas_datos, start=1):
            material_id = line_data.get('id_material')
            simbolo_unidad = line_data.get('unidad_material')
            # Ajuste para coincidir con los nombres de las llaves enviadas desde el JS
            cantidad = line_data.get('quantity')
            precio = line_data.get('price')
            posicion = line_data.get('position', i)

            try:
                # Primero buscamos el Material por su ID único para obtener su tipo
                material_obj = Material.objects.get(id_material=material_id)
                unidad_obj = Unidad.objects.get(simbolo=simbolo_unidad)
            except (Material.DoesNotExist, Unidad.DoesNotExist):
                return JsonResponse({
                    'error': f'Material "{material_id}" o Unidad "{simbolo_unidad}" no encontrados en la línea {i}.'
                }, status=400)
            
            line_po_id = f"{next_po_id}-{str(posicion).zfill(3)}"
        
            Orden_compra_líneas.objects.create(
                id_línea_orden_compra=line_po_id,
                id_orden_compra=pedido_compra,
                id_material=material_obj,
                posicion=posicion,
                cantidad=cantidad,
                unidad_material=unidad_obj,
                precio=precio,
                moneda_proveedor=supplier.moneda,
                cantidad_recibida=0,
                created_by=request.user
            )

        return JsonResponse({
            'success': True,
            'id_orden_compra': next_po_id,
            'message': f"Orden de compra {next_po_id} creada exitosamente.",
            'redirect_url': reverse('purchases:orden_compras_list')
        }, status=201)

    except ValueError as e:
        return JsonResponse({'error': f'Error de Validación: {str(e)}'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Formato JSON inválido.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Error inesperado: {str(e)}'}, status=500)
    
@login_required
def formulario_recepcion_mercancia(request, po_pk):

    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['purchases'] < 2:
        return redirect('purchases:orden_compras_list')
    if permissions['purchases'] ==0:
        return redirect('dashboard')
    orden_compra = get_object_or_404(Orden_compra, pk=po_pk)
    lineas_orden = orden_compra.orden_compra_líneas_set.filter(
        id_orden_compra=orden_compra
    ).exclude(
        cantidad_recibida=models.F('cantidad')
    ).order_by('posicion')
    if not lineas_orden.exists():
        return redirect('purchases:orden_compras_list')
    for linea in lineas_orden:
        linea.cantidad_pendiente = linea.cantidad - linea.cantidad_recibida

    ubicaciones_inventario = Locacion_Inventario.objects.filter(
        models.Q(Estado__nombre__iexact='Activo') | models.Q(Estado__nombre__iexact='Active')
    ).select_related('Estado').order_by('codigo')
    context = {
    'orden_compra': orden_compra,
    'lineas_orden': lineas_orden,
    'ubicaciones_inventario': ubicaciones_inventario,
    }
    return render(request, 'purchases/recepcion_mercancia.html', context)

@csrf_exempt
@require_POST
@transaction.atomic
@login_required
def post_recepcion_mercaderia(request):
    try:

        data = json.loads(request.body)

        po_pk = data.get('po_pk')
        fecha_recibo = data.get('fecha_recibo')
        líneas_datos = data.get('líneas', [])
        if not líneas_datos:
            return JsonResponse({'error': 'Debe recibir al menos 1 unidad.'}, status=400)
        
        pedido_compra = get_object_or_404(Orden_compra, pk=po_pk)
        fecha_pedido = pedido_compra.fecha_asunto
        tasa_obj = Tipo_cambio.objects.filter(
            moneda=pedido_compra.id_supplier.moneda,
            fecha__lte=fecha_pedido
        ).first()
        tipo_de_cambio_actual = tasa_obj.tasa if tasa_obj else 1.8





        orden_compra = get_object_or_404(Orden_compra, pk=po_pk)
        resultado_id_maximo = Recepcion_mercancia.objects.aggregate(max_id=Max('id_recepcion_mercancia'))
        last_id_str = resultado_id_maximo.get('max_id')
        next_gr_number = 1
        if last_id_str:
            try:
                next_gr_number = int(last_id_str) + 1
            except ValueError:
                next_gr_number = 1
        
        next_gr_id = str(next_gr_number).zfill(6)
        gr_status_completado = Estado_recepcion_mercancia.objects.filter(simbolo="COMPLETO").first() or Estado_recepcion_mercancia.objects.first()
        if not gr_status_completado:
            return JsonResponse({'error': 'Configuración faltante: No existe ningún Estado de Recepción de Mercancía configurado. Por favor, créelo en el panel de administración.'}, status=500)
        
        recepcion_mercaderia = Recepcion_mercancia.objects.create(
            id_recepcion_mercancia=next_gr_id,
            id_orden_compra=orden_compra,
            fecha_recepcion=fecha_recibo,
            Estado=gr_status_completado,
            created_by=request.user
        )
        
        tipo_de_movimiento_compra = Tipo_movimiento.objects.filter(simbolo='COMPRA').first() or Tipo_movimiento.objects.first()
        if not tipo_de_movimiento_compra:
            return JsonResponse({'error': 'Configuración faltante: No existe un Tipo de Movimiento con símbolo "COMPRA" o similar. Por favor, créelo en el panel de administración.'}, status=500)
            
        cantidad_total_pedida = orden_compra.orden_compra_líneas_set.aggregate(total=models.Sum('cantidad'))['total'] or 0
        total_previously_received = orden_compra.orden_compra_líneas_set.aggregate(total=models.Sum('cantidad_recibida'))['total'] or 0
        total_received_in_this_gr = 0

        estado_recibido = Estado_pedido.objects.filter(simbolo='RECIBIDO').first()
        estado_parcialmente_recibido = Estado_pedido.objects.filter(simbolo='RECIBIDO_PARCIALMENTE').first()
        estado_facturado = Estado_pedido.objects.filter(simbolo='FACTURADO').first()
        estado_cerrado = Estado_pedido.objects.filter(simbolo='CERRADO').first()

        for i, line_data in enumerate(líneas_datos, start=1):
            linea_pk = line_data['linea_pk']
            cantidad_recibida = float(line_data['cantidad_recibida'])
            locacion_pk = line_data['locacion_pk']
            po_line = get_object_or_404(Orden_compra_líneas, pk=linea_pk)
            locacion = get_object_or_404(Locacion_Inventario, pk=locacion_pk)
            
            if cantidad_recibida <= 0:
                continue
            
            disponible_para_recibir = po_line.cantidad - po_line.cantidad_recibida
            if cantidad_recibida > disponible_para_recibir:
                raise ValueError(f"Sobre recepción en línea {po_line.posicion}.")

            material_instancia = po_line.id_material
            movimiento_inventario = Movimiento_Inventario.objects.create(
                id_movimiento_inventario=f"GR-{next_gr_id}-{i}",
                id_locacion=locacion,
                id_material=material_instancia,
                cantidad=cantidad_recibida,
                tipo_unidad=po_line.unidad_material,
                tipo_movimiento=tipo_de_movimiento_compra,
                precio=float(po_line.precio),
                moneda=po_line.moneda_proveedor,
                tipo_cambio=tipo_de_cambio_actual,
                created_by=request.user
            )

            line_gr_id = f"{next_gr_id}-{str(i).zfill(3)}"
            Lineas_recepcion_mercancia.objects.create(
                id_línea_recepcion_mercancia=line_gr_id,
                id_recepcion_mercancia=recepcion_mercaderia,
                id_línea_orden_compra=po_line,
                id_material=po_line.id_material,
                cantidad_recibida=cantidad_recibida,
                unidad_material=po_line.unidad_material,
                id_ubicacion=locacion,
                referencia_movimiento_inventario=movimiento_inventario.id_movimiento_inventario,
                created_by=request.user,
            )
            po_line.cantidad_recibida += cantidad_recibida
            po_line.save()
            total_received_in_this_gr += cantidad_recibida

        total_final_recibido = total_previously_received + total_received_in_this_gr

        # Lógica de actualización de estado unificada
        current_status_simbolo = orden_compra.Estado.simbolo
        if total_final_recibido >= cantidad_total_pedida:
            if estado_facturado and current_status_simbolo == estado_facturado.simbolo:
                orden_compra.Estado = estado_cerrado
            else:
                orden_compra.Estado = estado_recibido or orden_compra.Estado
        elif total_final_recibido > 0:
            if estado_facturado and current_status_simbolo != estado_facturado.simbolo:
                orden_compra.Estado = estado_parcialmente_recibido or orden_compra.Estado

        orden_compra.save()

        response_data = {
            'success': True,
            'id_goods_receipt': next_gr_id,
            'redirect_url': reverse('purchases:purchase_order_detail', args=[po_pk]),
        }
        return JsonResponse(response_data, status=200)
    except ValueError as e:
        return JsonResponse({'error': f'Error de validación: {str(e)}'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Formato JSON no válido en el cuerpo de la solicitud..'}, status=400)
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return JsonResponse({'error': f'Se produjo un error inesperado del servidor.: {str(e)}'}, status=500)


@login_required
def formulario_factura_compra(request, po_pk):

    permissions = get_user_permissions(request.user)
    
    # Validamos que tenga al menos permiso de lectura (1)
    if permissions['purchases'] < 2:
        return redirect('purchases:orden_compras_list')

    orden_compra = get_object_or_404(Orden_compra, pk=po_pk)
    if orden_compra.Estado.simbolo not in ['RECIBIDO', 'RECIBIDO_PARCIALMENTE']:
        messages.error(request, 'No se puede crear una factura para esta orden de compra porque no se ha recibido mercancía.')
        return redirect('purchases:purchase_order_detail', pk=po_pk)

    order_lineas_qs = Orden_compra_líneas.objects.filter(id_orden_compra=orden_compra).order_by('posicion')
    moneda = orden_compra.id_supplier.moneda
    for linea in order_lineas_qs:
        linea.cantidad_facturar = linea.cantidad  # Sugerimos facturar la cantidad pedida
        linea.line_total = linea.cantidad_facturar * linea.precio
    context = {
        'orden_compra': orden_compra,
        'order_lineas': order_lineas_qs,
        'currency': moneda,
        'total_ordered_amount': sum(linea.cantidad * linea.precio for linea in order_lineas_qs),
    }
    return render(request, 'purchases/factura_compra_form.html', context)


@csrf_exempt
@require_POST
@transaction.atomic
@login_required
def post_factura_compra(request):
    try:

        data = json.loads(request.body)

        po_pk = data.get('po_pk')
        fecha_vencimiento = data.get('fecha_vencimiento')
        lineas_datos = data.get('líneas', [])
        if not lineas_datos:
            return JsonResponse({'error': 'Debe proporcionar al menos una línea de factura.'}, status=400)
            
        orden_compra = get_object_or_404(Orden_compra, pk=po_pk)

        if orden_compra.Estado.simbolo in ['CERRADO', 'FACTURADO']:
            return JsonResponse({'error': f'La orden de compra {orden_compra.id_orden_compra} ya está cerrada o facturada.'}, status=400)
        
        max_id_result = Factura_compra.objects.aggregate(max_id = Max('id_factura'))
        last_id_str = max_id_result.get('max_id')
        next_invoice_number = (int(last_id_str)+1) if last_id_str and last_id_str.isdigit() else 1
        next_invoice_id = str(next_invoice_number).zfill(10)
        
        # Nota: Ajustamos a 'simbolo' según el modelo Estado_factura
        estado_factura_pendiente = Estado_factura.objects.filter(simbolo='PAGADO').first() or Estado_factura.objects.first()
        
        # La Factura_compra usa Estado_recepcion_mercancia según tu modelo
        estado_recepcion_defecto = Estado_recepcion_mercancia.objects.first()
        
        monto_total = 0
        lineas_factura_objetos = []
        
        for i, line_data in enumerate(lineas_datos, start=1):
            po_line = get_object_or_404 (Orden_compra_líneas, pk=line_data['linea_pk'])
            cantidad_facturar = int(line_data['cantidad_facturar'])
            if cantidad_facturar <= 0: continue
            
            line_total = cantidad_facturar * po_line.precio
            monto_total += line_total

            id_linea_factura = f"{next_invoice_id}-{str(i).zfill(3)}"
            linea_obj = Líneas_Factura_Compra(
                id_linea_factura = id_linea_factura,
                id_linea_orden_compra = po_line,
                precio= po_line.precio,
                cantidad=cantidad_facturar,
                línea_factura_moneda = orden_compra.id_supplier.moneda,
                created_by = request.user
            )
            lineas_factura_objetos.append(linea_obj)

        if monto_total == 0:
            return JsonResponse ({'error': 'El monto total es cero. Verifique las cantidades.'}, status=400)
            
        factura_compra = Factura_compra.objects.create(
            id_factura = next_invoice_id,
            id_orden_compra = orden_compra,
            fecha_vencimiento = fecha_vencimiento,
            cantidad_total = monto_total,
            moneda_factura = orden_compra.id_supplier.moneda,
            Estado = estado_recepcion_defecto,
            created_by = request.user,
        )
        
        for line in lineas_factura_objetos:
            line.id_factura_compra = factura_compra
            line.save()

        # Contabilidad
        try:
            cuenta_compras = Cuenta_cuenta.objects.get(codigo='1200')
            cuenta_bancaria = Cuenta_cuenta.objects.get(codigo='1001')
            
            group_id = factura_compra.id_factura
            # id_diario max_length es 10. Usamos una nomenclatura compacta.
            short_id = group_id[-7:] if len(group_id) > 7 else group_id

            # Asiento 1: Débito a Compras/Inventario
            Diario.objects.create(
                id_diario = f"F{short_id}D",
                group_diario = group_id,
                referencia = f"Factura {group_id} - Entrada Inventario/Compra",
                id_cuenta = cuenta_compras,
                debito = monto_total,
                moneda = orden_compra.id_supplier.moneda,
                created_by = request.user,
            )
            # Asiento 2: Crédito a Banco
            Diario.objects.create(
                id_diario = f"F{short_id}C",
                group_diario = group_id,
                referencia = f"Factura {group_id} - Pago Banco",
                id_cuenta = cuenta_bancaria,
                credito = monto_total,
                moneda = orden_compra.id_supplier.moneda,
                created_by = request.user,
            )
        except Cuenta_cuenta.DoesNotExist as e:
            raise ValueError(f"Error Contable: No se encontraron las cuentas requeridas (1200 o 1001). {e}")

        # Actualizar estado de la orden
        estado_recibido = Estado_pedido.objects.filter(simbolo='RECIBIDO').first()
        estado_cerrado = Estado_pedido.objects.filter(simbolo="CERRADO").first() or estado_recibido
        estado_facturado = Estado_pedido.objects.filter(simbolo='FACTURADO').first() or estado_cerrado
        
        if orden_compra.Estado == estado_recibido:
            orden_compra.Estado = estado_cerrado
        else:
            orden_compra.Estado = estado_facturado
        orden_compra.save()

        response_data = {
            'success': True,
            "id_factura": next_invoice_id,
            'redirect_url': reverse('purchases:purchase_order_detail', args=[po_pk]),
        }
        return JsonResponse(response_data, status=200)
    except ValueError as e:
        return JsonResponse({'error': f'Error de validación: {str(e)}'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Formato JSON no válido en el cuerpo de la solicitud..'}, status=400)
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return JsonResponse({'error': f'Error inesperado del servidor: {str(e)}'}, status=500)