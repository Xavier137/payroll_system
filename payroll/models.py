# payroll/models.py
from django.db import models
from django.utils import timezone

class Employee(models.Model):
    name = models.CharField(max_length=200)
    department = models.CharField(max_length=120, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    bank_account = models.CharField(max_length=50, blank=True, null=True)
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=[('active','Active'),('inactive','Inactive')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)  # Use auto_now_add for backend record

    def __str__(self):
        return self.name


class PayrollCycle(models.Model):
    period = models.CharField(max_length=50)  # e.g. "November 2025"
    start_date = models.DateField()
    end_date = models.DateField()
    processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)  # record creation timestamp

    def __str__(self):
        return self.period


class PayrollEntry(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)  # required
    cycle = models.ForeignKey(PayrollCycle, on_delete=models.CASCADE)  # required
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    processed_at = models.DateTimeField(auto_now_add=True)

    def calculate_tax(self):
        taxable = self.basic_salary + self.allowances - self.deductions
        if taxable <= 300000:
            return taxable * 0.07
        if taxable <= 600000:
            return 21000 + (taxable-300000)*0.11
        return 54000 + (taxable-600000)*0.15

    def save(self, *args, **kwargs):
        self.tax = self.calculate_tax()
        self.net_pay = self.basic_salary + self.allowances - self.deductions - self.tax
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.employee.name} - {self.cycle.period}"


class PayrollLedger(models.Model):
    entry = models.OneToOneField(PayrollEntry, on_delete=models.CASCADE)
    transaction_date = models.DateTimeField(auto_now_add=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Ledger {self.id} for {self.entry}"


class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=[
            ('Present', 'Present'),
            ('Absent', 'Absent'),
            ('Leave', 'Leave')
        ]
    )

    arrival_time = models.TimeField(null=True, blank=True)
    departure_time = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    transaction_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('employee', 'date')

    def __str__(self):
        return f"{self.employee.name} - {self.date} - {self.status}"

    
class Alert(models.Model):
    message = models.CharField(max_length=255)
    date_created = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)  # mark if accountant has seen it

    def __str__(self):
        return f"{self.message} ({'Read' if self.is_read else 'Unread'})"    

from django.db import models

class Deductions(models.Model):
    employee = models.ForeignKey(
        'Employee', 
        on_delete=models.CASCADE,
        related_name='employee_deductions'  # <-- fix the reverse relation clash
    )
    deduction_type = models.CharField(max_length=100)  # e.g., Tax, Loan, Advance
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)  # optional notes

    def __str__(self):
        return f"{self.employee.name} - {self.deduction_type} - {self.amount}"
    
    
    
    
