from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from users.models import UserRole
from .models import Estado, Tipo_cambio
from django.conf import settings
from datetime import date, timedelta, datetime
import requests
import threading
from inventory.views import sync_daily_stock_background

from materials.models import Material
from customers.models import Customer
from suppliers.models import Supplier
from purchases.models import Orden_compra
from sales.models import Orden_venta
from inventory.models import Stock
from accounting.models import Diario
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from sales.models import Orden_venta_líneas
    
   
def ejecutar_tareas_de_mantenimiento():
    actualizar_tipos_de_cambio_fondo()
    sync_daily_stock_background()

@login_required
def dashboard_view(request):

    threading.Thread(target=ejecutar_tareas_de_mantenimiento, daemon=True).start()

    user_roles = UserRole.objects.filter(user=request.user)
    permissions = {
        'customers': 0,
        'suppliers': 0,
        'materials': 0,
        'purchases': 0,
        'sales': 0,
        'inventory': 0,
        'accounting': 0,
        'reporting': 0,
    }
    for user_role in user_roles:
        role = user_role.role
        for key in permissions.keys():
            current_permission = getattr(role,key)
            if current_permission > permissions[key]:
                permissions[key] = current_permission

    # 1. Conteos para las tarjetas
    counts = {
        'materials': Material.objects.count(),
        'customers': Customer.objects.count(),
        'suppliers': Supplier.objects.count(),
        'purchases': Orden_compra.objects.count(),
        'sales': Orden_venta.objects.count(),
        'inventory': Stock.objects.filter(fecha=date.today()).count(),
        'accounting': Diario.objects.count(),
    }

    # 2. Datos para Gráfico: Ventas vs Compras (Últimos 6 meses)
    today = date.today()
    meses_nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    chart_months = []
    chart_sales = []
    chart_purchases = []

    for i in range(5, -1, -1):
        d = today - timedelta(days=i*30)
        month_idx = d.month
        chart_months.append(meses_nombres[month_idx-1])
        
        # Sumar totales (ajusta según tus modelos si usas cabecera o líneas)
        s_sum = Orden_venta.objects.filter(created_at__month=month_idx).count() # O usar Sum si tienes campo total
        p_sum = Orden_compra.objects.filter(created_at__month=month_idx).count()
        chart_sales.append(s_sum)
        chart_purchases.append(p_sum)
    
    top_materials = Orden_venta_líneas.objects.values(
    'id_material__nombre', 
    'id_material__unidad__simbolo'
).annotate(
    total_qty=Sum('cantidad')
).order_by('-total_qty')[:5]

    context = {
        'user': request.user,
        'permissions': permissions,
        'roles': [ur.role.role_name for ur in user_roles],
        'counts': counts,
        'chart_months': chart_months,
        'chart_sales': chart_sales,
        'chart_purchases': chart_purchases,
        'top_materials': top_materials,

    }
    return render(request, 'major/dashboard.html', context)

def actualizar_tipos_de_cambio_fondo():
    try:
        código_de_moneda_base = getattr(settings, 'MONEDA_BASE', 'USD')
        # Obtenemos la última tasa registrada para saber desde cuándo actualizar
        última_tarifa = Tipo_cambio.objects.order_by('-fecha').first()
        
        if not última_tarifa:
            # Si la tabla está vacía, pedimos los últimos 30 días
            fecha_inicio = (date.today() - timedelta(days=30)).isoformat()
            url = f"https://api.frankfurter.app/{fecha_inicio}..?base={código_de_moneda_base}"
        else:
            # Intentamos actualizar desde el día siguiente al último registro
            start_date_obj = última_tarifa.fecha + timedelta(days=1)
            if start_date_obj > date.today():
                return # Ya está al día
            
            if start_date_obj == date.today():
                url = f"https://api.frankfurter.app/latest?base={código_de_moneda_base}"
            else:
                url = f"https://api.frankfurter.app/{start_date_obj.isoformat()}..{date.today().isoformat()}?base={código_de_moneda_base}"

        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            rates_data = data.get('rates', {})
            
            # La API devuelve un dict de fechas si es un rango de tiempo
            is_range = any(isinstance(v, dict) for v in rates_data.values())
            
            if not is_range:
                target_date = data.get('date')
                for symbol, rate_value in rates_data.items():
                    Tipo_cambio.objects.update_or_create(
                        moneda=symbol,
                        fecha=target_date,
                        defaults={'tasa': rate_value}
                    )
                # La moneda base contra sí misma siempre es 1.0
                Tipo_cambio.objects.update_or_create(
                    moneda=código_de_moneda_base,
                    fecha=target_date,
                    defaults={'tasa': 1.0}
                )
            else:
                for date_str, rates in rates_data.items():
                    for symbol, rate_value in rates.items():
                        Tipo_cambio.objects.update_or_create(
                            moneda=symbol,
                            fecha=date_str,
                            defaults={'tasa': rate_value}
                        )
                    Tipo_cambio.objects.update_or_create(
                        moneda=código_de_moneda_base,
                        fecha=date_str,
                        defaults={'tasa': 1.0}
                    )
    except Exception as e:
        print(f"Error updating exchange rates: {e}")