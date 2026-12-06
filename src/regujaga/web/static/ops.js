for (const form of document.querySelectorAll("[data-ops-form]")) {
  const selector = form.querySelector("[data-switch]");
  function showFields() {
    for (const group of form.querySelectorAll("[data-show]")) {
      const visible = group.dataset.show.split(" ").includes(selector.value);
      group.hidden = !visible;
      // Beberapa tema memberi display eksplisit pada label.
      group.style.display = visible ? "" : "none";
      for (const field of group.querySelectorAll("input,select")) field.disabled = !visible;
    }
  }
  selector.addEventListener("change", showFields);
  showFields();
}

const choice = document.querySelector('[data-recovery-choice]');
if (choice) {
  const impact = document.querySelector('[data-recovery-impact]');
  function showImpact() {
    const option = choice.selectedOptions[0];
    impact.textContent = option.textContent + ' · ' + option.dataset.impact;
    impact.hidden = false;
  }
  choice.addEventListener('change', showImpact);
  showImpact();
}
