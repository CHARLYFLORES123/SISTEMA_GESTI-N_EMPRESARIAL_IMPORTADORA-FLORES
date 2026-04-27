from django.urls import path
from . import views
app_name = 'purchases'
urlpatterns = [
    path('', views.orden_compras_list, name='orden_compras_list'),
    path('create/', views.formulario_orden_compra, name='formulario_orden_compra'),
    path('detail/<int:pk>/', views.purchase_order_detail, name='purchase_order_detail'),
    path('<int:po_pk>/recepcion_mercaderia/create/', views.formulario_recepcion_mercancia, name='creación_de_recibo_de_mercancías'),
    path("recepcion_mercaderia/post/", views.post_recepcion_mercaderia, name = 'post_recepcion_mercaderia'),
    path('<int:po_pk>/invoice/create/', views.formulario_factura_compra, name='creación_de_factura_de_compra'),
    path('api/post_invoice/', views.post_factura_compra, name = 'post_factura_compra'),
    path('create_order/', views.crear_orden_de_compra, name='crear_orden_compra'),
    path('api/supplier/details/<str:supplier_id>/', views.detalles_del_proveedor, name='api_supplier_details'),
    path('api/material/details/<str:material_id>/', views.detalles_materiales, name='api_material_details'),
]