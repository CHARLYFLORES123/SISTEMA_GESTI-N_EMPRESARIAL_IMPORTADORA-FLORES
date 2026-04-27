from django.urls import path
from . import views
app_name = 'inventory'
urlpatterns = [
    path('movimiento_inventario_list/', views.lista_movimiento, name='movimiento_inventario_list'),
    path('stock/', views.lista_stock, name='lista_stock'),
    path('movements/create/', views.create_movement, name='create_movement'),
]