import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";

gsap.registerPlugin(ScrollTrigger);
const media = gsap.matchMedia();
media.add("(prefers-reduced-motion: no-preference)", () => {
  const lenis = new Lenis({ smoothWheel: true, syncTouch: false, anchors: false });
  const tick = seconds => lenis.raf(seconds * 1000);
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add(tick);
  const restore = [];
  for (const title of document.querySelectorAll("[data-reveal]")) {
    const original = title.textContent;
    const words = original.trim().split(/\s+/).map(word => {
      const span = document.createElement("span");
      span.className = "reveal-word";
      span.textContent = word;
      span.setAttribute("aria-hidden", "true");
      return span;
    });
    title.setAttribute("aria-label", original);
    title.replaceChildren(...words.flatMap((word, i) => i ? [" ", word] : [word]));
    gsap.from(words, { yPercent: 20, opacity: 0.25, stagger: 0.055, duration: 0.42,
      ease: "power2.out", scrollTrigger: { trigger: title, start: "top 92%", once: true } });
    restore.push(() => { title.textContent = original; title.removeAttribute("aria-label"); });
  }
  gsap.to(".reading-progress", { scaleX: 1, ease: "none",
    scrollTrigger: { start: 0, end: "max", scrub: true } });
  return () => {
    gsap.ticker.remove(tick);
    lenis.destroy();
    restore.forEach(reset => reset());
  };
});
