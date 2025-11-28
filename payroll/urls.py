from django.urls import path
from . import views

app_name = "payroll"

urlpatterns = [
    path('', views.accountant_dashboard, name='accountant_dashboard'),
    path('email-payslips/', views.email_payslips, name='email_payslips'),
    path('payroll-list/', views.payroll_list, name='payroll_list'),
    path('attendance-list/', views.attendance_list, name='attendance_list'),

    # PDF and email actions
    path('generate-payslips/', views.generate_payslips_pdf, name='generate_payslips'),  # matches template
    path('email-payslips/', views.email_payslips, name='email_payslips'),

    path('export-payroll/<str:format>/', views.export_payroll, name='export_payroll'),
]
