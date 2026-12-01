(() => {
  const $ = (selector) => document.querySelector(selector);
  const rail = $('#sidebar'), shade = $('#rail-shade'), toggle = $('#toggle-nav');
  function showRail(open) {
    rail.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    shade.hidden = !open;
    if (!open) toggle.focus();
  }
  toggle.addEventListener('click', () => showRail(!rail.classList.contains('open')));
  shade.addEventListener('click', () => showRail(false));
  const dialog = $('#menu-dialog'), query = $('#menu-query');
  function filter() {
    const terms = query.value.toLocaleLowerCase('id').trim();
    const links = [...dialog.querySelectorAll('.menu-list a')];
    links.forEach(link => { link.hidden = !link.textContent.toLocaleLowerCase('id').includes(terms); });
    $('#menu-empty').hidden = links.some(link => !link.hidden);
  }
  function find() {
    query.value = ''; filter(); dialog.showModal(); query.focus();
  }
  $('#find-menu').addEventListener('click', find);
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  query.addEventListener('input', filter);
  query.addEventListener('keydown', event => {
    if (event.key === 'Enter') dialog.querySelector('.menu-list a:not([hidden])')?.click();
  });
  document.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault(); if (!dialog.open) find();
    }
    if (event.key === 'Escape' && rail.classList.contains('open')) showRail(false);
  });
  document.querySelectorAll('[data-chart]').forEach(button => button.addEventListener('click', () => {
    document.querySelectorAll('[data-chart]').forEach(item => {
      const active = item === button;
      item.setAttribute('aria-pressed', String(active));
      $('#chart-' + item.dataset.chart).hidden = !active;
    });
  }));
  document.addEventListener('click', event => {
    if (event.target.closest('[data-print]')) window.print();
    event.target.closest('[data-dismiss]')?.closest('.notice')?.remove();
    document.querySelectorAll('.dropdown[open]').forEach(menu => {
      if (!menu.contains(event.target)) menu.open = false;
    });
  });
  document.addEventListener('submit', event => {
    const button = event.submitter;
    const prompt = button?.dataset.confirm || event.target.dataset.confirm;
    if (prompt && !window.confirm(prompt)) { event.preventDefault(); return; }
    if (button?.dataset.loadingLabel) {
      button.textContent = button.dataset.loadingLabel;
      button.setAttribute('aria-busy', 'true');
    }
  });
})();
