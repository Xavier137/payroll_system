# payroll/management/commands/run_monthly_payroll.py
from django.core.management.base import BaseCommand
from payroll.models import PayrollCycle, Employee, PayrollEntry, PayrollLedger
from django.utils import timezone

class Command(BaseCommand):
    help = "Generate payroll for current month and create ledger entries"

    def add_arguments(self, parser):
        parser.add_argument('--period', type=str, help='period name e.g. "November 2025"')

    def handle(self, *args, **options):
        period = options.get('period') or timezone.now().strftime("%B %Y")
        cycle, created = PayrollCycle.objects.get_or_create(period=period,
            defaults={'start_date': timezone.now().date().replace(day=1), 'end_date': timezone.now().date()})
        if cycle.processed:
            self.stdout.write(self.style.WARNING("Cycle already processed"))
            return
        employees = Employee.objects.filter(status='active')
        for emp in employees:
            entry = PayrollEntry.objects.create(employee=emp, cycle=cycle, basic_salary=emp.basic_salary,
                                               allowances=emp.allowances, deductions=emp.deductions)
            PayrollLedger.objects.create(entry=entry, amount=entry.net_pay, note=f"Auto payroll {period}")
        cycle.processed = True
        cycle.save()
        self.stdout.write(self.style.SUCCESS(f"Generated payroll for {employees.count()} employees"))
