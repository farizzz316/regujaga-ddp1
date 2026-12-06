/**
 * ReguJaga Command Center Motion (dashboard.html)
 * Bento Grid entrance, animated SVG radial coverage gauge, Number Tickers,
 * interactive chart tooltips, pointer spotlight, and Rough Notation emphasis.
 */
import { animate, stagger } from "motion";
import { annotate } from "rough-notation";
import {
  MOTION_DURATION,
  MOTION_EASE,
  MOTION_SPRING,
  animateNumber,
  prefersReducedMotion,
} from "./motion-utils.js";

(() => {
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  /* ---------- Animated SVG Coverage Ring ---------- */
  function initCoverageRing() {
    const ring = document.querySelector("[data-coverage-ring]");
    if (!ring) return;
    const pct = Math.max(0, Math.min(100, Number.parseFloat(ring.dataset.coverage || "0") || 0));
    const circumference = 100;
    ring.style.strokeDasharray = `${circumference}`;
    const targetOffset = circumference * (1 - pct / 100);

    if (prefersReducedMotion()) {
      ring.style.strokeDashoffset = `${targetOffset}`;
      return;
    }

    ring.style.strokeDashoffset = `${circumference}`;
    animate(
      ring,
      { strokeDashoffset: [circumference, targetOffset] },
      { duration: 0.72, delay: 0.12, ease: MOTION_EASE.out }
    );
  }

  /* ---------- Number Tickers ---------- */
  function initTickers() {
    $$("[data-ticker]").forEach((el) => {
      const suffix = el.dataset.suffix || "";
      const decimals = Number.parseInt(el.dataset.decimals || "0", 10) || 0;
      animateNumber(el, { duration: 600, suffix, decimals });
    });
  }

  /* ---------- Bento Grid Staggered Entrance ---------- */
  function initBentoEntrance() {
    if (prefersReducedMotion()) return;
    const cards = $$(".bento-card");
    if (cards.length) {
      animate(
        cards,
        { opacity: [0, 1], y: [14, 0] },
        {
          duration: MOTION_DURATION.standard,
          delay: stagger(0.045, { startDelay: 0.05 }),
          ease: MOTION_EASE.out,
        }
      );
    }

    const bars = $$(".chart-list:not([hidden]) .bar-fill, .workloads .bar-fill");
    if (bars.length) {
      animate(
        bars,
        { scaleX: [0, 1] },
        {
          duration: MOTION_DURATION.complex,
          delay: stagger(0.035, { startDelay: 0.14 }),
          ease: MOTION_EASE.out,
        }
      );
    }
  }

  /* ---------- Pointer Spotlight on Bento Cards ---------- */
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
    let activeCard = null;
    let frame = 0;
    let lastX = 0;
    let lastY = 0;

    document.addEventListener(
      "pointermove",
      (event) => {
        if (prefersReducedMotion()) return;
        const card = event.target.closest(".bento-card, .briefing");
        if (!card) return;
        activeCard = card;
        lastX = event.clientX;
        lastY = event.clientY;
        if (frame) return;
        frame = requestAnimationFrame(() => {
          frame = 0;
          if (!activeCard) return;
          const rect = activeCard.getBoundingClientRect();
          activeCard.style.setProperty("--mx", `${lastX - rect.left}px`);
          activeCard.style.setProperty("--my", `${lastY - rect.top}px`);
        });
      },
      { passive: true }
    );
  }

  /* ---------- Rough Notation on Decision CTA ---------- */
  let decisionAnnotation = null;
  function initDecisionAnnotation() {
    decisionAnnotation?.remove();
    decisionAnnotation = null;
    const target = document.querySelector("[data-decision-highlight]");
    if (!target || prefersReducedMotion()) return;
    decisionAnnotation = annotate(target, {
      type: "underline",
      color: "#c6df9a",
      strokeWidth: 2,
      padding: 3,
      iterations: 1,
      animationDuration: 520,
    });
    setTimeout(() => {
      if (!prefersReducedMotion()) decisionAnnotation?.show();
    }, 260);
  }

  /* ---------- Interactive Segmented Switch Pill ---------- */
  const segment = document.querySelector(".segment");
  if (segment) {
    const buttons = $$("button", segment);
    const updateSegmentIndicator = () => {
      const pressed = segment.querySelector('[aria-pressed="true"]');
      if (!pressed || prefersReducedMotion()) return;
      animate(pressed, { scale: [0.96, 1] }, MOTION_SPRING.snappy);
    };
    buttons.forEach((btn) => btn.addEventListener("click", updateSegmentIndicator));
  }

  initCoverageRing();
  initTickers();
  initBentoEntrance();
  initDecisionAnnotation();

  window.addEventListener("regujaga:motionchange", (e) => {
    if (e.detail?.mode === "reduced") {
      decisionAnnotation?.remove();
      initCoverageRing();
    } else {
      initDecisionAnnotation();
    }
  });
})();
