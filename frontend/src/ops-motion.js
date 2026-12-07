/**
 * ReguJaga Operational Microinteractions
 * Board Timeline tooltips & shift entrance, Interactive Bipartite Witness Graph,
 * Planning N-1 outcome strip & counterfactual transitions, Incident handover flow,
 * and Lab Trace animation polish.
 */
import { animate, stagger } from "motion";
import { MOTION_DURATION, MOTION_EASE, MOTION_SPRING, prefersReducedMotion } from "./motion-utils.js";

(() => {
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  for (const link of $$("[data-plan-detail]")) {
    link.addEventListener("click", () => {
      const detail = document.getElementById(link.dataset.planDetail);
      detail.open = true;
      detail.querySelector("summary").focus();
    });
  }
  for (const link of $$("[data-scenario-link]")) {
    link.addEventListener("click", () => {
      const row = document.getElementById(decodeURIComponent(link.hash.slice(1)));
      if (!row) return;
      const filter = document.querySelector("[data-outcome-filter]");
      if (row.hidden && filter) {
        filter.value = "";
        filter.dispatchEvent(new Event("change"));
      }
      const details = row.querySelector("details");
      if (details) details.open = true;
      row.focus();
    });
  }
  for (const player of $$("[data-replay]")) {
    const steps = $$(".replay-step", player);
    const controls = player.querySelector("[data-replay-controls]");
    const routes = player.closest("details").querySelectorAll(".exchange-map a");
    const play = controls.querySelector("[data-run]");
    const prev = controls.querySelector("[data-prev]");
    const next = controls.querySelector("[data-next]");
    let index = 0;
    let timer;
    function pause() {
      clearInterval(timer);
      timer = undefined;
      play.textContent = "Putar ulang";
    }
    function show(i, all = false) {
      index = i;
      steps.forEach((step, n) => { step.hidden = !all && n !== i; });
      if (!all && controls.hidden === false && !prefersReducedMotion()) {
        animate(steps[i].querySelectorAll("li"), { opacity: [0.65, 1], y: [4, 0] },
          { duration: 0.18, delay: stagger(0.06) });
      }
      routes.forEach(route => route.classList.toggle("current", !all && route.dataset.exchangeSeat === steps[i].dataset.exchangeSeat));
      prev.disabled = i === 0;
      next.disabled = i === steps.length - 1;
      player.querySelector("output").textContent = all ? steps.length + " perubahan" : "Perubahan " + (i + 1) + " dari " + steps.length;
    }
    prev.onclick = () => { pause(); show(index - 1); };
    next.onclick = () => { pause(); show(index + 1); };
    controls.querySelector("[data-all]").onclick = () => { pause(); show(0, true); };
    play.onclick = () => {
      if (timer) { pause(); return; }
      show(0);
      if (steps.length < 2) return;
      play.textContent = "Jeda";
      timer = setInterval(() => {
        show(index + 1);
        if (index === steps.length - 1) pause();
      }, 1500);
    };
    player.closest("details").addEventListener("toggle", event => { if (!event.target.open) pause(); });
    document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
    window.addEventListener("pagehide", pause);
    play.disabled = steps.length < 2;
    controls.hidden = false;
    show(0);
  }
  /* ---------- Sliding Tab Highlight Feedback ---------- */
  const activeTab = document.querySelector(".view-tabs a[aria-current]");
  if (activeTab && !prefersReducedMotion()) {
    animate(activeTab, { opacity: [0.75, 1] }, { duration: MOTION_DURATION.micro });
  }

  /* ---------- Timeline Shift Blocks Entrance & Rich Floating Tooltip ---------- */
  const timeline = document.querySelector(".timeline");
  if (timeline) {
    const blocks = $$(".shift-block", timeline);
    const tools = document.querySelector("[data-overlap-tools]");
    if (tools) {
      const lanes = $$(".lane[data-seat]", timeline);
      const select = tools.querySelector("select");
      const update = () => {
        const pivot = lanes.find(lane => lane.dataset.seat === select.value);
        let count = 0;
        for (const lane of lanes) {
          const overlaps = pivot && Number(lane.dataset.start) < Number(pivot.dataset.end)
            && Number(lane.dataset.end) > Number(pivot.dataset.start);
          lane.classList.toggle("overlap", Boolean(overlaps));
          lane.classList.toggle("pivot", lane === pivot);
          if (overlaps && lane !== pivot) count++;
        }
        tools.querySelector("output").textContent = pivot
          ? pivot.dataset.seat + " · " + count + " posisi lain pada papan ini bertumpang tindih waktunya."
          : "";
      };
      select.addEventListener("change", update);
      tools.hidden = false;
      update();
    }
    if (blocks.length && !prefersReducedMotion() && blocks.length <= 80) {
      animate(
        blocks,
        { opacity: [0, 1], x: [-8, 0] },
        {
          duration: MOTION_DURATION.standard,
          delay: stagger(0.025, { startDelay: 0.04 }),
          ease: MOTION_EASE.out,
        }
      );
    }

    let tip = null;
    const inspectorText = document.querySelector("[data-inspector-text]");
    const defaultInspector = inspectorText?.textContent || "";
    function showTip(block) {
      const info = block.dataset.tip || block.getAttribute("aria-label") || block.title;
      if (!info) return;
      if (inspectorText) inspectorText.textContent = info;
      if (!tip) {
        tip = document.createElement("div");
        tip.className = "rj-floating-tip";
        tip.setAttribute("role", "tooltip");
        document.body.appendChild(tip);
      }
      tip.textContent = info;
      tip.hidden = false;
      const rect = block.getBoundingClientRect();
      const tipRect = tip.getBoundingClientRect();
      const top = Math.max(8, rect.top - tipRect.height - 8);
      const left = Math.min(
        window.innerWidth - tipRect.width - 12,
        Math.max(12, rect.left + rect.width / 2 - tipRect.width / 2)
      );
      tip.style.top = `${top}px`;
      tip.style.left = `${left}px`;
      if (!prefersReducedMotion()) {
        animate(tip, { opacity: [0, 1], y: [4, 0] }, { duration: MOTION_DURATION.instant });
      }
    }
    function hideTip() {
      if (tip) tip.hidden = true;
      if (inspectorText) inspectorText.textContent = defaultInspector;
    }
    document.addEventListener("keydown", e => { if (e.key === "Escape") hideTip(); });
    blocks.forEach((block) => {
      block.addEventListener("pointerenter", () => showTip(block));
      block.addEventListener("pointerleave", hideTip);
      block.addEventListener("focus", () => showTip(block));
      block.addEventListener("blur", hideTip);
    });
    document.querySelector(".timeline-pan")?.addEventListener("scroll", hideTip, { passive: true });
  }

  /* ---------- Interactive Bipartite Witness Graph (board_matrix.html) ---------- */
  const witnessGraph = document.querySelector(".witness-graph");
  if (witnessGraph) {
    const svg = witnessGraph.querySelector("svg");
    const lines = $$("line[data-seat][data-person]", svg);
    const nodes = $$("[data-node-id]", svg);
    const readout = witnessGraph.querySelector("[data-graph-readout]");

    function highlightNode(kind, id) {
      witnessGraph.classList.add("is-filtering");
      let matches = 0;
      lines.forEach((line) => {
        const hit = kind === "seat" ? line.dataset.seat === id : line.dataset.person === id;
        line.classList.toggle("is-active", hit);
        line.classList.toggle("is-dimmed", !hit);
        if (hit) matches++;
      });
      nodes.forEach((node) => {
        const isSelf = node.dataset.nodeId === id;
        const connected = lines.some(
          (l) =>
            (kind === "seat" && l.dataset.seat === id && l.dataset.person === node.dataset.nodeId) ||
            (kind === "person" && l.dataset.person === id && l.dataset.seat === node.dataset.nodeId)
        );
        node.classList.toggle("is-active", isSelf || connected);
        node.classList.toggle("is-dimmed", !isSelf && !connected);
      });
      if (readout) {
        const label = svg.querySelector(`[data-node-id="${id}"]`)?.dataset.nodeLabel || id;
        readout.textContent = `${label} · ${matches} hubungan kandidat/kursi`;
      }
    }

    function clearHighlight() {
      witnessGraph.classList.remove("is-filtering");
      lines.forEach((l) => l.classList.remove("is-active", "is-dimmed"));
      nodes.forEach((n) => n.classList.remove("is-active", "is-dimmed"));
      if (readout) {
        readout.textContent = "Arahkan atau fokuskan simpul K/R untuk menelusuri pasangan.";
      }
    }

    const selection = witnessGraph.querySelector('[data-graph-seat]');
    if (selection) {
      selection.closest('label').hidden = false;
      selection.addEventListener('change', () => selection.value ? highlightNode('seat', selection.value) : clearHighlight());
    }
    function restoreSelection() {
      if (selection?.value) highlightNode('seat', selection.value);
      else clearHighlight();
    }
    nodes.forEach((node) => {
      const kind = node.dataset.nodeKind;
      const id = node.dataset.nodeId;
      node.addEventListener("pointerenter", () => highlightNode(kind, id));
      node.addEventListener("focus", () => highlightNode(kind, id));
      node.addEventListener("pointerleave", restoreSelection);
      node.addEventListener("blur", restoreSelection);
    });

    const details = witnessGraph.closest("details");
    const animateGraphPaths = () => {
      if (prefersReducedMotion()) return;
      lines.forEach((line, idx) => {
        const x1 = Number(line.getAttribute("x1"));
        const y1 = Number(line.getAttribute("y1"));
        const x2 = Number(line.getAttribute("x2"));
        const y2 = Number(line.getAttribute("y2"));
        const len = Math.hypot(x2 - x1, y2 - y1);
        line.style.strokeDasharray = line.classList.contains("possible") ? "4 4" : `${len}`;
        if (!line.classList.contains("possible")) {
          animate(
            line,
            { strokeDashoffset: [len, 0] },
            { duration: 0.45, delay: idx * 0.04, ease: MOTION_EASE.out }
          );
        } else {
          animate(line, { opacity: [0, 1] }, { duration: 0.35, delay: idx * 0.03 });
        }
      });
    };
    if (details?.open) animateGraphPaths();
    details?.addEventListener("toggle", () => {
      if (details.open) animateGraphPaths();
    });
  }

  /* ---------- Planning N-1 Outcome Strip & Result Panels ---------- */
  const outcomeStrip = document.querySelector(".outcome-strip");
  if (outcomeStrip && !prefersReducedMotion()) {
    animate(
      outcomeStrip,
      { scaleX: [0.15, 1], opacity: [0.6, 1] },
      { duration: MOTION_DURATION.complex, ease: MOTION_EASE.out }
    );
  }

  /* ---------- Incident Proposal & Handover Chain Entrance ---------- */
  const proposals = $$(".proposal-grid .proposal");
  if (proposals.length && !prefersReducedMotion()) {
    animate(
      proposals,
      { opacity: [0, 1], y: [12, 0] },
      { duration: MOTION_DURATION.standard, delay: stagger(0.08), ease: MOTION_EASE.out }
    );
  }

  $$(".handover-chain").forEach((chain) => {
    const details = chain.closest("details");
    const runFlow = () => {
      if (prefersReducedMotion()) return;
      const items = $$(".handover-node", chain);
      if (items.length) {
        animate(
          items,
          { opacity: [0, 1], x: [-8, 0] },
          { duration: MOTION_DURATION.micro, delay: stagger(0.05), ease: MOTION_EASE.out }
        );
      }
    };
    details?.addEventListener("toggle", () => {
      if (details.open) runFlow();
    });
  });

  /* ---------- Conditional Ops Form Smooth Reveal ---------- */
  const opsSelect = document.querySelector("[data-ops-form] [data-switch]");
  opsSelect?.addEventListener("change", () => {
    if (prefersReducedMotion()) return;
    const shown = $$("[data-ops-form] [data-show]:not([hidden])");
    if (shown.length) {
      animate(shown, { opacity: [0.4, 1], y: [4, 0] }, { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out });
    }
  });

  /* ---------- Simulation & Benchmark Bars Entrance ---------- */
  const simBars = $$(".simulation-results > div, #hasil tbody tr");
  if (simBars.length && !prefersReducedMotion() && simBars.length <= 20) {
    animate(
      simBars,
      { opacity: [0, 1], y: [8, 0] },
      { duration: MOTION_DURATION.standard, delay: stagger(0.04), ease: MOTION_EASE.out }
    );
  }

  /* ---------- Exchange Map Path Draw (ops_incidents.html) ---------- */
  $$(".oi-exchange-map").forEach((mapEl) => {
    const details = mapEl.closest("details");
    const animateMap = () => {
      if (prefersReducedMotion()) return;
      const paths = $$("path", mapEl);
      paths.forEach((p, idx) => {
        if (typeof p.getTotalLength !== "function") return;
        const len = p.getTotalLength();
        p.style.strokeDasharray = p.classList.contains("gap") ? "4 4" : `${len}`;
        if (!p.classList.contains("gap")) {
          animate(p, { strokeDashoffset: [len, 0] }, { duration: 0.42, delay: idx * 0.025, ease: MOTION_EASE.out });
        }
      });
    };
    if (!details || details.open) animateMap();
    details?.addEventListener("toggle", () => {
      if (details.open) animateMap();
    });
  });

  /* ---------- Trace Player Step Transition ---------- */
  const tracePlayer = document.querySelector("[data-trace-player]");
  if (tracePlayer) {
    const steps = $$("[data-trace-step]", tracePlayer);
    const back = tracePlayer.querySelector("[data-back]");
    const forward = tracePlayer.querySelector("[data-forward]");
    const slider = tracePlayer.querySelector("[data-step-index]");
    const strip = tracePlayer.querySelector("[data-trace-strip]");
    const animateVisibleStep = () => {
      if (prefersReducedMotion()) return;
      const active = steps.find((s) => !s.hidden);
      if (active) {
        animate(active, { opacity: [0, 1], y: [6, 0] }, { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out });
      }
    };
    back?.addEventListener("click", animateVisibleStep);
    forward?.addEventListener("click", animateVisibleStep);
    slider?.addEventListener("input", animateVisibleStep);
    strip?.addEventListener("click", animateVisibleStep);
  }
})();
