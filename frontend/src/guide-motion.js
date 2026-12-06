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
            yPercent: 18,
            opacity: 0.75,
            duration: isDesktop ? 0.72 : 0.55,
            ease: "power3.out",
            stagger: 0.035,
            clearProps: "transform",
          });
        }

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
