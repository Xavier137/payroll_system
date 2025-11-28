// static/payroll/js/wizard.js
document.addEventListener('DOMContentLoaded', function () {
  function computeRow(row) {
    const basic = parseFloat(row.querySelector('.basic')?.value || 0);
    const allowances = parseFloat(row.querySelector('.allowances')?.value || 0);
    const deductions = parseFloat(row.querySelector('.deductions')?.value || 0);
    const taxable = basic + allowances - deductions;
    const tax = taxable > 0 ? +(taxable * 0.07).toFixed(2) : 0;
    const net = +(taxable - tax).toFixed(2);
    if (row.querySelector('.tax')) row.querySelector('.tax').value = tax;
    if (row.querySelector('.net')) row.querySelector('.net').value = net;
  }

  document.querySelectorAll('table.table tbody tr').forEach(function (tr) {
    const inputs = tr.querySelectorAll('input.basic, input.allowances, input.deductions');
    inputs.forEach(function (inp) {
      inp?.addEventListener('input', function () {
        computeRow(tr);
      });
    });
    computeRow(tr);
  });
});
