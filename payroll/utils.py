# payroll/utils.py
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.core.mail import EmailMessage
from django.conf import settings

def generate_payslip_pdf(entry):
    """
    entry: PayrollEntry instance
    returns bytes
    """
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    w, h = A4

    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, h-60, getattr(settings, 'ORG_NAME', 'Organization'))
    p.setFont("Helvetica", 10)
    p.drawString(40, h-80, f"Payslip for {entry.cycle}")
    p.line(40, h-85, w-40, h-85)

    y = h - 110
    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, y, f"Employee: {entry.employee.name}")
    y -= 18
    p.setFont("Helvetica", 10)
    p.drawString(40, y, f"Department: {entry.employee.department}")
    y -= 24

    p.drawString(40, y, "Basic Salary:")
    p.drawRightString(w-40, y, f"{entry.basic_salary:,.2f}")
    y -= 16
    p.drawString(40, y, "Allowances:")
    p.drawRightString(w-40, y, f"{entry.allowances:,.2f}")
    y -= 16
    p.drawString(40, y, "Deductions:")
    p.drawRightString(w-40, y, f"{entry.deductions:,.2f}")
    y -= 16
    p.drawString(40, y, "Tax:")
    p.drawRightString(w-40, y, f"{entry.tax:,.2f}")
    y -= 22
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, y, "Net Pay:")
    p.drawRightString(w-40, y, f"{entry.net_pay:,.2f}")

    p.showPage()
    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

def email_payslip(entry):
    pdf = generate_payslip_pdf(entry)
    to = getattr(entry.employee, 'email', None)
    if not to:
        return False, "Employee has no email"
    subject = f"Payslip for {entry.cycle}"
    body = f"Dear {entry.employee.name},\n\nPlease find attached your payslip for {entry.cycle}."
    em = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [to])
    em.attach(f"payslip_{entry.employee.name}_{entry.cycle}.pdf", pdf, 'application/pdf')
    em.send()
    return True, "Sent"
