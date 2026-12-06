import { prefersReducedMotion } from "./motion-utils.js";

const book = document.querySelector("[data-story]");
if (book) {
  const buttons = [...book.querySelectorAll("[data-story-button]")];
  const panels = [...book.querySelectorAll("[data-story-panel]")];
  const select = index => {
    panels.forEach((panel, i) => { panel.hidden = index !== i; });
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
  };
  book.querySelector("[data-story-controls]").hidden = false;
  buttons.forEach((button, i) => button.addEventListener("click", () => select(i)));
  select(0);
}


// The study and story work before the optional animation libraries load.
function loadExpressiveMotion() {
  if (!prefersReducedMotion()) import("./guide-motion.js");
}
loadExpressiveMotion();
window.addEventListener("regujaga:motionchange", loadExpressiveMotion);
