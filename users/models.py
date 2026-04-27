from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    # Puedes agregar campos adicionales aquí si lo deseas
    user_id = models.AutoField(primary_key=True)
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

class Role(models.Model):
    PERMISOSION_CHOICES = [
        (0, 'No tiene permiso'),
        (1, 'Tiene permiso'),
        (2, 'Crear y modificar'),
    ]
    role_name = models.CharField(max_length=50, primary_key=True)
    customers = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    suppliers = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    materials = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    purchases = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    sales = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    inventory = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    accounting = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)
    reporting = models.IntegerField(choices=PERMISOSION_CHOICES, default=0)

    class Meta:
        db_table = 'roles'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.role_name
    
class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        db_table = 'user_roles'
        verbose_name = 'User Role'
        verbose_name_plural = 'User Roles'
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user.username} - {self.role.role_name}"
