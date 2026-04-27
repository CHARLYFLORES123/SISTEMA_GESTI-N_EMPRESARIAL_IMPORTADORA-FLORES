from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F, Max, DecimalField
from django.db.models.functions import Coalesce
from decimal import Decimal
from users.models import UserRole
from materials.models import Material
from customers.models import Customer
from suppliers.models import Supplier
from sales.models import Orden_venta, Orden_venta_líneas
from purchases.models import Orden_compra, Orden_compra_líneas
from inventory.models import Stock, Movimiento_Inventario
from accounting.models import Diario
from .models import ReportLog
from .forms import ReportFilterForm

def get_user_permissions(user):
    """Función auxiliar para obtener todos los permisos necesarios para el sidebar."""
    perms = UserRole.objects.filter(user=user).aggregate(
        materials=Max('role__materials'),
        customers=Max('role__customers'),
        suppliers=Max('role__suppliers'),
        purchases=Max('role__purchases'),
        sales=Max('role__sales'),
        inventory=Max('role__inventory'),
        accounting=Max('role__accounting'),
        reporting=Max('role__reporting'),
    )
    return {k: v or 0 for k, v in perms.items()}

@login_required
def reports_dashboard(request):
    permissions = get_user_permissions(request.user)
    if permissions['reporting'] < 1:
        return redirect('dashboard')

    # Conteos básicos
    stats = {
        'materials_count': Material.objects.count(),
        'customers_count': Customer.objects.count(),
        'suppliers_count': Supplier.objects.count(),
    }

    # Estadísticas de Ventas con protección contra nulos y división por cero
    ventas_info = Orden_venta_líneas.objects.aggregate(
        total_sales=Coalesce(Sum(
            F('cantidad') * F('precio'), 
            output_field=DecimalField()
        ), Decimal('0.00')),
        total_delivered=Coalesce(Sum('cantidad_entregada'), 0),
        total_ordered=Coalesce(Sum('cantidad'), 0)
    )
    stats['sales_total'] = ventas_info['total_sales']
    stats['sales_delivery_rate'] = (float(ventas_info['total_delivered']) / float(ventas_info['total_ordered']) * 100) if ventas_info['total_ordered'] > 0 else 0

    # Estadísticas de Compras
    compras_info = Orden_compra_líneas.objects.aggregate(
        total_purchases=Coalesce(Sum(
            F('cantidad') * F('precio'), 
            output_field=DecimalField()
        ), Decimal('0.00')),
        total_received=Coalesce(Sum('cantidad_recibida'), 0),
        total_ordered_qty=Coalesce(Sum('cantidad'), 0)
    )
    stats['purchases_total'] = compras_info['total_purchases']
    stats['purchases_reception_rate'] = (float(compras_info['total_received']) / float(compras_info['total_ordered_qty']) * 100) if compras_info['total_ordered_qty'] > 0 else 0

    # Estadísticas de Inventario
    inventory_info = Stock.objects.aggregate(
        total_value=Coalesce(Sum(
            F('cantidad') * F('precio_promedio_USD'), 
            output_field=DecimalField()
        ), Decimal('0.00')),
        total_items=Coalesce(Sum('cantidad'), 0)
    )
    stats['inventory_value'] = inventory_info['total_value']
    stats['inventory_items'] = inventory_info['total_items']

    # Estadísticas de Contabilidad
    accounting_info = Diario.objects.aggregate(
        total_debit=Coalesce(Sum('debito'), Decimal('0.00'), output_field=DecimalField()), 
        total_credit=Coalesce(Sum('credito'), Decimal('0.00'), output_field=DecimalField())
    )
    stats['accounting_balance'] = accounting_info['total_debit'] - accounting_info['total_credit']

    # Registrar el log de acceso
    ReportLog.objects.create(
        module_name='Dashboard General de Reportes',
        generated_by=request.user
    )

    context = {
        'stats': stats, 
        'permissions': permissions,
        'filter_form': ReportFilterForm()
    }
    return render(request, 'reporting/reports_dashboard.html', context)

@login_required
def report_logs_list(request):
    """Vista para visualizar el historial de generación de reportes."""
    permissions = get_user_permissions(request.user)
    if permissions['reporting'] < 1:
        return redirect('dashboard')

    logs = ReportLog.objects.select_related('generated_by').all().order_by('-generated_at')
    
    context = {'logs': logs, 'permissions': permissions}
    return render(request, 'reporting/report_logs_list.html', context)
