import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import Lenis from "lenis";
import { prefersReducedMotion } from "./motion-utils.js";

gsap.registerPlugin(ScrollTrigger, SplitText);

(() => {
  let lenis = null;
  let tickerFn = null;
  let mm = null;
  let rafId = null;
  let observer = null;
  let resizeHandler = null;

  /* ---------- Organic Botanical Network Topology Canvas ---------- */
  function stopTopologyCanvas() {
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
    if (resizeHandler) {
      window.removeEventListener("resize", resizeHandler);
      resizeHandler = null;
    }
    observer?.disconnect();
    observer = null;
  }

  function startTopologyCanvas() {
    stopTopologyCanvas();
    const canvas = document.querySelector("[data-topology-canvas]");
    if (!canvas || prefersReducedMotion()) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let visible = true;
    const nodes = Array.from({ length: 18 }, (_, i) => ({
      bx: (0.1 + ((i * 37) % 80) / 100),
      by: (0.12 + ((i * 53) % 76) / 100),
      phase: i * 0.9,
      r: 2.2 + (i % 3) * 1.1,
    }));

    function resize() {
      const rect = canvas.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.max(1, Math.floor(rect.width * dpr));
      canvas.height = Math.max(1, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();
    resizeHandler = resize;
    window.addEventListener("resize", resizeHandler, { passive: true });

    observer = new IntersectionObserver((entries) => {
      visible = entries.some((e) => e.isIntersecting);
    });
    observer.observe(canvas);

    function draw(now) {
      if (prefersReducedMotion()) {
        stopTopologyCanvas();
        return;
      }
      if (visible) {
        const w = canvas.clientWidth;
        const h = canvas.clientHeight;
        ctx.clearRect(0, 0, w, h);
        const t = now * 0.00055;
        const pts = nodes.map((n) => ({
          x: n.bx * w + Math.sin(t + n.phase) * 14,
          y: n.by * h + Math.cos(t * 0.8 + n.phase) * 10,
          r: n.r,
        }));

        for (let i = 0; i < pts.length; i++) {
          for (let j = i + 1; j < pts.length; j++) {
            const dx = pts[i].x - pts[j].x;
            const dy = pts[i].y - pts[j].y;
            const dist = Math.hypot(dx, dy);
            if (dist < 170) {
              const alpha = (1 - dist / 170) * 0.24;
              ctx.strokeStyle = `rgba(212, 244, 122, ${alpha.toFixed(3)})`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(pts[i].x, pts[i].y);
              ctx.quadraticCurveTo(
                (pts[i].x + pts[j].x) * 0.5,
                (pts[i].y + pts[j].y) * 0.5 - 12,
                pts[j].x,
                pts[j].y
              );
              ctx.stroke();
            }
          }
        }
        for (const p of pts) {
          ctx.fillStyle = "rgba(212, 244, 122, 0.45)";
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      rafId = requestAnimationFrame(draw);
    }
    rafId = requestAnimationFrame(draw);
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

  /* ---------- GSAP ScrollTrigger + Accessible SplitText ---------- */
  function initShowcaseMotion() {
    if (mm) mm.revert();

    if (prefersReducedMotion()) {
      stopSmoothScroll();
      stopTopologyCanvas();
      return;
    }

    startSmoothScroll();
    startTopologyCanvas();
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
            yPercent: 18,
            opacity: 0.75,
            duration: isDesktop ? 0.72 : 0.55,
            ease: "power3.out",
            stagger: 0.035,
            clearProps: "transform",
          });
        }

        // Staggered pillar cards on scroll
        const pillars = document.querySelectorAll(".pillar-card");
        if (pillars.length) {
          gsap.from(pillars, {
            y: 18,
            opacity: 0,
            duration: 0.55,
            stagger: 0.08,
            ease: "power2.out",
            clearProps: "transform",
            scrollTrigger: {
              trigger: ".pillar-grid",
              start: "top 85%",
              once: true,
            },
          });
        }

        // 7-Chapter Storytelling Scroll Choreography
        const chapters = document.querySelectorAll("[data-storyline-steps] .oi-chapter-item");
        if (chapters.length) {
          gsap.from(chapters, {
            y: 16,
            opacity: 0,
            duration: 0.48,
            stagger: 0.07,
            ease: "power2.out",
            clearProps: "transform",
            scrollTrigger: {
              trigger: "[data-storyline-steps]",
              start: "top 84%",
              once: true,
            },
          });
        }

        const flowPaths = document.querySelectorAll(".oi-flow-path");
        flowPaths.forEach((path) => {
          if (typeof path.getTotalLength !== "function") return;
          const len = path.getTotalLength();
          gsap.set(path, { strokeDasharray: len, strokeDashoffset: len });
          gsap.to(path, {
            strokeDashoffset: 0,
            duration: 1.05,
            ease: "power2.out",
            scrollTrigger: {
              trigger: "#alur-cerita",
              start: "top 80%",
              once: true,
            },
          });
        });

        return () => {
          split?.revert();
        };
      }
    );
  }

  initShowcaseMotion();

  window.addEventListener("regujaga:motionchange", () => {
    initShowcaseMotion();
  });
})();
