import logging
import csv
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db import transaction
from django.db.models import Sum
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils import timezone
from accounting.models import Cuenta_cuenta, Diario
from materials.models import Unidad
from .models import Stock, Movimiento_Inventario, Locacion_Inventario, Tipo_movimiento
from .forms import MovimientoInventarioForm 

logger = logging.getLogger(__name__)

def get_pmp_data(cantidad_actual, pmp_actual, qty_m, price, rate):
    """
    Calcula la nueva cantidad y el Precio Medio Ponderado (PMP) en USD.
    """
    qty_m = Decimal(str(qty_m))
    price = Decimal(str(price)) 
    rate = Decimal(str(rate))
    
    # Precio unitario en USD basado en el tipo de cambio del movimiento
    unidad_precio_USD = price / rate if rate > 0 else price
    
    valor_total_antes = cantidad_actual * pmp_actual
    total_val_input = qty_m * unidad_precio_USD
    
    new_qty = cantidad_actual + qty_m
    if new_qty > 0:
        new_pmp = (valor_total_antes + total_val_input) / new_qty
    else:
        new_pmp = pmp_actual
        
    return new_qty, new_pmp

def sync_daily_stock_from_date(fecha_inicio=None):
    """
    Sincroniza los registros de stock diario desde una fecha específica hasta hoy.
    """
    try:
        if not fecha_inicio:
            primer_movimiento = Movimiento_Inventario.objects.order_by('created_at').first()
            if not primer_movimiento:
                return
            fecha_actual = primer_movimiento.created_at.date()
        else:
            fecha_actual = fecha_inicio

        today = date.today()
        # running_balances mapea (material_id, locacion_id) -> (cantidad, pmp, unidad)
        running_balances = {}

        # Inicializar balances si empezamos desde una fecha intermedia
        if fecha_inicio:
            dia_anterior = fecha_inicio - timedelta(days=1)
            last_stocks = Stock.objects.filter(fecha=dia_anterior)
            for s in last_stocks:
                running_balances[(s.id_material_id, s.id_locacion_id)] = (
                    Decimal(str(s.cantidad)),
                    Decimal(str(s.precio_promedio_USD)),
                    s.tipo_unidad
                )

        while fecha_actual <= today:
            with transaction.atomic():
                daily_movs = Movimiento_Inventario.objects.filter(
                    created_at__date=fecha_actual
                ).select_related('tipo_movimiento', 'tipo_unidad')
                
                # Identificar materiales y locaciones que requieren actualización
                mats_in_movs = set(daily_movs.values_list('id_material_id', 'id_locacion_id'))
                materials_to_process = set(running_balances.keys()) | mats_in_movs
                
                for mat_id, loc_id in materials_to_process:
                    key = (mat_id, loc_id)
                    prev_qty, prev_pmp, prev_unit = running_balances.get(key, (Decimal('0'), Decimal('0'), None))
                    
                    item_movs = [m for m in daily_movs if m.id_material_id == mat_id and m.id_locacion_id == loc_id]
                    
                    current_unit = prev_unit or (item_movs[0].tipo_unidad if item_movs else None)
                    cantidad_actual = prev_qty
                    current_pmp = prev_pmp
                    
                    for m in item_movs:
                        qty_m = Decimal(str(m.cantidad))
                        symbol = m.tipo_movimiento.simbolo
                        
                        if symbol in ['PUR', 'GR']:
                            # Las entradas recalculan el PMP
                            cantidad_actual, current_pmp = get_pmp_data(
                                cantidad_actual, current_pmp, qty_m, m.precio, m.tipo_cambio
                            )
                        elif symbol in ['LOSS', 'INT_USE', 'SALE']:
                            # Las salidas solo disminuyen la cantidad
                            cantidad_actual -= qty_m
                    
                    cantidad_actual = max(cantidad_actual, Decimal('0.0'))
                    pmp_rounded = current_pmp.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)
                    
                    if current_unit:
                        Stock.objects.update_or_create(
                            fecha=fecha_actual,
                            id_locacion_id=loc_id,
                            id_material_id=mat_id,
                            defaults={
                                'cantidad': int(cantidad_actual),
                                'precio_promedio_USD': pmp_rounded,
                                'tipo_unidad': current_unit
                            }
                        )
                        # Actualizar balance para la iteración del día siguiente
                        running_balances[key] = (cantidad_actual, current_pmp, current_unit)
            
            fecha_actual += timedelta(days=1)
            
    except Exception as e:
        logger.error(f"Error sincronizando stock de inventario: {e}")

def sync_daily_stock_background():
    """
    Lanza la sincronización desde el último registro de stock existente.
    """
    last_stock = Stock.objects.order_by('-fecha').first()
    if last_stock:
        sync_daily_stock_from_date(last_stock.fecha)
    else:
        sync_daily_stock_from_date()


@login_required
def lista_movimiento(request):
    movimientos = Movimiento_Inventario.objects.all().order_by('-created_at')
    
    if request.GET.get('location'):
        movimientos = movimientos.filter(id_locacion_id=request.GET.get('location'))
    if request.GET.get('type'):
        movimientos = movimientos.filter(tipo_movimiento_id=request.GET.get('type'))
    
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="Movimiento_Inventario.csv"'
        response.write(u'\ufeff'.encode('utf8'))
        writer = csv.writer(response)
        writer.writerow(['ID', 'Date', 'Location', 'Material', 'Quantity', 'Type', 'Price', 'Currency', 'User'])
        for m in movimientos:
            writer.writerow([
                m.id_movimiento_inventario,
                m.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                m.id_locacion.nombre,
                m.id_material.nombre,
                m.cantidad,
                m.tipo_movimiento.nombre,
                m.precio,
                m.moneda,
                m.created_by.username if m.created_by else 'N/A'
            ])
        return response

    paginator = Paginator(movimientos, 10)
    context = {
        'page_obj': paginator.get_page(request.GET.get('page')),
        'locations': Locacion_Inventario.objects.all().order_by('nombre'),
        'mov_types': Tipo_movimiento.objects.all().order_by('nombre'),
    }
    return render(request, 'inventory/lista_movimiento.html', context)
              
