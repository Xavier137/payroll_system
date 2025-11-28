# create_users.py
import os
import django

# Point to your Django settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "payroll_system.settings")
django.setup()

from users_auth.models import CustomUser

# Create Admin if not exists
if not CustomUser.objects.filter(username="admin").exists():
    CustomUser.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="admin123",
        role="admin"
    )
    print("Admin created: username=admin, password=admin123")
else:
    print("Admin user already exists")

# Create Accountant if not exists
if not CustomUser.objects.filter(username="accountant1").exists():
    CustomUser.objects.create_user(
        username="accountant1",
        email="accountant@example.com",
        password="password123",
        role="accountant",
        is_staff=True
    )
    print("Accountant created: username=accountant1, password=password123")
else:
    print("Accountant user already exists")
