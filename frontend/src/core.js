/**
 * ReguJaga Core Motion & Interaction Shell
 * Handles navigation rail collapse, mobile drawer, upgraded Ctrl+K Command Palette,
 * tactile button/card interactions, toast notifications, form validation & skeleton feedback,
 * and preserved ReguJaga interactive behaviors.
 */
import { animate, hover, press } from "motion";
import {
  MOTION_DURATION,
  MOTION_EASE,
  MOTION_SPRING,
  applyMotionPreference,
  initMotionPreference,
  prefersReducedMotion,
} from "./motion-utils.js";

(() => {
  initMotionPreference();

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const rail = $("#sidebar");
  const shade = $("#rail-shade");
  const toggle = $("#toggle-nav");
  const workspace = $(".workspace");
  const skip = $(".skip");
  const shell = $(".shell");
  const mobile = matchMedia("(max-width:940px)");

  /* ---------- Desktop Collapsible Sidebar ---------- */
  const RAIL_KEY = "regujaga.railCollapsed";
  const railCollapseBtn = $("[data-collapse-rail]");
  function setRailCollapsed(collapsed, save = true) {
    if (!shell || !railCollapseBtn) return;
    const active = Boolean(collapsed) && !mobile.matches;
    shell.classList.toggle("rail-collapsed", active);
    railCollapseBtn.setAttribute("aria-expanded", String(!active));
    railCollapseBtn.setAttribute("aria-label", active ? "Perluas bilah samping" : "Ciutkan bilah samping");
    if (save) {
      try {
        localStorage.setItem(RAIL_KEY, active ? "1" : "0");
      } catch {
        // Ignore storage error
      }
    }
  }
  if (railCollapseBtn) {
    try {
      if (localStorage.getItem(RAIL_KEY) === "1" && !mobile.matches) {
        setRailCollapsed(true, false);
      }
    } catch {
      // Ignore storage error
    }
    railCollapseBtn.addEventListener("click", () => {
      setRailCollapsed(!shell.classList.contains("rail-collapsed"));
    });
  }

  /* ---------- Mobile Drawer with Spring Feel & Inert Focus Trap ---------- */
  function showRail(open, restore = true) {
    if (!rail || !toggle || !workspace || !skip || !shade) return;
    rail.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", String(open));
    workspace.inert = open;
    skip.inert = open;
    shade.hidden = !open;

    if (open) {
      rail.setAttribute("role", "dialog");
      rail.setAttribute("aria-modal", "true");
      if (!prefersReducedMotion()) {
        animate(rail, { x: [-24, 0], opacity: [0.6, 1] }, { duration: MOTION_DURATION.standard, ease: MOTION_EASE.out });
        animate(shade, { opacity: [0, 1] }, { duration: MOTION_DURATION.micro });
      }
      (rail.querySelector("[aria-current=page]") || $("#close-nav"))?.focus();
    } else {
      rail.removeAttribute("role");
      rail.removeAttribute("aria-modal");
      if (restore) toggle.focus();
    }
  }

  toggle?.addEventListener("click", () => showRail(true));
  $("#close-nav")?.addEventListener("click", () => showRail(false));
  shade?.addEventListener("click", () => showRail(false));
  mobile.addEventListener("change", (event) => {
    if (!event.matches) {
      if (rail?.classList.contains("open")) showRail(false, false);
      try {
        setRailCollapsed(localStorage.getItem(RAIL_KEY) === "1", false);
      } catch {
        // ignore
      }
    } else {
      shell?.classList.remove("rail-collapsed");
    }
  });

  rail?.addEventListener("keydown", (event) => {
    if (!rail.classList.contains("open") || event.key !== "Tab") return;
    const items = [...rail.querySelectorAll("a[href], button")].filter(el => !el.disabled && el.getClientRects().length);
    const first = items[0];
    const last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });

  /* ---------- Motion Preference Toggle ---------- */
  const motionToggleBtn = $("[data-motion-toggle]");
  motionToggleBtn?.addEventListener("click", () => {
    const next = prefersReducedMotion() ? "full" : "reduced";
    applyMotionPreference(next);
    showToast(
      next === "reduced"
        ? "Mode gerak minimal diaktifkan untuk kenyamanan fokus."
        : "Animasi penuh diaktifkan."
    );
  });

  /* ---------- Upgraded Command Palette (Ctrl + K) ---------- */
  const dialog = $("#menu-dialog");
  const query = $("#menu-query");
  let activeIndex = -1;

  function visibleCommandItems() {
    if (!dialog) return [];
    return $$(".menu-list a:not([hidden]), .menu-list button:not([hidden])", dialog);
  }

  function highlightCommandItem(idx) {
    const items = visibleCommandItems();
    items.forEach((el) => el.classList.remove("is-highlighted"));
    if (!items.length) {
      activeIndex = -1;
      return;
    }
    activeIndex = ((idx % items.length) + items.length) % items.length;
    const current = items[activeIndex];
    current.classList.add("is-highlighted");
    current.scrollIntoView({ block: "nearest" });
  }

  function filterCommands() {
    if (!dialog || !query) return;
    const terms = query.value.toLocaleLowerCase("id").trim();
    const links = $$(".menu-list a, .menu-list button", dialog);
    links.forEach((link) => {
      const hay = (link.dataset.keywords || "") + " " + link.textContent;
      link.hidden = !hay.toLocaleLowerCase("id").includes(terms);
    });
    const emptyEl = $("#menu-empty");
    if (emptyEl) emptyEl.hidden = links.some((link) => !link.hidden);
    highlightCommandItem(0);
  }

  function openCommandPalette() {
    if (!dialog || !query) return;
    query.value = "";
    filterCommands();
    dialog.showModal();
    if (!prefersReducedMotion()) {
      animate(
        dialog,
        { opacity: [0, 1], scale: [0.96, 1], y: [-10, 0] },
        { duration: MOTION_DURATION.standard, ease: MOTION_EASE.out }
      );
    }
    query.focus();
  }

  $("#find-menu")?.addEventListener("click", openCommandPalette);
  dialog?.querySelector("[data-close]")?.addEventListener("click", () => dialog.close());
  dialog?.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
  query?.addEventListener("input", filterCommands);
  query?.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      highlightCommandItem(activeIndex + 1);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      highlightCommandItem(activeIndex - 1);
    } else if (event.key === "Enter") {
      event.preventDefault();
      const items = visibleCommandItems();
      const target = items[activeIndex >= 0 ? activeIndex : 0];
      if (target) {
        if (target.dataset.cmdMotionToggle !== undefined) {
          motionToggleBtn?.click();
          dialog.close();
        } else {
          target.click();
        }
      }
    }
  });
  dialog?.querySelector("[data-cmd-motion-toggle]")?.addEventListener("click", () => {
    motionToggleBtn?.click();
    dialog.close();
  });

  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (rail?.classList.contains("open")) showRail(false);
      if (dialog && !dialog.open) openCommandPalette();
      else if (dialog?.open) dialog.close();
    }
    if (event.key === "Escape" && rail?.classList.contains("open")) showRail(false);
  });

  /* ---------- Tactile Spring Microinteractions (Buttons & Cards) ---------- */
  if (!prefersReducedMotion()) {
    press(".btn, button:not(:disabled), .shift-block, .decision-link", (el) => {
      if (prefersReducedMotion() || el.disabled) return;
      animate(el, { scale: 0.975 }, MOTION_SPRING.snappy);
      return () => animate(el, { scale: 1 }, MOTION_SPRING.snappy);
    });

    hover(".nav-item:not(.selected)", (el) => {
      if (prefersReducedMotion()) return;
      const icon = el.querySelector(".icon");
      if (icon) animate(icon, { x: 2 }, { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out });
      return () => {
        if (icon) animate(icon, { x: 0 }, { duration: MOTION_DURATION.micro });
      };
    });
  }

  /* ---------- Toast Notification Engine ---------- */
  let toastContainer = $("#rj-toast-stack");
  function ensureToastStack() {
    if (!toastContainer) {
      toastContainer = document.createElement("div");
      toastContainer.id = "rj-toast-stack";
      toastContainer.className = "toast-stack";
      toastContainer.setAttribute("aria-live", "polite");
      document.body.appendChild(toastContainer);
    }
    return toastContainer;
  }

  function showToast(message, variant = "info", duration = 3800) {
    const stack = ensureToastStack();
    const toast = document.createElement("div");
    toast.className = `rj-toast ${variant}`;
    toast.setAttribute("role", "status");
    const text = document.createElement("span");
    text.textContent = message;
    const close = document.createElement("button");
    close.type = "button";
    close.className = "rj-toast-close";
    close.setAttribute("aria-label", "Tutup notifikasi");
    close.textContent = "×";
    close.addEventListener("click", () => dismissToast(toast));
    toast.append(text, close);
    stack.appendChild(toast);

    if (!prefersReducedMotion()) {
      animate(
        toast,
        { opacity: [0, 1], y: [14, 0], scale: [0.96, 1] },
        MOTION_SPRING.smooth
      );
    }
    if (duration > 0) {
      setTimeout(() => dismissToast(toast), duration);
    }
  }

  function dismissToast(toast) {
    if (!toast || !toast.isConnected) return;
    if (prefersReducedMotion()) {
      toast.remove();
      return;
    }
    animate(toast, { opacity: 0, y: 8, scale: 0.97 }, { duration: MOTION_DURATION.micro }).finished.then(() =>
      toast.remove()
    );
  }
  window.ReguJagaToast = { show: showToast };

  // Animate server-rendered notices smoothly on entry
  $$("main .notice").forEach((notice, i) => {
    if (!prefersReducedMotion()) {
      animate(
        notice,
        { opacity: [0, 1], y: [-8, 0] },
        { duration: MOTION_DURATION.standard, delay: i * 0.05, ease: MOTION_EASE.out }
      );
    }
  });

  /* ---------- Dropdown & Chart Segment Switcher ---------- */
  $$("[data-chart]").forEach((button) =>
    button.addEventListener("click", () => {
      $$("[data-chart]").forEach((item) => {
        const active = item === button;
        item.setAttribute("aria-pressed", String(active));
        const chartEl = $("#chart-" + item.dataset.chart);
        if (chartEl) {
          chartEl.hidden = !active;
          if (active && !prefersReducedMotion()) {
            const bars = $$(".cc-seg-reg, .cc-seg-res, .bar-fill", chartEl);
            if (bars.length) {
              animate(
                bars,
                { scaleX: [0, 1] },
                { duration: MOTION_DURATION.complex, ease: MOTION_EASE.out }
              );
            }
          }
        }
      });
    })
  );

  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-print]")) window.print();
    const dismissBtn = event.target.closest("[data-dismiss]");
    if (dismissBtn) {
      const notice = dismissBtn.closest(".notice");
      if (notice) {
        if (prefersReducedMotion()) {
          notice.remove();
        } else {
          animate(notice, { opacity: 0, height: 0, marginBottom: 0, paddingTop: 0, paddingBottom: 0 }, { duration: MOTION_DURATION.micro }).finished.then(
            () => notice.remove()
          );
        }
      }
    }
    $$(".dropdown[open]").forEach((menu) => {
      if (!menu.contains(event.target)) menu.open = false;
    });
  });

  // Animate dropdown list when opened
  $$(".dropdown").forEach((details) => {
    details.addEventListener("toggle", () => {
      if (details.open && !prefersReducedMotion()) {
        const list = details.querySelector(".drop-list");
        if (list) {
          animate(list, { opacity: [0, 1], y: [-6, 0], scale: [0.97, 1] }, MOTION_SPRING.snappy);
        }
      }
    });
  });

  document.documentElement.classList.add("nav-ready");

  /* ---------- Form Submit Confirmation & Real Loading Skeleton ---------- */
  document.addEventListener("submit", (event) => {
    if (event.defaultPrevented) return;
    if (event.target.dataset.submitting === "true") {
      event.preventDefault();
      return;
    }
    const prompt = event.submitter?.dataset.confirm || event.target.dataset.confirm;
    if (prompt && !window.confirm(prompt)) {
      event.preventDefault();
      return;
    }
    const form = event.target;
    if (form.hasAttribute("data-async-feedback") || form.hasAttribute("data-planning-form")) {
      let progress = form.querySelector("[role=status]");
      if (!progress) {
        progress = document.createElement("span");
        progress.setAttribute("role", "status");
        form.append(progress);
        progress.textContent = "Memproses permintaan…";
      }
      progress.hidden = false;
      const btn = event.submitter || form.querySelector("button[type=submit], button.primary, button:not([type=button])");
      if (btn) btn.classList.add("is-loading");
      form.dataset.submitting = "true";
      form.setAttribute("aria-busy", "true");
      const skeletonTarget = form.dataset.skeletonTarget ? $(form.dataset.skeletonTarget) : null;
      if (skeletonTarget) skeletonTarget.hidden = false;
    }
  });

  window.addEventListener("pageshow", () => {
    for (const form of $$("form[data-submitting]")) {
      delete form.dataset.submitting;
      form.removeAttribute("aria-busy");
      form.querySelector(".is-loading")?.classList.remove("is-loading");
      if (form.dataset.skeletonTarget) $(form.dataset.skeletonTarget).hidden = true;
      const status = form.querySelector("[role=status]");
      if (status) status.hidden = true;
    }
  });

  /* ---------- Outcome Filter & Absence Scenario Transfer (planning.html) ---------- */
  const outcomeFilter = $("[data-outcome-filter]");
  if (outcomeFilter) {
    const rows = $$("[data-outcome]");
    function showOutcomes() {
      const selected = outcomeFilter.value;
      const visible = [];
      rows.forEach((row) => {
        const hide = Boolean(selected && row.dataset.outcome !== selected);
        row.hidden = hide;
        if (!hide) visible.push(row);
      });
      const countEl = $("[data-outcome-count]");
      if (countEl) countEl.textContent = visible.length + " skenario ditampilkan";
      if (!prefersReducedMotion() && visible.length && visible.length <= 25) {
        animate(
          visible,
          { opacity: [0.4, 1], y: [4, 0] },
          { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out }
        );
      }
    }
    const controls = $("[data-filter-controls]");
    if (controls) controls.hidden = false;
    outcomeFilter.addEventListener("change", showOutcomes);
    showOutcomes();

    $$("[data-try-absence]").forEach((link) =>
      link.addEventListener("click", (event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        const field = $("#profil-cadangan [name=vid]");
        if (!field) return;
        event.preventDefault();
        field.value = link.dataset.tryAbsence;
        field.scrollIntoView({ block: "center", behavior: prefersReducedMotion() ? "auto" : "smooth" });
        field.focus({ preventScroll: true });
        if (!prefersReducedMotion()) {
          animate(field, { scale: [1, 1.02, 1] }, MOTION_SPRING.snappy);
        }
      })
    );
  }

  /* ---------- Attendance Live Filter ---------- */
  const attendance = $("[data-attendance-filter]");
  if (attendance) {
    const rows = $$("[data-attendance-row]");
    const tools = $("[data-attendance-tools]");
    if (tools) tools.hidden = false;
    attendance.addEventListener("input", () => {
      const term = attendance.value.trim().toLocaleLowerCase("id");
      rows.forEach((row) => {
        const identity = [row.cells[0]?.textContent || "", row.cells[2]?.textContent || ""].join(" ");
        row.hidden = !identity.toLocaleLowerCase("id").includes(term);
      });
      const out = tools?.querySelector("output");
      if (out) out.textContent = rows.filter((row) => !row.hidden).length + " penempatan ditampilkan";
    });
  }

  /* ---------- Import Format Switcher (XLSX / CSV) ---------- */
  const formatChoice = $("[data-format-choice]");
  if (formatChoice) {
    const select = formatChoice.querySelector("select");
    function showFormat() {
      $$("[data-format]").forEach((group) => {
        group.hidden = group.dataset.format !== select.value;
        group.disabled = group.hidden;
        group.querySelectorAll("input[type=file]").forEach((input) => {
          input.required = !group.hidden;
        });
        if (!group.hidden && !prefersReducedMotion()) {
          animate(group, { opacity: [0, 1], y: [6, 0] }, { duration: MOTION_DURATION.micro, ease: MOTION_EASE.out });
        }
      });
    }
    formatChoice.hidden = false;
    select?.addEventListener("change", showFormat);
    showFormat();
  }

  /* ---------- Volunteer Bulk Selection with Contextual Bar ---------- */
  const selectedCount = $("[data-selected-count]");
  if (selectedCount) {
    const form = selectedCount.closest("form");
    const bulkBar = form?.querySelector("[data-bulk-bar]");
    const update = () => {
      const boxes = $$("[name=selected]", form);
      const count = boxes.filter((b) => b.checked).length;
      selectedCount.textContent = count + " relawan dipilih";
      const submitBtn = form.querySelector("button");
      if (submitBtn) submitBtn.disabled = count === 0;
      boxes.forEach((b) => b.closest("tr")?.classList.toggle("is-selected-row", b.checked));
      if (bulkBar) {
        const wasFloating = bulkBar.classList.contains("is-active");
        bulkBar.classList.toggle("is-active", count > 0);
        if (count > 0 && !wasFloating && !prefersReducedMotion()) {
          animate(bulkBar, { y: [10, 0], opacity: [0.7, 1] }, MOTION_SPRING.snappy);
        }
      }
    };
    form?.addEventListener("change", update);
    update();
  }

  /* ---------- Inline Form Validation ---------- */
  let nextError = 0;
  document.addEventListener(
    "invalid",
    (event) => {
      const input = event.target;
      if (!input.matches("input,select,textarea")) return;
      let note = document.getElementById(input.dataset.errorId || "");
      if (!note) {
        note = document.createElement("span");
        note.id = "field-error-" + ++nextError;
        note.className = "field-error";
        input.dataset.errorId = note.id;
        input.insertAdjacentElement("afterend", note);
        input.setAttribute(
          "aria-describedby",
          [input.getAttribute("aria-describedby"), note.id].filter(Boolean).join(" ")
        );
      }
      note.textContent = input.validity.valueMissing
        ? "Isi kolom ini sebelum melanjutkan."
        : input.validationMessage;
      input.setAttribute("aria-invalid", "true");
      if (!prefersReducedMotion()) {
        animate(input, { x: [-4, 4, -3, 3, 0] }, { duration: 0.28 });
      }
    },
    true
  );

  function clearError(event) {
    const input = event.target;
    if (!input.dataset.errorId || !input.validity.valid) return;
    document.getElementById(input.dataset.errorId)?.remove();
    const rest = (input.getAttribute("aria-describedby") || "")
      .split(" ")
      .filter((id) => id && id !== input.dataset.errorId);
    if (rest.length) input.setAttribute("aria-describedby", rest.join(" "));
    else input.removeAttribute("aria-describedby");
    input.removeAttribute("aria-invalid");
    delete input.dataset.errorId;
  }
  document.addEventListener("input", clearError);
  document.addEventListener("change", clearError);

  /* ---------- Back Link & Overflowing Table Focusability ---------- */
  const backForm = $("[data-back-form]");
  if (backForm && document.referrer && new URL(document.referrer).origin === location.origin) {
    backForm.hidden = false;
    backForm.addEventListener("click", () => history.back());
  }

  const tableObserver = new ResizeObserver((entries) => {
    entries.forEach(({ target }) => {
      if (target.clientWidth && target.scrollWidth > target.clientWidth + 1) {
        target.tabIndex = 0;
        target.setAttribute("role", "region");
        if (!target.hasAttribute("aria-label")) {
          const title = target.closest("section, details")?.querySelector("h2, h3, summary");
          target.setAttribute("aria-label", "Tabel " + (title?.textContent.trim() || "data acara"));
        }
      } else if (!target.hasAttribute("data-fixed-tabstop")) {
        target.removeAttribute("tabindex");
      }
    });
  });
  $$(".table-wrap").forEach((table) => {
    if (table.hasAttribute("tabindex")) table.dataset.fixedTabstop = "";
    tableObserver.observe(table);
  });

  /* ---------- Contextual Tooltip for Avatars & Zone Markers ---------- */
  let contextTip = null;
  function showContextTip(target) {
    const text = target?.dataset?.tip;
    if (!text) return;
    if (!contextTip) {
      contextTip = document.createElement("div");
      contextTip.className = "rj-floating-tip";
      contextTip.setAttribute("role", "tooltip");
      document.body.appendChild(contextTip);
    }
    contextTip.textContent = text;
    contextTip.hidden = false;
    const rect = target.getBoundingClientRect();
    const tipRect = contextTip.getBoundingClientRect();
    const top = Math.max(8, rect.top - tipRect.height - 8);
    const left = Math.min(
      window.innerWidth - tipRect.width - 12,
      Math.max(12, rect.left + rect.width / 2 - tipRect.width / 2)
    );
    contextTip.style.top = `${top}px`;
    contextTip.style.left = `${left}px`;
  }
  function hideContextTip() {
    if (contextTip) contextTip.hidden = true;
  }
  document.addEventListener("pointerover", (e) => {
    const el = e.target.closest?.(".rj-avatar[data-tip], .cc-zone-marker[data-tip]");
    if (el) showContextTip(el);
  });
  document.addEventListener("pointerout", (e) => {
    const el = e.target.closest?.(".rj-avatar[data-tip], .cc-zone-marker[data-tip]");
    if (el && !el.contains(e.relatedTarget)) hideContextTip();
  });
  document.addEventListener("focusin", (e) => {
    const el = e.target.closest?.(".rj-avatar[data-tip], .cc-zone-marker[data-tip]");
    if (el) showContextTip(el);
  });
  document.addEventListener("focusout", (e) => {
    const el = e.target.closest?.(".rj-avatar[data-tip], .cc-zone-marker[data-tip]");
    if (el) hideContextTip();
  });

  /* ---------- Inline Photo Upload Preview (Volunteers Form & Profile) ---------- */
  const MAX_AVATAR_BYTES = 512 * 1024;
  const ALLOWED_IMAGE_TYPES = new Set(["image/png", "image/jpeg", "image/webp"]);
  $$("[data-photo-field]").forEach((field) => {
    const input = field.querySelector("[data-photo-input]");
    if (!input) return;
    const note = field.querySelector("[data-photo-preview-note]");
    const avatarEl = field.closest(".rj-form-photo-row, .oi-profile-card")?.querySelector(".rj-avatar");
    input.addEventListener("change", () => {
      const file = input.files?.[0];
      if (!file) return;
      if (!ALLOWED_IMAGE_TYPES.has(file.type) || file.size > MAX_AVATAR_BYTES) {
        input.value = "";
        if (note) {
          note.textContent = "Gunakan gambar PNG, JPEG, atau WebP maksimal 512 KB.";
          note.hidden = false;
        }
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const dataUrl = String(reader.result);
        const probe = new Image();
        probe.onload = () => {
          if (avatarEl) {
            let img = avatarEl.querySelector("img");
            const init = avatarEl.querySelector(".rj-avatar-initials");
            if (!img) {
              img = document.createElement("img");
              img.alt = "Pratinjau foto profil";
              avatarEl.prepend(img);
            }
            img.src = dataUrl;
            img.hidden = false;
            if (init) init.hidden = true;
          }
          if (note) {
            note.textContent = `Pratinjau: ${file.name} (${probe.naturalWidth}×${probe.naturalHeight}, ${Math.max(1, Math.round(file.size / 1024))} KB)`;
            note.hidden = false;
          }
        };
        probe.onerror = () => {
          input.value = "";
          if (note) {
            note.textContent = "Berkas gambar rusak atau tidak dapat didekode oleh browser.";
            note.hidden = false;
          }
        };
        probe.src = dataUrl;
      };
      reader.readAsDataURL(file);
    });
  });

  /* ---------- Global Volunteer Profile Drawer ---------- */
  const drawer = $("#volunteer-drawer");
  if (drawer) {
    const dName = $("[data-drawer-name]", drawer);
    const dKicker = $("[data-drawer-kicker]", drawer);
    const dPills = $("[data-drawer-pills]", drawer);
    const dAvatarBox = $("[data-drawer-avatar]", drawer);
    const dImg = $("[data-drawer-img]", drawer);
    const dInit = $("[data-drawer-initials]", drawer);
    const dPrevBox = $("[data-drawer-preview-box]", drawer);
    const dPrevImg = $("[data-drawer-preview-img]", drawer);
    const dPrevInit = $("[data-drawer-preview-initials]", drawer);
    const dPrevStatus = $("[data-drawer-preview-status]", drawer);
    const dUploadForm = $("[data-drawer-upload-form]", drawer);
    const dRemoveForm = $("[data-drawer-remove-form]", drawer);
    const dFile = $("[data-drawer-file]", drawer);
    const dSaveBtn = $("[data-drawer-save-photo]", drawer);
    const dUploadLabel = $("[data-drawer-upload-label]", drawer);
    const dErr = $("[data-drawer-photo-error]", drawer);
    const dStats = $("[data-drawer-stats]", drawer);
    const dDetail = $("[data-drawer-detail]", drawer);
    const dFull = $("[data-drawer-full-link]", drawer);
    const dEdit = $("[data-drawer-edit-link]", drawer);

    const setAvatarBox = (box, img, init, av) => {
      box.className = box.className.replace(/\btone-\d\b/, `tone-${av.tone || 0}`);
      init.textContent = av.initials || "?";
      if (av.has_photo && av.src) {
        img.src = av.src;
        img.alt = av.name;
        img.hidden = false;
        init.hidden = true;
      } else {
        img.hidden = true;
        img.removeAttribute("src");
        init.hidden = false;
      }
    };

    const escapeHtml = (val) =>
      String(val ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));

    const openDrawerFor = async (eid, vid) => {
      hideContextTip();
      dErr.hidden = true;
      dPrevStatus.hidden = true;
      dFile.value = "";
      dSaveBtn.disabled = true;
      dName.textContent = "Memuat profil…";
      dPills.innerHTML = "";
      dStats.innerHTML = "";
      dDetail.innerHTML = "";
      if (!drawer.open) {
        drawer.showModal();
        if (!prefersReducedMotion()) {
          animate(drawer, { x: [28, 0], opacity: [0, 1] }, { duration: MOTION_DURATION.standard, ease: MOTION_EASE.out });
        }
      }
      try {
        const res = await fetch(`/e/${eid}/volunteers/${encodeURIComponent(vid)}/card`, {
          headers: { Accept: "application/json" },
        });
        if (!res.ok) throw new Error("Gagal memuat profil relawan.");
        const data = await res.json();
        dKicker.textContent = `Profil Relawan · ${data.id}`;
        dName.textContent = data.name;
        const statusCls = data.status === "active" || data.status === "present" ? "success" : "warning";
        dPills.innerHTML =
          `<span class="badge">${escapeHtml(data.division)}</span>` +
          `<span class="badge ${statusCls}">${escapeHtml(data.status_label)}</span>` +
          (data.reserve ? `<span class="badge info">Cadangan</span>` : "");
        setAvatarBox(dAvatarBox, dImg, dInit, data.avatar);
        setAvatarBox(dPrevBox, dPrevImg, dPrevInit, data.avatar);
        dUploadForm.action = data.photo_url;
        dRemoveForm.action = data.photo_url;
        $("[data-drawer-rev]", drawer).value = String(data.rev);
        $("[data-drawer-rev-remove]", drawer).value = String(data.rev);
        const currentUrl = location.pathname + location.search;
        $("[data-drawer-next]", drawer).value = currentUrl;
        $("[data-drawer-next-remove]", drawer).value = currentUrl;
        dUploadLabel.textContent = data.avatar.has_photo ? "Ganti foto" : "Unggah foto";
        dRemoveForm.hidden = !data.avatar.has_photo;
        dFull.href = data.profile_url;
        dEdit.href = data.edit_url;

        dStats.innerHTML =
          `<div><dt>Tugas terjadwal</dt><dd>${data.used_tasks} / ${data.max_tasks}</dd></div>` +
          `<div><dt>Durasi bertugas</dt><dd>${data.used_minutes} / ${data.max_minutes} mnt</dd></div>`;

        const skillsText = Object.entries(data.skills || {})
          .map(([k, v]) => `${escapeHtml(k)} (Lv.${v})`)
          .join(" · ") || "Belum tercatat";
        const shiftsHtml = (data.shifts || []).length
          ? `<div class="oi-shift-chips">${data.shifts
              .map(
                (s) =>
                  `<a class="oi-shift-chip" href="${escapeHtml(s.url)}"><strong>${escapeHtml(s.name)}</strong><span>${escapeHtml(s.start)}–${escapeHtml(s.end)} · ${escapeHtml(s.location)}</span></a>`
              )
              .join("")}</div>`
          : `<p class="muted" style="margin:6px 0 0">Belum ada shift aktif untuk relawan ini.</p>`;
        dDetail.innerHTML =
          `<p><strong>Keterampilan:</strong> ${skillsText}</p>` +
          `<p><strong>Ketersediaan:</strong> ${escapeHtml(data.availability || "—")} · <strong>Jeda min:</strong> ${data.rest} mnt</p>` +
          (data.notes ? `<p class="muted">${escapeHtml(data.notes)}</p>` : "") +
          `<div style="margin-top:10px"><strong>Penugasan Aktif (${data.shifts.length})</strong>${shiftsHtml}</div>`;
      } catch (err) {
        dName.textContent = "Profil tidak tersedia";
        dErr.textContent = err?.message || "Terjadi kesalahan saat memuat profil.";
        dErr.hidden = false;
      }
    };

    dFile?.addEventListener("change", () => {
      dErr.hidden = true;
      const file = dFile.files?.[0];
      if (!file) {
        dSaveBtn.disabled = true;
        dPrevStatus.hidden = true;
        return;
      }
      if (!ALLOWED_IMAGE_TYPES.has(file.type)) {
        dErr.textContent = "Format berkas harus PNG, JPEG, atau WebP.";
        dErr.hidden = false;
        dFile.value = "";
        dSaveBtn.disabled = true;
        return;
      }
      if (file.size > MAX_AVATAR_BYTES) {
        dErr.textContent = "Ukuran foto melebihi batas maksimum 512 KB.";
        dErr.hidden = false;
        dFile.value = "";
        dSaveBtn.disabled = true;
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const dataUrl = String(reader.result);
        const probe = new Image();
        probe.onload = () => {
          dPrevImg.src = dataUrl;
          dPrevImg.hidden = false;
          dPrevInit.hidden = true;
          dPrevStatus.textContent = `Pratinjau: ${file.name} (${probe.naturalWidth}×${probe.naturalHeight}, ${Math.max(1, Math.round(file.size / 1024))} KB)`;
          dPrevStatus.hidden = false;
          dSaveBtn.disabled = false;
        };
        probe.onerror = () => {
          dErr.textContent = "Berkas gambar rusak atau tidak dapat didekode oleh browser.";
          dErr.hidden = false;
          dFile.value = "";
          dPrevStatus.hidden = true;
          dSaveBtn.disabled = true;
        };
        probe.src = dataUrl;
      };
      reader.readAsDataURL(file);
    });

    $("[data-drawer-close]", drawer)?.addEventListener("click", () => drawer.close());
    drawer.addEventListener("click", (e) => {
      if (e.target === drawer) drawer.close();
    });
    document.addEventListener("click", (e) => {
      const trigger = e.target.closest?.("[data-volunteer-drawer]");
      if (!trigger || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const eid = trigger.dataset.eid;
      const vid = trigger.dataset.volunteerDrawer;
      if (eid && vid) {
        e.preventDefault();
        openDrawerFor(eid, vid);
      }
    });
  }
})();
