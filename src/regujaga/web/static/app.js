(() => {
  const $ = (selector) => document.querySelector(selector);
  const rail = $('#sidebar'), shade = $('#rail-shade'), toggle = $('#toggle-nav');
  const workspace = $('.workspace'), skip = $('.skip'), mobile = matchMedia('(max-width:940px)');
  function showRail(open, restore = true) {
    rail.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    workspace.inert = open;
    skip.inert = open;
    shade.hidden = !open;
    if (open) {
      rail.setAttribute('role', 'dialog');
      rail.setAttribute('aria-modal', 'true');
      (rail.querySelector('[aria-current=page]') || $('#close-nav')).focus();
    } else {
      rail.removeAttribute('role');
      rail.removeAttribute('aria-modal');
      if (restore) toggle.focus();
    }
  }
  toggle.addEventListener('click', () => showRail(true));
  $('#close-nav').addEventListener('click', () => showRail(false));
  shade.addEventListener('click', () => showRail(false));
  mobile.addEventListener('change', event => {
    if (!event.matches && rail.classList.contains('open')) showRail(false, false);
  });
  rail.addEventListener('keydown', event => {
    if (!rail.classList.contains('open') || event.key !== 'Tab') return;
    const items = rail.querySelectorAll('a[href], button');
    const first = items[0], last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault(); last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault(); first.focus();
    }
  });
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
      event.preventDefault();
      if (rail.classList.contains('open')) showRail(false);
      if (!dialog.open) find();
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
    const prompt = event.submitter?.dataset.confirm || event.target.dataset.confirm;
    if (prompt && !window.confirm(prompt)) { event.preventDefault(); return; }
    if (event.target.hasAttribute('data-planning-form')) {
      const progress = event.target.querySelector('[role=status]');
      progress.hidden = false;
      event.target.setAttribute('aria-busy', 'true');
    }
  });
})();
