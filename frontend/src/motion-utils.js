/**
 * ReguJaga Motion Design System — Tokens & Accessibility Utilities
 * Single source of truth for durations, springs, easings, and reduced-motion state.
 */

export const MOTION_DURATION = {
  instant: 0.1,      // 100ms
  micro: 0.16,       // 160ms
  standard: 0.24,    // 240ms
  complex: 0.38,     // 380ms
  expressive: 0.64,  // 640ms
  stagger: 0.045,    // 45ms
};

export const MOTION_EASE = {
  out: [0.16, 1, 0.3, 1],
  in: [0.7, 0, 0.84, 0],
  inOut: [0.45, 0, 0.55, 1],
};

export const MOTION_SPRING = {
  snappy: { type: "spring", stiffness: 460, damping: 32, mass: 0.8 },
  smooth: { type: "spring", stiffness: 320, damping: 28, mass: 0.9 },
  gentle: { type: "spring", stiffness: 210, damping: 24, mass: 1.0 },
};

const STORAGE_KEY = "regujaga.motionPreference";
const mediaQuery =
  typeof window !== "undefined" && window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)")
    : null;

export function getMotionPreference() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === "reduced" || mediaQuery?.matches) return "reduced";
    if (saved === "full") return "full";
  } catch {
    // Ignore storage restriction
  }
  return mediaQuery?.matches ? "reduced" : "full";
}

export function prefersReducedMotion() {
  if (typeof document !== "undefined" && document.documentElement.dataset.motion === "reduced") {
    return true;
  }
  if (typeof document !== "undefined" && document.documentElement.dataset.motion === "full") {
    return false;
  }
  return getMotionPreference() === "reduced";
}

export function applyMotionPreference(mode, persist = true) {
  const resolved = mediaQuery?.matches || mode === "reduced" ? "reduced" : "full";
  document.documentElement.dataset.motion = resolved;
  try {
    if (persist) localStorage.setItem(STORAGE_KEY, mode);
  } catch {
    // Ignore storage restriction
  }
  const toggle = document.querySelector("[data-motion-toggle]");
  if (toggle) {
    const isReduced = resolved === "reduced";
    toggle.setAttribute("aria-pressed", String(isReduced));
    toggle.disabled = Boolean(mediaQuery?.matches);
    toggle.title = toggle.disabled ? "Gerak minimal mengikuti pengaturan sistem" : "Ubah preferensi gerak";
    const label = toggle.querySelector("[data-motion-label]");
    if (label) label.textContent = isReduced ? "Gerak: Minimal" : "Gerak: Penuh";
  }
  window.dispatchEvent(new CustomEvent("regujaga:motionchange", { detail: { mode: resolved } }));
  return resolved;
}

export function initMotionPreference() {
  const initial = getMotionPreference();
  applyMotionPreference(initial, false);
  mediaQuery?.addEventListener?.("change", () => applyMotionPreference(getMotionPreference(), false));
}

/**
 * Animates a numeric display element cleanly without corrupting server-critical data.
 * Only runs when motion is enabled and element is visible.
 */
export function animateNumber(el, { duration = 560, suffix = "", prefix = "", decimals = 0 } = {}) {
  if (!el) return;
  const raw = el.dataset.target ?? el.textContent.trim();
  const target = Number.parseFloat(raw.replace(",", "."));
  if (!Number.isFinite(target) || prefersReducedMotion()) return;

  const startVal = target > 20 ? Math.max(0, Math.floor(target * 0.35)) : 0;
  const startTime = performance.now();

  const tick = (now) => {
    if (prefersReducedMotion()) {
      el.textContent = prefix + formatNum(target, decimals) + suffix;
      return;
    }
    const progress = Math.min(1, (now - startTime) / duration);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = startVal + (target - startVal) * eased;
    el.textContent = prefix + formatNum(current, decimals) + suffix;
    if (progress < 1) {
      requestAnimationFrame(tick);
    } else {
      el.textContent = prefix + formatNum(target, decimals) + suffix;
    }
  };
  requestAnimationFrame(tick);
}

function formatNum(value, decimals) {
  if (decimals <= 0) return String(Math.round(value));
  const fixed = value.toFixed(decimals);
  return fixed.replace(/\.0+$/, "");
}
