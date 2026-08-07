function toggleForm(btn, formId) {
    const panel = document.getElementById(formId);
    const isOpen = panel.classList.toggle('open');
    btn.textContent = isOpen ? '✕ Cancelar' : '+ Agregar';
}

function toggleProcesoOtro(select) {
    const wrap = document.getElementById(select.dataset.otroTarget);
    if (!wrap) return;
    wrap.style.display = select.value === 'otro' ? 'block' : 'none';
}
