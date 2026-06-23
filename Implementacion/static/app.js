document.querySelectorAll('[data-dismiss]').forEach((button) => {
  button.addEventListener('click', () => button.closest('.flash')?.remove());
});
const toggle = document.querySelector('[data-nav-toggle]');
const nav = document.querySelector('.primary-nav');
toggle?.addEventListener('click', () => {
  const open = nav?.classList.toggle('open');
  toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
});
document.querySelectorAll('[data-confirm]').forEach((form) => {
  form.addEventListener('submit', (event) => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});
