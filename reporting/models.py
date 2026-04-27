from django.db import models
from django.conf import settings

class ReportLog(models.Model):
    module_name = models.CharField(max_length=100)
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    def __str__(self):
        return f"Reporte de {self.module_name} - {self.generated_at.strftime('%Y-%m-%d')}"
