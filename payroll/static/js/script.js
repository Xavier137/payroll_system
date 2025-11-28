// This JS will be used for table search/filtering globally
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('input[data-search]').forEach(input => {
        input.addEventListener('input', function() {
            const tableId = input.dataset.target;
            const filter = this.value.toLowerCase();
            document.querySelectorAll(`#${tableId} tbody tr`).forEach(row => {
                row.style.display = Array.from(row.children).some(td => td.textContent.toLowerCase().includes(filter)) ? '' : 'none';
            });
        });
    });
});
