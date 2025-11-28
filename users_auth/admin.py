# users_auth/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from users_auth.decorators import admin_required, accountant_or_admin_required

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Extra', {'fields': ('role',)}),
    )
    list_display = ('username','email','role','is_staff','is_active')


