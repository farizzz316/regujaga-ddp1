/**
 * ReguJaga Showcase & Welcome Experience (/events)
 * Uses GSAP + ScrollTrigger + SplitText + Lenis + Rough Notation + Lightweight Topology Canvas.
 * Honors prefers-reduced-motion and user motion toggle; degrades gracefully.
 */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import Lenis from "lenis";
import { annotate, annotationGroup } from "rough-notation";
import { prefersReducedMotion } from "./motion-utils.js";

gsap.registerPlugin(ScrollTrigger, SplitText);

(() => {
  let lenis = null;
  let tickerFn = null;
  let mm = null;
  let topologyStop = null;
  const annotations = [];

  /* ---------- Lightweight Volunteer Topology Canvas (Vanta-inspired, 0 WebGL bloat) ---------- */
  function initTopologyCanvas() {
    const canvas = document.querySelector("[data-topology-canvas]");
    if (!canvas) return () => {};
    const ctx = canvas.getContext("2d");
    if (!ctx) return () => {};

    const nodes = [];
    const nodeCount = 26;
    let width = 0;
    let height = 0;
    let rafId = 0;
    let isVisible = true;
    const pointer = { x: -999, y: -999, active: false };

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = Math.max(300, rect.width);
      height = Math.max(220, rect.height);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      if (!nodes.length) {
        for (let i = 0; i < nodeCount; i++) {
          nodes.push({
            x: ((i * 73) % 100) * 0.01 * width,
            y: ((i * 41 + 19) % 100) * 0.01 * height,
            vx: ((i % 2 === 0 ? 1 : -1) * (0.14 + (i % 5) * 0.04)),
            vy: ((i % 3 === 0 ? 1 : -1) * (0.11 + (i % 4) * 0.04)),
            r: i % 5 === 0 ? 3.2 : 2.1,
            accent: i % 6 === 0,
          });
        }
      }
    }

    function drawFrame(animatePositions) {
      ctx.clearRect(0, 0, width, height);
      const maxDist = 128;

      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        if (animatePositions) {
          a.x += a.vx;
          a.y += a.vy;
          if (a.x < 12 || a.x > width - 12) a.vx *= -1;
          if (a.y < 12 || a.y > height - 12) a.vy *= -1;
          a.x = Math.max(12, Math.min(width - 12, a.x));
          a.y = Math.max(12, Math.min(height - 12, a.y));

          if (pointer.active) {
            const dx = pointer.x - a.x;
            const dy = pointer.y - a.y;
            const dist = Math.hypot(dx, dy);
            if (dist > 12 && dist < 140) {
              a.x += dx * 0.008;
              a.y += dy * 0.008;
            }
          }
        }

        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < maxDist) {
            const alpha = (1 - dist / maxDist) * 0.24;
            ctx.strokeStyle = a.accent || b.accent
              ? `rgba(198, 223, 154, ${alpha * 1.35})`
              : `rgba(209, 230, 209, ${alpha})`;
            ctx.lineWidth = a.accent && b.accent ? 1.4 : 0.9;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
      }

      for (const n of nodes) {
        ctx.fillStyle = n.accent ? "rgba(198, 223, 154, 0.85)" : "rgba(229, 241, 218, 0.55)";
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    function loop() {
      if (!isVisible || prefersReducedMotion()) {
        rafId = 0;
        return;
      }
      drawFrame(true);
      rafId = requestAnimationFrame(loop);
    }

    const host = canvas.closest(".showcase-hero");
    const onMove = (e) => {
      const rect = canvas.getBoundingClientRect();
      pointer.x = e.clientX - rect.left;
      pointer.y = e.clientY - rect.top;
      pointer.active = true;
    };
    const onLeave = () => {
      pointer.active = false;
    };
    host?.addEventListener("pointermove", onMove, { passive: true });
    host?.addEventListener("pointerleave", onLeave);

    const observer = new IntersectionObserver(
      (entries) => {
        isVisible = entries[0]?.isIntersecting ?? true;
        if (isVisible && !prefersReducedMotion() && !rafId) {
          rafId = requestAnimationFrame(loop);
        }
      },
      { threshold: 0.05 }
    );
    observer.observe(canvas);

    window.addEventListener("resize", resize);
    resize();
    drawFrame(false);
    if (!prefersReducedMotion()) {
      rafId = requestAnimationFrame(loop);
    }

    return () => {
      if (rafId) cancelAnimationFrame(rafId);
      observer.disconnect();
      host?.removeEventListener("pointermove", onMove);
      host?.removeEventListener("pointerleave", onLeave);
      window.removeEventListener("resize", resize);
    };
  }

  /* ---------- Lenis Smooth Scrolling + GSAP ScrollTrigger Sync ---------- */
  function startSmoothScroll() {
    if (prefersReducedMotion() || lenis) return;
    lenis = new Lenis({
      duration: 1.05,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
      prevent: (node) => Boolean(node.closest("dialog, .table-wrap, [data-lenis-prevent]")),
    });
    lenis.on("scroll", ScrollTrigger.update);
    tickerFn = (time) => lenis?.raf(time * 1000);
    gsap.ticker.add(tickerFn);

  }

  function stopSmoothScroll() {
    if (tickerFn) {
      gsap.ticker.remove(tickerFn);
      tickerFn = null;
    }
    if (lenis) {
      lenis.destroy();
      lenis = null;
    }
  }

  /* ---------- GSAP ScrollTrigger + Accessible SplitText + Rough Notation ---------- */
  function initShowcaseMotion() {
    if (mm) mm.revert();
    annotations.forEach((a) => a.remove());
    annotations.length = 0;

    if (prefersReducedMotion()) {
      stopSmoothScroll();
      gsap.set("[data-reveal], .pillar-card, .hero-stat", { clearProps: "all" });
      return;
    }

    startSmoothScroll();
    mm = gsap.matchMedia();

    mm.add(
      {
        isDesktop: "(min-width: 769px)",
        isMobile: "(max-width: 768px)",
      },
      (context) => {
        const { isDesktop } = context.conditions;

        // Scroll reading progress indicator
        const progressEl = document.querySelector("[data-scroll-progress]");
        if (progressEl) {
          gsap.to(progressEl, {
            scaleX: 1,
            ease: "none",
            scrollTrigger: {
              trigger: document.body,
              start: "top top",
              end: "bottom bottom",
              scrub: 0.25,
            },
          });
        }

        // Accessible Masked Hero Heading Reveal via GSAP SplitText
        const heroHeading = document.querySelector("[data-split-heading]");
        let split = null;
        if (heroHeading) {
          if (!heroHeading.getAttribute("aria-label")) {
            heroHeading.setAttribute("aria-label", heroHeading.textContent.trim());
          }
          split = new SplitText(heroHeading, {
            type: "lines,words",
            linesClass: "split-line-mask",
          });
          split.lines.forEach((line) => line.setAttribute("aria-hidden", "true"));
          gsap.from(split.words, {
            yPercent: 110,
            opacity: 0,
            duration: isDesktop ? 0.72 : 0.55,
            ease: "power3.out",
            stagger: 0.035,
            clearProps: "transform",
          });
        }

        // Staggered hero metadata & stats
        gsap.from(".hero-stagger", {
          y: 16,
          opacity: 0,
          duration: 0.52,
          stagger: 0.06,
          delay: 0.14,
          ease: "power3.out",
          clearProps: "transform,opacity",
        });

        // Pillar Bento cards on scroll
        const pillars = gsap.utils.toArray(".pillar-card");
        if (pillars.length) {
          gsap.from(pillars, {
            y: 26,
            opacity: 0,
            duration: 0.58,
            stagger: 0.08,
            ease: "power3.out",
            clearProps: "transform,opacity",
            scrollTrigger: {
              trigger: ".pillar-grid",
              start: "top 85%",
              once: true,
            },
          });
        }

        // Editorial workflow timeline steps
        const steps = gsap.utils.toArray(".showcase-step");
        if (steps.length) {
          gsap.from(steps, {
            x: isDesktop ? -20 : 0,
            y: isDesktop ? 0 : 18,
            opacity: 0,
            duration: 0.5,
            stagger: 0.09,
            ease: "power2.out",
            clearProps: "transform,opacity",
            scrollTrigger: {
              trigger: ".showcase-steps",
              start: "top 86%",
              once: true,
            },
          });
        }

        // Rough Notation editorial highlights (runs after hero entrance settles so coordinates are exact)
        const rnTargets = document.querySelectorAll("[data-rough]");
        if (rnTargets.length) {
          const created = [];
          rnTargets.forEach((el) => {
            const type = el.dataset.rough || "underline";
            const color = el.dataset.roughColor || "#c6df9a";
            const inst = annotate(el, {
              type,
              color,
              strokeWidth: 2,
              padding: type === "highlight" ? 3 : 2,
              animationDuration: 580,
              iterations: 1,
            });
            created.push(inst);
            annotations.push(inst);
          });
          const group = annotationGroup(created);
          gsap.delayedCall(0.75, () => {
            if (!prefersReducedMotion()) group.show();
          });
        }

        return () => {
          split?.revert();
        };
      }
    );
  }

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

  topologyStop = initTopologyCanvas();
  initShowcaseMotion();

  window.addEventListener("regujaga:motionchange", () => {
    topologyStop?.();
    topologyStop = initTopologyCanvas();
    initShowcaseMotion();
  });
})();
