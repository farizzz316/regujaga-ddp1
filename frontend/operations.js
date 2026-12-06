import { animate } from "motion/mini";

const preference = matchMedia("(prefers-reduced-motion: reduce)");
const active = new Set();
function enter(elements, offset = 6) {
  if (preference.matches) return;
  elements.forEach((element, index) => {
    const effect = animate(element, {
      opacity: [0.7, 1], transform: [`translateY(${offset}px)`, "translateY(0)"]
    }, { duration: 0.19, delay: Math.min(index, 4) * 0.025, ease: "easeOut" });
    active.add(effect);
    effect.then(() => active.delete(effect));
  });
}
preference.addEventListener("change", () => {
  if (preference.matches) {
    for (const effect of active) effect.complete();
    active.clear();
  }
});
enter(document.querySelectorAll(".coverage-lead, .dispatch, .chart-panel, .risks, .proposal, .case-note, .simulation-results > div"));
document.addEventListener("toggle", event => {
  if (event.target.matches("details[open]")) enter([...event.target.querySelectorAll(".handover-node")].slice(0, 8), 4);
}, true);
document.addEventListener("click", event => {
  const chart = event.target.closest("[data-chart]");
  if (chart) enter(document.querySelectorAll(`#chart-${chart.dataset.chart} .bar-row:nth-child(-n+6)`), 3);
});

// Keep the server's value available to assistive technology throughout the short count.
const figure = document.querySelector("[data-coverage]");
if (figure && !preference.matches) {
  const finalText = figure.textContent;
  const value = Number(finalText);
  if (Number.isFinite(value) && value > 0) {
    const start = performance.now();
    function tick(now) {
      const progress = preference.matches ? 1 : Math.min(1, (now - start) / 280);
      figure.textContent = progress === 1 ? finalText : String(Math.round(value * progress));
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
}
