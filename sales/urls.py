from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('', views.ventas_list, name='ventas_list'),
    path('crear/', views.formulario_orden_venta, name='formulario_orden_venta'),
    path('editar/<int:pk>/', views.venta_edit, name='venta_edit'),
    path('api/crear/', views.crear_orden_de_venta, name='crear_orden_de_venta'),
    path('api/actualizar/<int:pk>/', views.actualizar_orden_de_venta, name='actualizar_orden_de_venta'),
    path('api/cliente/<str:customer_id>/', views.detalles_del_cliente, name='detalles_del_cliente'),
    path('factura-pdf/<int:pk>/', views.generar_factura_pdf, name='generar_factura_pdf'),
]
