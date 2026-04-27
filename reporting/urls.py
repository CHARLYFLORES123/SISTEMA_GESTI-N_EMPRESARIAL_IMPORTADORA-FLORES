from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    path('', views.reports_dashboard, name='reports_dashboard'),
    path('logs/', views.report_logs_list, name='report_logs_list'),
]
