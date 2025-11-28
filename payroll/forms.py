# payroll/forms.py
from django import forms
from .models import Employee, PayrollEntry, PayrollCycle, Attendance

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['name','department','email','bank_account','basic_salary','allowances','deductions','status']
        widgets = {k: forms.TextInput(attrs={'class':'form-control'}) for k in ['name','department','bank_account','status']}
        widgets.update({
            'email': forms.EmailInput(attrs={'class':'form-control'}),
            'basic_salary': forms.NumberInput(attrs={'class':'form-control'}),
            'allowances': forms.NumberInput(attrs={'class':'form-control'}),
            'deductions': forms.NumberInput(attrs={'class':'form-control'}),
        })

class PayrollCycleForm(forms.ModelForm):
    class Meta:
        model = PayrollCycle
        fields = ['period','start_date','end_date']
        widgets = {'start_date': forms.DateInput(attrs={'type':'date','class':'form-control'}),
                   'end_date': forms.DateInput(attrs={'type':'date','class':'form-control'}),
                   'period': forms.TextInput(attrs={'class':'form-control'})}

class PayrollEntryForm(forms.ModelForm):
    class Meta:
        model = PayrollEntry
        fields = ['employee','cycle','basic_salary','allowances','deductions']
        widgets = {
            'employee': forms.Select(attrs={'class':'form-control'}),
            'cycle': forms.Select(attrs={'class':'form-control'}),
            'basic_salary': forms.NumberInput(attrs={'class':'form-control'}),
            'allowances': forms.NumberInput(attrs={'class':'form-control'}),
            'deductions': forms.NumberInput(attrs={'class':'form-control'}),
        }

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['employee','date','arrival_time','departure_time','status','notes']
        widgets = {'date': forms.DateInput(attrs={'type':'date','class':'form-control'})}