@login_required
def lista_stock(request):
    filtro_fecha = request.GET.get('date') or (date.today().isoformat() if not request.GET else None)
    stocks = Stock.objects.all().order_by('fecha', 'id_locacion', 'id_material')
    
    if filtro_fecha:
        stocks = stocks.filter(fecha=filtro_fecha)
    if request.GET.get('location'):
        stocks = stocks.filter(id_locacion_id=request.GET.get('location'))
        
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="Stock_Inventario.csv"'
        response.write(u'\ufeff'.encode('utf8'))
        writer = csv.writer(response)
        writer.writerow(['Date', 'Location', 'Material', 'Quantity', 'Unit', 'WAC USD', 'Total USD'])
        for s in stocks:
            writer.writerow([
                s.fecha,
                s.id_locacion.nombre,
                s.id_material.nombre,
                s.cantidad,
                s.tipo_unidad.nombre,
                s.precio_promedio_USD,
                s.valor_total_usd
            ])
        return response

    paginator = Paginator(stocks, 10)
    context = {
        'page_obj': paginator.get_page(request.GET.get('page')),
        'locations': Locacion_Inventario.objects.all().order_by('nombre'),
        'current_date': filtro_fecha,
    }
    return render(request, 'inventory/lista_stock.html', context)

def self_accounting(mov, user):
    """
    Genera asientos contables automáticos para movimientos de uso interno o pérdida.
    """
    try:
        acc_map = {
            'INT_USE': ('6020', 'Uso Interno'),
            'LOSS': ('6590', 'Pérdida de Inventario')
        }
        
        symbol = mov.tipo_movimiento.simbolo
        if symbol not in acc_map:
            return

        code_dr, ref_text = acc_map[symbol]
        value = float(mov.cantidad) * float(mov.precio)
        
        if value <= 0:
            return

        entries = [
            (code_dr, value, 0.0, f"{ref_text}: {mov.descripcion[:50]}", "D1"),
            ('1200', 0.0, value, f"Salida Stock {mov.id_movimiento_inventario}", "C1")
        ]
        
        for code, db, cr, ref, suffix in entries:
            cuenta = Cuenta_cuenta.objects.get(codigo=code)
            Diario.objects.create(
                id_diario=f"IM-{mov.id_movimiento_inventario}-{suffix}",
                group_diario=f"IM-{mov.id_movimiento_inventario}",
                referencia=ref,
                id_cuenta=cuenta,
                debito=db,
                credito=cr,
                moneda=mov.moneda,
                centro_costos=mov.centro_costos,
                descripcion=mov.descripcion,
                created_by=user
            )
    except Exception as e:
        logger.error(f"Error en auto-contabilidad: {e}")

@login_required
def create_movement(request):
    # Se asume que existe un formulario MovimientoInventarioForm en inventory/forms.py
    
    
    if request.method == 'POST':
        form = MovimientoInventarioForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    mov = form.save(commit=False)
                    mov.created_by = request.user
                    
                    # Asignar la unidad del material ya que no está en el formulario
                    mov.tipo_unidad = mov.id_material.unidad
                    if not mov.moneda:
                        mov.moneda = 'USD'  # Moneda por defecto para evitar errores de integridad
                    
                    # Lógica para determinar precio si es salida (usa el último PMP registrado)
                    last_stock = Stock.objects.filter(
                        id_material=mov.id_material,
                        id_locacion=mov.id_locacion
                    ).order_by('-fecha').first()
                    
                    if mov.tipo_movimiento.simbolo in ['LOSS', 'INT_USE', 'SALE', 'TRANSFER']:
                        mov.precio = float(last_stock.precio_promedio_USD) if last_stock else 0.0
                    
                    # Generar ID correlativo
                    symbol = mov.tipo_movimiento.simbolo or 'MV'
                    prefix = symbol[:2].upper()
                    count = Movimiento_Inventario.objects.filter(tipo_movimiento=mov.tipo_movimiento).count()
                    mov.id_movimiento_inventario = f"{prefix}-{(count + 1):010d}"
                    
                    mov.save()
                    
                    # Sincronizar stock diario (recalcula PMP y balances desde la fecha del movimiento)
                    sync_daily_stock_from_date(date.today())
                    
                    # Generar contabilidad automática para consumos o pérdidas
                    if mov.tipo_movimiento.simbolo in ['INT_USE', 'LOSS'] and (mov.cantidad * mov.precio) > 0:
                        self_accounting(mov, request.user)
                        
                    messages.success(request, f"Éxito: El movimiento {mov.id_movimiento_inventario} ha sido registrado y el stock actualizado.")
                    return redirect('inventory:movimiento_inventario_list')
            except Exception as e:
                messages.error(request, f"Error al procesar el movimiento: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error en el campo {field}: {error}")
    else:
        form = MovimientoInventarioForm()
        
    return render(request, 'inventory/movimiento_form.html', {'form': form})