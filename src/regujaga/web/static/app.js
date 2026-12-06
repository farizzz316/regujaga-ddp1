(() => {
  const $ = (selector) => document.querySelector(selector);
  const rail = $('#sidebar'), shade = $('#rail-shade'), toggle = $('#toggle-nav');
  const workspace = $('.workspace'), skip = $('.skip'), mobile = matchMedia('(max-width:940px)');
  const compactButton = $('#compact-nav'), shell = $('.shell');
  function compact(enabled) {
    shell.classList.toggle('compact', enabled);
    compactButton.setAttribute('aria-pressed', String(enabled));
    const label = enabled ? 'Perluas navigasi' : 'Ringkas navigasi';
    compactButton.setAttribute('aria-label', label);
    compactButton.title = label;
  }
  try { compact(localStorage.getItem('regujaga.compactNav') === 'true'); } catch {}
  compactButton.hidden = false;
  compactButton.addEventListener('click', () => {
    const enabled = !shell.classList.contains('compact');
    compact(enabled);
    try { localStorage.setItem('regujaga.compactNav', String(enabled)); } catch {}
  });
  const graphChoice = $('[data-graph-seat]');
  if (graphChoice) {
    $('[data-graph-tools]').hidden = false;
    graphChoice.addEventListener('change', () => {
      for (const edge of graphChoice.closest('figure').querySelectorAll('line[data-seat]')) {
        edge.classList.toggle('unrelated', Boolean(graphChoice.value && edge.dataset.seat !== graphChoice.value));
      }
    });
  }
  document.querySelectorAll('[data-plan-detail]').forEach(link => {
    link.addEventListener('click', () => {
      const detail = document.getElementById(link.dataset.planDetail);
      detail.open = true;
      detail.querySelector('summary').focus();
    });
  });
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
  const outcomeFilter = $('[data-outcome-filter]');
  if (outcomeFilter) {
    const rows = [...document.querySelectorAll('[data-outcome]')];
    function showOutcomes() {
      const selected = outcomeFilter.value;
      rows.forEach(row => { row.hidden = Boolean(selected && row.dataset.outcome !== selected); });
      $('[data-outcome-count]').textContent = rows.filter(row => !row.hidden).length + ' skenario ditampilkan';
    }
    $('[data-filter-controls]').hidden = false;
    outcomeFilter.addEventListener('change', showOutcomes);
    showOutcomes();
    document.querySelectorAll('[data-try-absence]').forEach(link => link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const field = $('#profil-cadangan [name=vid]');
      if (!field) return;
      event.preventDefault();
      field.value = link.dataset.tryAbsence;
      field.scrollIntoView({block: 'center'});
      field.focus({preventScroll: true});
    }));
  }

  const attendance = $('[data-attendance-filter]');
  if (attendance) {
    const rows = [...document.querySelectorAll('[data-attendance-row]')];
    const tools = $('[data-attendance-tools]');
    tools.hidden = false;
    attendance.addEventListener('input', () => {
      const term = attendance.value.trim().toLocaleLowerCase('id');
      rows.forEach(row => {
        const identity = [row.cells[0].textContent, row.cells[2].textContent].join(' ');
        row.hidden = !identity.toLocaleLowerCase('id').includes(term);
      });
      tools.querySelector('output').textContent = rows.filter(row => !row.hidden).length + ' penempatan ditampilkan';
    });
  }

  const formatChoice = $('[data-format-choice]');
  if (formatChoice) {
    const select = formatChoice.querySelector('select');
    function showFormat() {
      document.querySelectorAll('[data-format]').forEach(group => {
        group.hidden = group.dataset.format !== select.value;
        group.disabled = group.hidden;
        group.querySelectorAll('input[type=file]').forEach(input => { input.required = !group.hidden; });
      });
    }
    formatChoice.hidden = false;
    select.addEventListener('change', showFormat);
    showFormat();
  }

  const selectedCount = $('[data-selected-count]');
  if (selectedCount) {
    const form = selectedCount.closest('form');
    const update = () => {
      const count = form.querySelectorAll('[name=selected]:checked').length;
      selectedCount.textContent = count + ' relawan dipilih';
      form.querySelector('button').disabled = count === 0;
    };
    form.addEventListener('change', update);
    update();
  }

  let nextError = 0;
  document.addEventListener('invalid', event => {
    const input = event.target;
    if (!input.matches('input,select,textarea')) return;
    let note = document.getElementById(input.dataset.errorId || '');
    if (!note) {
      note = document.createElement('span');
      note.id = 'field-error-' + (++nextError);
      note.className = 'field-error';
      input.dataset.errorId = note.id;
      input.insertAdjacentElement('afterend', note);
      input.setAttribute('aria-describedby', [input.getAttribute('aria-describedby'),note.id].filter(Boolean).join(' '));
    }
    note.textContent = input.validity.valueMissing ? 'Isi kolom ini sebelum melanjutkan.' : input.validationMessage;
    input.setAttribute('aria-invalid', 'true');
  }, true);
  function clearError(event) {
    const input = event.target;
    if (!input.dataset.errorId || !input.validity.valid) return;
    document.getElementById(input.dataset.errorId)?.remove();
    const rest = input.getAttribute('aria-describedby').split(' ').filter(id => id !== input.dataset.errorId);
    if (rest.length) input.setAttribute('aria-describedby',rest.join(' '));
    else input.removeAttribute('aria-describedby');
    input.removeAttribute('aria-invalid');
    delete input.dataset.errorId;
  }
  document.addEventListener('input', clearError);
  document.addEventListener('change', clearError);

  const backForm = $('[data-back-form]');
  if (backForm && document.referrer && new URL(document.referrer).origin === location.origin) {
    backForm.hidden = false;
    backForm.addEventListener('click', () => history.back());
  }
  // Make only overflowing data tables additional keyboard stops.
  const tableObserver = new ResizeObserver(entries => {
    entries.forEach(({target}) => {
      if (target.clientWidth && target.scrollWidth > target.clientWidth + 1) {
        target.tabIndex = 0;
        target.setAttribute('role', 'region');
        if (!target.hasAttribute('aria-label')) {
          const title = target.closest('section, details')?.querySelector('h2, h3, summary');
          target.setAttribute('aria-label', 'Tabel ' + (title?.textContent.trim() || 'data acara'));
        }
      } else if (!target.hasAttribute('data-fixed-tabstop')) {
        target.removeAttribute('tabindex');
      }
    });
  });
  document.querySelectorAll('.table-wrap').forEach(table => {
    if (table.hasAttribute('tabindex')) table.dataset.fixedTabstop = '';
    tableObserver.observe(table);
  });
})();
