for (const player of document.querySelectorAll('[data-trace-player]')) {
  const steps = Array.from(player.querySelectorAll('[data-trace-step]'));
  const controls = player.querySelector('[data-trace-controls]');
  const back = controls.querySelector('[data-back]');
  const forward = controls.querySelector('[data-forward]');
  const status = controls.querySelector('[data-trace-status]');
  const slider = controls.querySelector('[data-step-index]');
  const play = controls.querySelector('[data-play]');
  const speed = controls.querySelector('[data-speed]');
  const strip = player.querySelector('[data-trace-strip]');
  const jumps = Array.from(strip.querySelectorAll('[data-jump]'));
  strip.hidden = false;
  strip.addEventListener('click', event => {
    const button = event.target.closest('[data-jump]');
    if (button) { pause(); show(Number(button.dataset.jump)); }
  });
  controls.querySelector('[data-reset]').addEventListener('click', () => { pause(); show(0); });
  let timer = null;
  let index = 0;
  function pause() {
    clearInterval(timer);
    timer = null;
    play.textContent = 'Putar jejak';
    play.setAttribute('aria-pressed', 'false');
  }
  function show(i) {
    index = i;
    steps.forEach((step, n) => { step.hidden = n !== index; });
    jumps.forEach((button, n) => button.setAttribute("aria-pressed", String(n === i)));
    slider.value = String(index + 1);
    back.disabled = index === 0;
    forward.disabled = index === steps.length - 1;
    if (index === steps.length - 1) pause();
    status.textContent = `Langkah ${index + 1} dari ${steps.length}`;
  }
  controls.hidden = false;
  play.disabled = steps.length < 2;
  play.addEventListener('click', () => {
    if (timer !== null) { pause(); return; }
    if (index === steps.length - 1) show(0);
    play.textContent = 'Jeda jejak';
    play.setAttribute('aria-pressed', 'true');
    timer = setInterval(() => show(index + 1), Number(speed.value));
  });
  speed.addEventListener('change', () => {
    if (timer !== null) {
      clearInterval(timer);
      timer = setInterval(() => show(index + 1), Number(speed.value));
    }
  });
  for (const control of [back, forward, slider]) {
    control.addEventListener(control === slider ? 'input' : 'click', pause);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  window.addEventListener('pagehide', pause);
  back.addEventListener('click', () => show(index - 1));
  forward.addEventListener('click', () => show(index + 1));
  slider.addEventListener('input', () => show(Number(slider.value) - 1));
  show(0);
}
