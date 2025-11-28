# users_auth/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('Admin', 'Admin'),
        ('Accountant', 'Accountant'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Accountant')

    def is_admin(self):
        return self.role == 'Admin' or self.is_superuser

    def is_accountant(self):
        return self.role == 'Accountant'
