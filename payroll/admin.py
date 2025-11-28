from django.contrib import admin
from .models import Employee, PayrollCycle, PayrollEntry, PayrollLedger, Attendance

admin.site.register(Employee)
admin.site.register(PayrollCycle)
admin.site.register(PayrollEntry)
admin.site.register(PayrollLedger)
admin.site.register(Attendance)
