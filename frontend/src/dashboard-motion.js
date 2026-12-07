/**
 * ReguJaga Command Center Motion (dashboard.html)
 * Bento Grid entrance, animated SVG radial coverage gauge, Number Tickers,
 * interactive zone mode switcher, network node inspection, pointer spotlight,
 * and Rough Notation emphasis.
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

  /* ---------- SVG Radial Coverage Ring ---------- */
  function initCoverageRing() {
    const ring = document.querySelector("[data-coverage-ring]");
    if (!ring || prefersReducedMotion()) return;
    const pct = Math.max(0, Math.min(100, Number.parseFloat(ring.dataset.coverage || "0") || 0));
    const circumference = 2 * Math.PI * 26;
    const targetOffset = circumference * (1 - pct / 100);
    animate(
      ring,
      { strokeDashoffset: [circumference, targetOffset] },
      { duration: 0.85, ease: MOTION_EASE.out }
    );
  }

  /* ---------- Bento Grid Staggered Entrance & Pointer Spotlight ---------- */
  function initBentoEntrance() {
    const cards = $$(".bento-card");
    cards.forEach((card) => {
      card.addEventListener(
        "pointermove",
        (e) => {
          const rect = card.getBoundingClientRect();
          card.style.setProperty("--mx", `${e.clientX - rect.left}px`);
          card.style.setProperty("--my", `${e.clientY - rect.top}px`);
        },
        { passive: true }
      );
    });

    if (prefersReducedMotion()) return;
    if (cards.length) {
      animate(
        cards,
        { opacity: [0, 1], y: [12, 0] },
        {
          duration: MOTION_DURATION.standard,
          delay: stagger(0.04, { startDelay: 0.04 }),
          ease: MOTION_EASE.out,
        }
      );
    }

    const bars = $$(".cc-seg-reg, .cc-seg-res, .chart-list:not([hidden]) .bar-fill");
    if (bars.length) {
      animate(
        bars,
        { scaleX: [0, 1] },
        {
          duration: MOTION_DURATION.complex,
          delay: stagger(0.03, { startDelay: 0.12 }),
          ease: MOTION_EASE.out,
        }
      );
    }
  }

  /* ---------- Zone Mode Switcher, SVG Halos & Dynamic Map Marker Editor ---------- */
  function initZoneInteractions() {
    const mapRoot = document.querySelector("[data-event-map-root]");
    const stage = document.querySelector("[data-zone-stage]");
    const modeButtons = $$("[data-zone-mode]");
    const markers = $$("[data-zone-marker]");
    const rows = $$("[data-zone-row]");
    const halos = $$("[data-zone-halo]");
    const modeNote = document.querySelector("[data-zone-mode-note]");
    const legendTitle = document.querySelector("[data-zone-legend-title]");
    const totalBox = document.querySelector(".cc-zone-total");
    const totalLabel = document.querySelector("[data-zone-total-label]");
    const totalValue = document.querySelector("[data-zone-total-value]");

    if (modeButtons.length) {
      modeButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
          const mode = btn.dataset.zoneMode;
          modeButtons.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
          const attr =
            mode === "density"
              ? "densityText"
              : mode === "need"
                ? "needText"
                : "coverageText";

          markers.forEach((m) => {
            const metricEl = m.querySelector("[data-zone-metric]");
            if (metricEl && m.dataset[attr]) {
              metricEl.textContent = m.dataset[attr];
            }
          });
          rows.forEach((r) => {
            const pill = r.querySelector("[data-zone-pill]");
            if (pill && pill.dataset[attr]) {
              pill.textContent = pill.dataset[attr];
            }
          });
          halos.forEach((h) => {
            const pulse = h.querySelector(".cc-zone-halo-pulse");
            if (!pulse) return;
            const rKey = mode === "density" ? "rDensity" : mode === "need" ? "rNeed" : "rCoverage";
            if (pulse.dataset[rKey]) {
              pulse.setAttribute("r", pulse.dataset[rKey]);
            }
          });
          if (modeNote) {
            const noteKey = mode === "density" ? "densityNote" : mode === "need" ? "needNote" : "coverageNote";
            if (modeNote.dataset[noteKey]) modeNote.textContent = modeNote.dataset[noteKey];
          }
          if (legendTitle) {
            const tKey = mode === "density" ? "densityTitle" : mode === "need" ? "needTitle" : "coverageTitle";
            if (legendTitle.dataset[tKey]) legendTitle.textContent = legendTitle.dataset[tKey];
          }
          if (totalBox && totalLabel && totalValue) {
            const lKey = mode === "density" ? "densityLabel" : mode === "need" ? "needLabel" : "coverageLabel";
            const vKey = mode === "density" ? "densityValue" : mode === "need" ? "needValue" : "coverageValue";
            if (totalBox.dataset[lKey]) totalLabel.textContent = totalBox.dataset[lKey];
            if (totalBox.dataset[vKey]) totalValue.textContent = totalBox.dataset[vKey];
          }

          if (!prefersReducedMotion() && markers.length) {
            animate(markers, { scale: [0.95, 1] }, MOTION_SPRING.snappy);
          }
        });
      });
    }

    const setActiveZone = (code, active) => {
      markers.forEach((m) => {
        if (m.dataset.zoneMarker === code) m.classList.toggle("is-active", active);
      });
      rows.forEach((r) => {
        if (r.dataset.zoneRow === code) r.classList.toggle("is-active", active);
      });
      halos.forEach((h) => {
        if (h.dataset.zoneHalo === code) h.classList.toggle("is-active", active);
      });
    };

    markers.forEach((m) => {
      const code = m.dataset.zoneMarker;
      m.addEventListener("pointerenter", () => setActiveZone(code, true));
      m.addEventListener("pointerleave", () => setActiveZone(code, false));
      m.addEventListener("focus", () => setActiveZone(code, true));
      m.addEventListener("blur", () => setActiveZone(code, false));
    });
    rows.forEach((r) => {
      const code = r.dataset.zoneRow;
      r.addEventListener("pointerenter", () => setActiveZone(code, true));
      r.addEventListener("pointerleave", () => setActiveZone(code, false));
      r.addEventListener("focus", () => setActiveZone(code, true));
      r.addEventListener("blur", () => setActiveZone(code, false));
    });

    /* ---------- Dynamic Event Map & Marker Editor (Drag + Keyboard) ---------- */
    const editor = document.querySelector("[data-map-editor]");
    const toggleBtn = document.querySelector("[data-map-editor-toggle]");
    const cancelBtn = document.querySelector("[data-map-editor-cancel]");
    if (!mapRoot || !stage || !editor || !toggleBtn) return;

    const previewImg = stage.querySelector("[data-map-preview-img]");
    const captionTag = stage.querySelector("[data-map-caption-tag]");
    const modeInput = editor.querySelector("[data-map-mode-input]");
    const markersJsonInput = editor.querySelector("[data-markers-json]");
    const mapFileInput = editor.querySelector("[data-map-file-input]");
    const mapFileStatus = editor.querySelector("[data-map-file-status]");
    const markerSelect = editor.querySelector("[data-marker-select]");
    const markerXInput = editor.querySelector("[data-marker-x]");
    const markerYInput = editor.querySelector("[data-marker-y]");
    const presetRadios = $$("[data-preset-src]", editor);

    const coords = {};
    markers.forEach((m) => {
      const name = m.dataset.zoneName;
      if (name) {
        coords[name] = {
          x: Number.parseFloat(m.dataset.x || "50"),
          y: Number.parseFloat(m.dataset.y || "50"),
        };
      }
    });

    const clamp = (val) => Math.round(Math.min(96, Math.max(4, val)) * 100) / 100;

    const syncMarkersHidden = () => {
      if (markersJsonInput) {
        markersJsonInput.value = JSON.stringify(coords);
      }
    };

    const syncInputsForZone = (zoneName) => {
      if (!zoneName || !coords[zoneName]) return;
      if (markerSelect && markerSelect.value !== zoneName) markerSelect.value = zoneName;
      if (markerXInput) markerXInput.value = String(coords[zoneName].x);
      if (markerYInput) markerYInput.value = String(coords[zoneName].y);
    };

    const applyMarkerCoord = (zoneName, x, y) => {
      if (!zoneName || !coords[zoneName]) return;
      const nx = clamp(x);
      const ny = clamp(y);
      coords[zoneName] = { x: nx, y: ny };
      const marker = markers.find((m) => m.dataset.zoneName === zoneName);
      if (marker) {
        marker.style.left = `${nx}%`;
        marker.style.top = `${ny}%`;
        marker.dataset.x = String(nx);
        marker.dataset.y = String(ny);
        const halo = halos.find((h) => h.dataset.zoneHalo === marker.dataset.zoneMarker);
        halo?.querySelectorAll("circle").forEach((c) => {
          c.setAttribute("cx", String(nx));
          c.setAttribute("cy", String(ny));
        });
      }
      syncInputsForZone(zoneName);
      syncMarkersHidden();
    };

    let editing = false;
    const setEditorOpen = (open) => {
      editing = Boolean(open);
      editor.hidden = !editing;
      stage.classList.toggle("is-editing", editing);
      toggleBtn.setAttribute("aria-expanded", String(editing));
      markers.forEach((m) => {
        if (editing) {
          m.setAttribute("aria-roledescription", "penanda zona yang dapat digeser dengan tombol panah");
        } else {
          m.removeAttribute("aria-roledescription");
        }
      });
      if (editing && markerSelect?.value) syncInputsForZone(markerSelect.value);
      syncMarkersHidden();
      if (editing && !prefersReducedMotion()) {
        animate(editor, { opacity: [0, 1], y: [-6, 0] }, { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out });
      }
    };

    const initialAspect = stage.style.aspectRatio;
    const initialCaption = captionTag ? captionTag.textContent : "";

    toggleBtn.addEventListener("click", () => setEditorOpen(editor.hidden));
    cancelBtn?.addEventListener("click", () => {
      if (previewImg && previewImg.dataset.originalSrc) {
        previewImg.src = previewImg.dataset.originalSrc;
      }
      if (initialAspect) stage.style.aspectRatio = initialAspect;
      if (captionTag) captionTag.textContent = initialCaption;
      if (mapFileInput) mapFileInput.value = "";
      if (mapFileStatus) mapFileStatus.hidden = true;
      setEditorOpen(false);
    });

    presetRadios.forEach((radio) => {
      radio.addEventListener("change", () => {
        if (!radio.checked) return;
        presetRadios.forEach((r) => r.closest(".cc-preset-card")?.classList.toggle("is-selected", r === radio));
        if (previewImg && radio.dataset.presetSrc) {
          previewImg.src = radio.dataset.presetSrc;
          stage.style.aspectRatio = "16 / 9";
        }
        if (captionTag && radio.dataset.presetLabel) {
          captionTag.textContent = `Peta skematis · ${radio.dataset.presetLabel} (pratinjau)`;
        }
        if (modeInput) modeInput.value = "preset";
        if (mapFileInput) mapFileInput.value = "";
        if (mapFileStatus) mapFileStatus.hidden = true;
      });
    });

    const MAX_MAP_BYTES = 3 * 1024 * 1024;
    mapFileInput?.addEventListener("change", () => {
      const file = mapFileInput.files?.[0];
      if (!file) return;
      if (!["image/png", "image/jpeg", "image/webp"].includes(file.type) || file.size > MAX_MAP_BYTES) {
        mapFileInput.value = "";
        if (mapFileStatus) {
          mapFileStatus.textContent = "Gunakan berkas PNG, JPEG, atau WebP maksimal 3 MB.";
          mapFileStatus.hidden = false;
        }
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const dataUrl = String(reader.result);
        const probe = new Image();
        probe.onload = () => {
          if (probe.naturalWidth && probe.naturalHeight) {
            stage.style.aspectRatio = `${probe.naturalWidth} / ${probe.naturalHeight}`;
          }
          if (previewImg) previewImg.src = dataUrl;
          if (captionTag) captionTag.textContent = `Peta skematis · ${file.name} (pratinjau)`;
          if (modeInput) modeInput.value = "custom";
          if (mapFileStatus) {
            mapFileStatus.textContent = `Pratinjau siap: ${file.name} (${probe.naturalWidth}×${probe.naturalHeight})`;
            mapFileStatus.hidden = false;
          }
        };
        probe.onerror = () => {
          mapFileInput.value = "";
          if (mapFileStatus) {
            mapFileStatus.textContent = "Berkas denah rusak atau tidak dapat didekode oleh browser.";
            mapFileStatus.hidden = false;
          }
        };
        probe.src = dataUrl;
      };
      reader.readAsDataURL(file);
    });

    markerSelect?.addEventListener("change", () => syncInputsForZone(markerSelect.value));
    markerXInput?.addEventListener("input", () => {
      const val = Number.parseFloat(markerXInput.value);
      if (Number.isFinite(val) && markerSelect?.value) {
        applyMarkerCoord(markerSelect.value, val, coords[markerSelect.value].y);
      }
    });
    markerYInput?.addEventListener("input", () => {
      const val = Number.parseFloat(markerYInput.value);
      if (Number.isFinite(val) && markerSelect?.value) {
        applyMarkerCoord(markerSelect.value, coords[markerSelect.value].x, val);
      }
    });
    $$("[data-nudge]", editor).forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!markerSelect?.value) return;
        const [dx, dy] = btn.dataset.nudge.split(",").map(Number);
        const cur = coords[markerSelect.value];
        if (cur) applyMarkerCoord(markerSelect.value, cur.x + dx, cur.y + dy);
      });
    });

    // Drag-and-drop & accessible keyboard Arrow-key nudge directly on zone markers when editor is active
    markers.forEach((m) => {
      let dragging = false;
      let moved = false;

      m.addEventListener("click", (e) => {
        if (editing || moved) {
          e.preventDefault();
          moved = false;
          if (editing && m.dataset.zoneName) syncInputsForZone(m.dataset.zoneName);
        }
      });

      m.addEventListener("pointerdown", (e) => {
        if (!editing || e.button !== 0) return;
        dragging = true;
        moved = false;
        m.setPointerCapture(e.pointerId);
        m.classList.add("is-dragging");
        if (m.dataset.zoneName) syncInputsForZone(m.dataset.zoneName);
        e.preventDefault();
      });

      m.addEventListener("pointermove", (e) => {
        if (!dragging || !editing) return;
        const rect = (previewImg || stage).getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const px = ((e.clientX - rect.left) / rect.width) * 100;
        const py = ((e.clientY - rect.top) / rect.height) * 100;
        moved = true;
        applyMarkerCoord(m.dataset.zoneName, px, py);
      });

      const endDrag = () => {
        if (!dragging) return;
        dragging = false;
        m.classList.remove("is-dragging");
      };
      m.addEventListener("pointerup", endDrag);
      m.addEventListener("pointercancel", endDrag);

      m.addEventListener("keydown", (e) => {
        if (!editing || !m.dataset.zoneName) return;
        const step = e.shiftKey ? 5 : 1;
        const cur = coords[m.dataset.zoneName];
        if (!cur) return;
        if (e.key === "ArrowLeft") {
          e.preventDefault();
          applyMarkerCoord(m.dataset.zoneName, cur.x - step, cur.y);
        } else if (e.key === "ArrowRight") {
          e.preventDefault();
          applyMarkerCoord(m.dataset.zoneName, cur.x + step, cur.y);
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          applyMarkerCoord(m.dataset.zoneName, cur.x, cur.y - step);
        } else if (e.key === "ArrowDown") {
          e.preventDefault();
          applyMarkerCoord(m.dataset.zoneName, cur.x, cur.y + step);
        }
      });
    });

    editor.querySelector("[data-map-form]")?.addEventListener("submit", () => {
      syncMarkersHidden();
    });
    syncMarkersHidden();
  }

  /* ---------- Network Hub-Spoke Inspection ---------- */
  function initNetworkGraph() {
    const nodes = $$("[data-net-node]");
    const edges = $$("[data-net-edge]");
    const readout = document.querySelector("[data-net-readout]");
    if (!nodes.length) return;

    const highlight = (idx) => {
      nodes.forEach((n) => {
        n.style.opacity = n.dataset.netNode === idx ? "1" : "0.55";
      });
      edges.forEach((e) => {
        const hit = e.dataset.netEdge === idx;
        e.style.stroke = hit ? "#173d28" : "#c7d3c3";
        e.style.strokeWidth = hit ? "2.6" : "1.2";
      });
      const hitNode = nodes.find((n) => n.dataset.netNode === idx);
      if (readout && hitNode?.dataset.netInfo) {
        readout.textContent = hitNode.dataset.netInfo;
      }
    };

    const reset = () => {
      nodes.forEach((n) => {
        n.style.opacity = "1";
      });
      edges.forEach((e) => {
        e.style.stroke = "#9ab398";
        e.style.strokeWidth = "1.6";
      });
      if (readout) {
        readout.textContent = "Pilih atau arahkan simpul divisi untuk memeriksa sebaran kapasitas.";
      }
    };

    nodes.forEach((n) => {
      const idx = n.dataset.netNode;
      n.addEventListener("pointerenter", () => highlight(idx));
      n.addEventListener("focus", () => highlight(idx));
      n.addEventListener("pointerleave", reset);
      n.addEventListener("blur", reset);
    });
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
      color: "#557a39",
      strokeWidth: 2,
      padding: 2,
      iterations: 1,
      animationDuration: 500,
    });
    setTimeout(() => {
      if (!prefersReducedMotion()) decisionAnnotation?.show();
    }, 260);
  }

  /* ---------- Interactive Segmented Switch Pill ---------- */
  $$(".segment").forEach((segment) => {
    const buttons = $$("button", segment);
    buttons.forEach((btn) =>
      btn.addEventListener("click", () => {
        if (!prefersReducedMotion()) {
          animate(btn, { scale: [0.96, 1] }, MOTION_SPRING.snappy);
        }
      })
    );
  });

  initTickers();
  initCoverageRing();
  initBentoEntrance();
  initZoneInteractions();
  initNetworkGraph();
  initDecisionAnnotation();

  window.addEventListener("regujaga:motionchange", (e) => {
    if (e.detail?.mode === "reduced") {
      decisionAnnotation?.remove();
    } else {
      initDecisionAnnotation();
    }
  });
})();
