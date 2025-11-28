from django.shortcuts import render
from django.http import HttpResponse
from django.db.models import Sum
from types import SimpleNamespace
from xhtml2pdf import pisa
from django.template.loader import get_template
from django.shortcuts import get_object_or_404, render
from .models import PayrollCycle, PayrollEntry, Employee, Attendance, Alert

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from weasyprint import HTML
from django.contrib import messages
from django.shortcuts import redirect
# from .models import Employee, PayrollEntry, PayrollCycle
import tempfile

# ==========================
# Accountant Dashboard
# ==========================
def accountant_dashboard(request):
    # Current payroll cycle
    current_cycle = PayrollCycle.objects.order_by('-start_date').first()

    # Employees
    employees = Employee.objects.all()

    # Payroll entries dictionary
    payroll_entries_dict = {}
    if current_cycle:
        payroll_entries = PayrollEntry.objects.filter(cycle=current_cycle)
        payroll_entries_dict = {entry.employee.id: entry for entry in payroll_entries}

    # Payroll data list
    payroll_data = []
    for emp in employees:
        entry = payroll_entries_dict.get(emp.id)
        if entry:
            payroll_data.append(entry)
        else:
            payroll_data.append(SimpleNamespace(
                employee=emp,
                basic_salary=getattr(emp, 'basic_salary', 0),
                allowances=getattr(emp, 'allowances', 0),
                deductions=getattr(emp, 'deductions', 0),
                tax=0,
                net_pay=getattr(emp, 'basic_salary', 0) + getattr(emp, 'allowances', 0) - getattr(emp, 'deductions', 0),
                cycle=SimpleNamespace(processed=False)
            ))

    # Payroll totals
    total_payroll = sum(e.net_pay for e in payroll_data)
    total_allowances = sum(e.allowances for e in payroll_data)
    total_deductions = sum(e.deductions for e in payroll_data)
    total_tax = sum(e.tax for e in payroll_data)

    # Attendance
    if current_cycle:
        attendance_records = Attendance.objects.filter(
            date__gte=current_cycle.start_date,
            date__lte=current_cycle.end_date
        ).select_related('employee').order_by('-date')
    else:
        attendance_records = Attendance.objects.select_related('employee').all().order_by('-date')

    # Alerts and pending cycles
    pending_cycles = PayrollCycle.objects.filter(processed=False)
    alerts = Alert.objects.filter(is_read=False)

    context = {
        "attendance_records": attendance_records,
        "payroll_entries": payroll_data,
        "total_payroll": total_payroll,
        "total_allowances": total_allowances,
        "total_deductions": total_deductions,
        "total_tax": total_tax,
        "current_cycle": current_cycle,
        "pending_cycles": pending_cycles,
        "alerts": alerts,
    }

    return render(request, "accountant/dashboard.html", context)


# ==========================
# Attendance List
# ==========================
def attendance_list(request):
    attendance_records = Attendance.objects.select_related("employee").order_by("-date")
    return render(request, "accountant/attendance_list.html", {"attendance_records": attendance_records})


# ==========================
# Payroll List Placeholder
# ==========================
def payroll_list(request):
    return HttpResponse("Payroll List Page - To be implemented")


# ==========================
# Generate Payslips PDF
# ==========================

# from django.http import HttpResponse
# from xhtml2pdf import pisa
# from django.template.loader import get_template
# from .models import PayrollEntry

# def generate_payslips_pdf(request, entry_id):
#     """
#     Generate PDF payslip for a single payroll entry.
#     """
#     entry = get_object_or_404(PayrollEntry, id=entry_id)

#     # Load template
#     template = get_template('accountant/payslip.html')
#     html = template.render({'entry': entry})

#     # Generate PDF response
#     response = HttpResponse(content_type='application/pdf')
#     response['Content-Disposition'] = f'inline; filename="payslip_{entry.employee.name}.pdf"'

#     pisa_status = pisa.CreatePDF(html, dest=response)
#     if pisa_status.err:
#         return HttpResponse(f"Error generating PDF: {pisa_status.err}")

#     return response



# ==========================
# Email Payslips Placeholder
# ==========================
def email_payslips(request):
    return HttpResponse("Send Payslips via Email - To be implemented")


# ==========================
# Export Payroll Placeholder
# ==========================
def export_payroll(request, format):
    return HttpResponse(f"Export Payroll as {format.upper()} - To be implemented")



from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .models import PayrollEntry

def generate_payslips_pdf(request):
    # Fetch all payroll entries (or filter by current cycle if needed)
    payroll_entries = PayrollEntry.objects.select_related('employee', 'cycle').all()

    # Load the template
    template = get_template('accountant/payslip.html')  # ensure path is correct
    context = {'entries': payroll_entries}
    html = template.render(context)

    # Create the PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="payslips.pdf"'

    # Generate PDF
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse(f"Error generating PDF: {pisa_status.err}")

    return response




# payroll/views.py


def email_payslips(request):
    # Get the current payroll cycle
    current_cycle = PayrollCycle.objects.order_by('-start_date').first()
    if not current_cycle:
        messages.error(request, "No payroll cycle found.")
        return redirect('payroll:accountant_dashboard')

    # Get all payroll entries for the current cycle
    payroll_entries = PayrollEntry.objects.filter(cycle=current_cycle)
    if not payroll_entries.exists():
        messages.error(request, "No payroll entries found for the current cycle.")
        return redirect('payroll:accountant_dashboard')

    sent_count = 0

    for entry in payroll_entries:
        # Render payslip HTML template
        html_string = render_to_string('accountant/payslip.html', {'entry': entry})
        html = HTML(string=html_string)

        # Generate PDF in a temporary file
        with tempfile.NamedTemporaryFile(suffix=".pdf") as pdf_file:
            html.write_pdf(target=pdf_file.name)

            # Prepare email
            email = EmailMessage(
                subject=f"Payslip for {current_cycle.start_date.strftime('%B %Y')}",
                body=f"Dear {entry.employee.name},\n\nPlease find attached your payslip for this period.",
                from_email="yourcompany@example.com",  # Replace with your email
                to=[entry.employee.email],
            )
            email.attach(f"Payslip_{entry.employee.name}.pdf", pdf_file.read(), "application/pdf")

            # Send email
            try:
                email.send()
                sent_count += 1
            except Exception as e:
                messages.warning(request, f"Failed to send email to {entry.employee.email}: {e}")

    messages.success(request, f"Successfully sent {sent_count} payslips via email.")
    return redirect('payroll:accountant_dashboard')



# def generate_payslips_pdf(request):
#     # Get the current payroll cycle
#     current_cycle = PayrollCycle.objects.order_by('-start_date').first()
#     if not current_cycle:
#         return HttpResponse("No payroll cycle found.")

#     # Get all payroll entries for the current cycle
#     payroll_entries = PayrollEntry.objects.filter(cycle=current_cycle)
#     if not payroll_entries.exists():
#         return HttpResponse("No payroll entries found for the current cycle.")

#     # Generate a PDF containing all employees' payslips
#     html_string = render_to_string('accountant/payslip.html', {'payroll_entries': payroll_entries})
#     html = HTML(string=html_string)

#     # Create PDF in a temporary file
#     with tempfile.NamedTemporaryFile(suffix=".pdf") as pdf_file:
#         html.write_pdf(target=pdf_file.name)
#         pdf_file.seek(0)
#         response = HttpResponse(pdf_file.read(), content_type='application/pdf')
#         response['Content-Disposition'] = 'inline; filename="payslips.pdf"'
#         return response