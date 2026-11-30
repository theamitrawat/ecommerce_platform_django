// Shared interactions for the storefront.
document.addEventListener('click', function (event) {
  const button = event.target.closest('[data-quantity-step]');
  if (!button) return;

  const group = button.closest('.input-group, form');
  const input = group && group.querySelector('input[name="quantity"]');
  if (!input) return;

  const min = Number(input.min || 1);
  const max = Number(input.max || 99);
  const step = Number(button.dataset.quantityStep || 0);
  const current = Number(input.value || min);
  input.value = Math.min(max, Math.max(min, current + step));
  input.dispatchEvent(new Event('change', { bubbles: true }));

  const form = button.closest('form');
  if (form && form.action.includes('/cart/update/')) {
    form.requestSubmit();
  }
});
