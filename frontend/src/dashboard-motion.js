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

  /* ---------- Rough Notation on Decision CTA ---------- */
  let decisionAnnotation = null;
  function initDecisionAnnotation() {
    decisionAnnotation?.remove();
    decisionAnnotation = null;
    const target = document.querySelector("[data-decision-highlight]");
    if (!target || prefersReducedMotion()) return;
    decisionAnnotation = annotate(target, {
      type: "underline",
      color: "#59368b",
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

  initTickers();
  initBentoEntrance();
  initDecisionAnnotation();

  window.addEventListener("regujaga:motionchange", (e) => {
    if (e.detail?.mode === "reduced") {
      decisionAnnotation?.remove();
    } else {
      initDecisionAnnotation();
    }
  });
})();
