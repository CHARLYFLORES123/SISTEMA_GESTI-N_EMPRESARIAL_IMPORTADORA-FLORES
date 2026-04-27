from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Cuenta_cuenta

@login_required
def accounting_list(request):
    """
    Vista para listar el Plan de Cuentas con funcionalidades de búsqueda y paginación.
    """
    query = request.GET.get('q', '')
    cuentas_list = Cuenta_cuenta.objects.all().select_related(
        'tipo_cuenta', 'grupo_de_cuenta', 'naturaleza', 'Estado', 'cuenta_padre'
    ).order_by('codigo')

    if query:
        cuentas_list = cuentas_list.filter(
            Q(nombre__icontains=query) | 
            Q(codigo__icontains=query) |
            Q(descripcion__icontains=query)
        )

    paginator = Paginator(cuentas_list, 15)  # 15 cuentas por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'accounting/accounting_list.html', {
        'page_obj': page_obj,
        'query': query
    })
