from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),              # Default Django admin
    path('', include('users_auth.urls')),         # Login/logout pages
    path('payroll/', include('payroll.urls')),    # Payroll dashboard & other payroll routes
]
