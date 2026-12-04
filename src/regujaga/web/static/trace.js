for (const player of document.querySelectorAll('[data-trace-player]')) {
  const steps = Array.from(player.querySelectorAll('[data-trace-step]'));
  const controls = player.querySelector('[data-trace-controls]');
  const back = controls.querySelector('[data-back]');
  const forward = controls.querySelector('[data-forward]');
  const status = controls.querySelector('[data-trace-status]');
  const slider = controls.querySelector('[data-step-index]');
  let index = 0;
  function show(i) {
    index = i;
    steps.forEach((step, n) => { step.hidden = n !== index; });
    slider.value = String(index + 1);
    back.disabled = index === 0;
    forward.disabled = index === steps.length - 1;
    status.textContent = `Langkah ${index + 1} dari ${steps.length}`;
  }
  controls.hidden = false;
  back.addEventListener('click', () => show(index - 1));
  forward.addEventListener('click', () => show(index + 1));
  slider.addEventListener('input', () => show(Number(slider.value) - 1));
  show(0);
}
