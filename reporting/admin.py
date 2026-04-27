from django.contrib import admin
from .models import ReportLog

@admin.register(ReportLog)
class ReportLogAdmin(admin.ModelAdmin):
    list_display = ('module_name', 'generated_at', 'generated_by')
    list_filter = ('module_name', 'generated_at')
    search_fields = ('module_name', 'generated_by__username')
