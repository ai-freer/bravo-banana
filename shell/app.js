/**
 * Bravo Banana — Cartridge Gallery & Adaptive Cinema Theater Controller
 */
(function () {
  const i18n = window.BBI18n;
  const t = (key, ...args) => i18n.t(key, ...args);

  const state = {
    demos: [],
    activeFamily: "all",
    currentDemo: null,
    peelOpen: false,
    backdropOverride: "auto"
  };

  const els = {
    shell: document.getElementById("app"),
    tagline: document.getElementById("bb-tagline"),
    grid: document.getElementById("cartridge-grid"),
    filterbar: document.getElementById("filterbar"),
    tabs: document.getElementById("family-tabs"),
    countAll: document.getElementById("count-all"),
    specStamp: document.getElementById("spec-stamp"),
    galleryPeelToggle: document.getElementById("gallery-peel-toggle"),
    labChip: document.getElementById("lab-chip"),
    labNoteText: document.getElementById("lab-note-text"),
    langToggle: document.getElementById("lang-toggle"),
    roadmapSection: document.getElementById("roadmap-section"),
    roadmapKicker: document.getElementById("roadmap-kicker"),
    roadmapTitle: document.getElementById("roadmap-title"),
    roadmapGrid: document.getElementById("roadmap-grid"),
    roadmapToggle: document.getElementById("roadmap-toggle"),
    footerShortcuts: document.getElementById("footer-shortcuts"),
    theater: document.getElementById("theater"),
    theaterFrame: document.getElementById("theater-frame"),
    theaterNum: document.getElementById("theater-num"),
    theaterTitle: document.getElementById("theater-title"),
    theaterSub: document.getElementById("theater-sub"),
    theaterClose: document.getElementById("theater-close"),
    theaterPeelBtn: document.getElementById("theater-peel-btn"),
    theaterStandalone: document.getElementById("theater-standalone"),
    theaterLangToggle: document.getElementById("theater-lang-toggle"),
    theaterPrev: document.getElementById("theater-prev"),
    theaterNext: document.getElementById("theater-next"),
    theaterStrip: document.getElementById("theater-strip"),
    ambienceLabel: document.getElementById("ambience-label"),
    ambienceSwitcher: document.getElementById("ambience-switcher"),
    peelDrawer: document.getElementById("peel-drawer"),
    peelKicker: document.getElementById("peel-kicker"),
    peelClose: document.getElementById("peel-close")
  };

  function pad2(n) {
    return String(n).padStart(2, "0");
  }

  function renderRoadmap() {
    const liveOrders = new Set((state.demos || []).map((d) => Number(d.order)));
    const slots = i18n.getRoadmapSlots();
    const remaining = slots.filter((slot) => {
      const num = parseInt(String(slot.num || "").replace(/^#/, ""), 10);
      return !liveOrders.has(num);
    });
    if (els.roadmapSection) {
      els.roadmapSection.hidden = remaining.length === 0;
    }
    if (remaining.length === 0) {
      els.roadmapGrid.innerHTML = "";
      return;
    }
    els.roadmapGrid.innerHTML = remaining.map(
      (slot) => `
      <div class="bb-slot">
        <div class="bb-slot-top">
          <span>${slot.num} · ${slot.family}</span>
          <span>${t("roadmapBadge")}</span>
        </div>
        <div class="bb-slot-title">${slot.title}</div>
        <div class="bb-slot-desc">${slot.desc}</div>
      </div>
    `
    ).join("");
  }

  function updateFamilyCounts() {
    const counts = { all: state.demos.length };
    state.demos.forEach((d) => {
      counts[d.family] = (counts[d.family] || 0) + 1;
    });
    els.tabs.querySelectorAll(".bb-tab[data-family]").forEach((btn) => {
      const fam = btn.dataset.family;
      const badge = btn.querySelector(".bb-tab-count");
      if (badge) {
        badge.textContent = pad2(counts[fam] || 0);
      }
    });
  }

  function renderGallery() {
    const filtered =
      state.activeFamily === "all"
        ? state.demos
        : state.demos.filter((d) => d.family === state.activeFamily);

    els.grid.innerHTML = "";
    filtered.forEach((rawDemo) => {
      const demo = i18n.localizeDemo(rawDemo);
      const card = document.createElement("article");
      card.className = "bb-card";
      const numLabel = `#${pad2(demo.order)}`;
      const isLightStage = demo.stage?.chrome === "light";
      const ambienceShort = isLightStage ? `🌕 ${demo.stage.ambienceLabel.split("·")[0].trim()}` : `🌑 ${demo.stage.ambienceLabel.split("·")[0].trim()}`;

      const peelThumbs = (demo.peel?.items || [])
        .slice(0, 4)
        .map(
          (it) => `
          <div class="bb-peel-mini-thumb">
            <img src="${demo.basePath}/${it.src}" alt="${it.label}" loading="lazy" />
            <span>${it.tag || it.label}</span>
          </div>
        `
        )
        .join("");

      card.innerHTML = `
        <div class="bb-card-head">
          <span class="bb-card-num">${numLabel}</span>
          <span class="bb-card-family">${demo.familyLabel}</span>
        </div>
        <div class="bb-card-stage" role="button" tabindex="0" aria-label="${t("cardOpenAria", demo.title)}">
          <img class="bb-card-cover" src="${demo.basePath}/${demo.cover}" alt="${demo.title}" />
          ${demo.coverFg ? `<img class="bb-card-fg" src="${demo.basePath}/${demo.coverFg}" alt="" />` : ""}
          <div class="bb-card-stage-badges">
            <span class="bb-card-ambience-badge ${isLightStage ? "is-light" : "is-dark"}">${ambienceShort}</span>
            <span class="bb-card-gesture-badge">${demo.gesture}</span>
          </div>
          <div class="bb-card-peel-overlay">
            <div class="bb-peel-mini-head">
              <span>🍌 ${demo.peel?.mode === "layers" ? "LAYER STACK" : "CHANNEL ASSETS"}</span>
              <span>${t("cardAssetsCount", (demo.peel?.items || []).length)}</span>
            </div>
            <div class="bb-peel-mini-strip">${peelThumbs}</div>
            <div class="bb-stats-txt">${demo.peel?.headline || ""}</div>
          </div>
        </div>
        <div class="bb-card-body">
          <div class="bb-card-title-row">
            <div>
              <h2 class="bb-card-title">${demo.title}</h2>
              <p class="bb-card-subtitle">${demo.subtitle}</p>
            </div>
          </div>
          <p class="bb-card-summary">${demo.summary}</p>
          <div class="bb-card-caps">
            ${(demo.capabilities || []).map((c) => `<span class="bb-cap-pill">${c}</span>`).join("")}
          </div>
          <div class="bb-card-actions">
            <span class="bb-stats-txt">${demo.stats}</span>
            <div class="bb-btn-group">
              <button type="button" class="bb-peel-btn-sm">${t("peelSmBtn")}</button>
              <button type="button" class="bb-play-btn">${t("playBtn")}</button>
            </div>
          </div>
        </div>
      `;

      const stage = card.querySelector(".bb-card-stage");
      const fg = card.querySelector(".bb-card-fg");
      const bg = card.querySelector(".bb-card-cover");
      stage.addEventListener("pointermove", (e) => {
        const rect = stage.getBoundingClientRect();
        const nx = (e.clientX - rect.left) / rect.width - 0.5;
        const ny = (e.clientY - rect.top) / rect.height - 0.5;
        bg.style.transform = `scale(1.04) translate(${(-nx * 8).toFixed(1)}px, ${(-ny * 8).toFixed(1)}px)`;
        if (fg) {
          fg.style.transform = `translate(${(nx * 18).toFixed(1)}px, ${(ny * 14).toFixed(1)}px) scale(1.05)`;
        }
      });
      stage.addEventListener("pointerleave", () => {
        bg.style.transform = "";
        if (fg) fg.style.transform = "";
      });

      const launch = (openPeel) => openTheater(rawDemo, openPeel);
      stage.addEventListener("click", () => launch(false));
      stage.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          launch(false);
        }
      });
      card.querySelector(".bb-play-btn").addEventListener("click", () => launch(false));
      card.querySelector(".bb-peel-btn-sm").addEventListener("click", () => launch(true));

      els.grid.appendChild(card);
    });
  }

  function applyTheaterStageStyle(demo) {
    let backdrop = demo.stage?.backdrop || "#07080C";
    let chrome = demo.stage?.chrome || "dark";
    const accent = demo.stage?.accent || "#FFE135";

    if (state.backdropOverride === "dark") {
      backdrop = "#07080C";
      chrome = "dark";
    } else if (state.backdropOverride === "light") {
      backdrop = "#F3EFE4";
      chrome = "light";
    }

    els.theater.style.setProperty("--stage-backdrop", backdrop);
    els.theater.style.setProperty("--stage-accent", accent);
    els.theater.setAttribute("data-chrome", chrome);

    document.querySelectorAll(".bb-amp-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.backdropMode === state.backdropOverride);
    });
  }

  function renderTheaterDock() {
    els.theaterStrip.innerHTML = "";
    state.demos.forEach((raw) => {
      const d = i18n.localizeDemo(raw);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `bb-dock-item ${state.currentDemo?.id === d.id ? "is-active" : ""}`;
      btn.innerHTML = `<img src="${d.basePath}/${d.cover}" alt="" /><span>#${pad2(d.order)} ${d.title}</span>`;
      btn.addEventListener("click", () => openTheater(raw, state.peelOpen));
      els.theaterStrip.appendChild(btn);
    });
  }

  function updateTheaterHeader(rawDemo) {
    if (!rawDemo) return;
    const demo = i18n.localizeDemo(rawDemo);
    els.theaterNum.textContent = `#${pad2(demo.order)}`;
    els.theaterTitle.textContent = demo.title;
    els.theaterSub.textContent = demo.subtitle;
    els.ambienceLabel.textContent = demo.stage?.ambienceLabel || t("defaultAmbience");
    els.theaterStandalone.href = `${demo.basePath}/${demo.entry}?lang=${i18n.getLang()}`;
    applyTheaterStageStyle(demo);
  }

  async function refreshDemoManifest(demo) {
    if (!demo || !demo.basePath) return demo;
    try {
      const res = await fetch(`${demo.basePath}/manifest.json?_t=${Date.now()}`, { cache: "no-store" });
      if (!res.ok) return demo;
      const fresh = await res.json();
      Object.assign(demo, fresh, { basePath: demo.basePath });
      if (state.currentDemo && state.currentDemo.id === demo.id) {
        updateTheaterHeader(demo);
        renderTheaterDock();
        if (state.peelOpen) {
          window.PeelInspector.render(demo, window.PeelInspector._activeViewMode);
        }
      }
    } catch (_) {}
    return demo;
  }

  function setPeelOpen(open) {
    state.peelOpen = Boolean(open);
    els.peelDrawer.hidden = !state.peelOpen;
    els.theaterPeelBtn.setAttribute("aria-pressed", String(state.peelOpen));
    els.theaterPeelBtn.innerHTML = state.peelOpen
      ? t("peelBtnOpenHtml")
      : t("peelBtnClosedHtml");
    if (state.peelOpen && state.currentDemo) {
      window.PeelInspector.render(state.currentDemo, window.PeelInspector._activeViewMode);
      refreshDemoManifest(state.currentDemo);
    }
  }

  function openTheater(demo, openPeel = false) {
    if (!demo) return;
    state.currentDemo = demo;
    state.backdropOverride = "auto";
    els.theater.hidden = false;
    document.body.classList.add("is-theater-open");

    updateTheaterHeader(demo);
    els.theaterFrame.src = `${demo.basePath}/${demo.entry}?lang=${i18n.getLang()}`;
    renderTheaterDock();
    setPeelOpen(openPeel);
    refreshDemoManifest(demo);

    const targetHash = `#/play/${demo.id}`;
    if (window.location.hash !== targetHash) {
      history.replaceState(null, "", targetHash);
    }
  }

  function closeTheater() {
    els.theater.hidden = true;
    els.theaterFrame.src = "about:blank";
    state.currentDemo = null;
    document.body.classList.remove("is-theater-open");
    if (window.location.hash.startsWith("#/play/")) {
      history.replaceState(null, "", "#/");
    }
  }

  function stepDemo(delta) {
    if (!state.currentDemo || !state.demos.length) return;
    const idx = state.demos.findIndex((d) => d.id === state.currentDemo.id);
    const nextIdx = (idx + delta + state.demos.length) % state.demos.length;
    openTheater(state.demos[nextIdx], state.peelOpen);
  }

  function syncLangSwitchPills(lang) {
    [els.langToggle, els.theaterLangToggle].forEach((btn) => {
      if (!btn) return;
      btn.setAttribute("aria-label", t("langSwitchAria"));
      btn.querySelectorAll("[data-lang-opt]").forEach((opt) => {
        opt.classList.toggle("is-active", opt.dataset.langOpt === lang);
      });
    });
  }

  function applyShellLanguage() {
    const lang = i18n.getLang();
    syncLangSwitchPills(lang);

    if (els.tagline) els.tagline.textContent = t("tagline");
    if (els.specStamp) {
      els.specStamp.querySelector("span:last-child").textContent = t("specStamp", pad2(state.demos.length));
    }
    if (els.galleryPeelToggle) {
      const pressed = els.galleryPeelToggle.getAttribute("aria-pressed") === "true";
      els.galleryPeelToggle.title = t("peelPreviewTitle");
      els.galleryPeelToggle.querySelector(".bb-switch-label").textContent = pressed
        ? t("peelPreviewOn")
        : t("peelPreviewOff");
    }
    if (els.filterbar) els.filterbar.setAttribute("aria-label", t("filterAria"));

    const families = t("families");
    els.tabs.querySelectorAll(".bb-tab[data-family]").forEach((btn) => {
      const fam = btn.dataset.family;
      const labelEl = btn.querySelector(".bb-tab-label");
      if (labelEl && families[fam]) {
        labelEl.textContent = families[fam];
      }
    });

    if (els.labChip) els.labChip.textContent = t("labChip");
    if (els.labNoteText) els.labNoteText.textContent = t("labNote");
    if (els.grid) els.grid.setAttribute("aria-label", t("gridAria"));
    if (els.roadmapSection) els.roadmapSection.setAttribute("aria-label", t("roadmapAria"));
    if (els.roadmapKicker) els.roadmapKicker.textContent = t("roadmapKicker");
    if (els.roadmapTitle) els.roadmapTitle.textContent = t("roadmapTitle");
    if (els.roadmapToggle) {
      const expanded = els.roadmapToggle.getAttribute("aria-expanded") !== "false";
      els.roadmapToggle.textContent = expanded ? t("roadmapCollapse") : t("roadmapExpand");
    }
    if (els.footerShortcuts) els.footerShortcuts.innerHTML = t("footerShortcutsHtml");

    if (els.theaterClose) {
      els.theaterClose.innerHTML = t("backBtnHtml");
      els.theaterClose.title = t("backBtnTitle");
    }
    if (els.ambienceSwitcher) {
      els.ambienceSwitcher.setAttribute("aria-label", t("ambienceGroupAria"));
      const map = {
        auto: [t("ampAuto"), t("ampAutoTitle")],
        dark: [t("ampDark"), t("ampDarkTitle")],
        light: [t("ampLight"), t("ampLightTitle")]
      };
      els.ambienceSwitcher.querySelectorAll(".bb-amp-btn").forEach((btn) => {
        const entry = map[btn.dataset.backdropMode];
        if (entry) {
          btn.textContent = entry[0];
          btn.title = entry[1];
        }
      });
    }
    if (els.theaterPeelBtn) {
      els.theaterPeelBtn.title = t("peelBtnTitle");
      els.theaterPeelBtn.innerHTML = state.peelOpen ? t("peelBtnOpenHtml") : t("peelBtnClosedHtml");
    }
    if (els.theaterStandalone) {
      els.theaterStandalone.textContent = t("standaloneBtn");
      els.theaterStandalone.title = t("standaloneBtnTitle");
    }
    if (els.theaterFrame) els.theaterFrame.title = t("stageFrameTitle");
    if (els.peelDrawer) els.peelDrawer.setAttribute("aria-label", t("peelDrawerAria"));
    if (els.peelKicker) els.peelKicker.textContent = t("peelKicker");
    if (els.peelClose) els.peelClose.setAttribute("aria-label", t("peelCloseAria"));
    if (els.theaterPrev) els.theaterPrev.textContent = t("dockPrev");
    if (els.theaterNext) els.theaterNext.textContent = t("dockNext");
    if (els.theaterStrip) els.theaterStrip.setAttribute("aria-label", t("dockStripAria"));

    if (state.demos.length) {
      renderRoadmap();
      renderGallery();
    }
    if (state.currentDemo) {
      updateTheaterHeader(state.currentDemo);
      renderTheaterDock();
      if (state.peelOpen) {
        window.PeelInspector.render(state.currentDemo, window.PeelInspector._activeViewMode);
      }
    }
  }

  function bindEvents() {
    els.tabs.addEventListener("click", (e) => {
      const btn = e.target.closest(".bb-tab");
      if (!btn) return;
      state.activeFamily = btn.dataset.family;
      els.tabs.querySelectorAll(".bb-tab").forEach((tEl) => {
        const active = tEl === btn;
        tEl.classList.toggle("is-active", active);
        tEl.setAttribute("aria-selected", String(active));
      });
      renderGallery();
    });

    els.galleryPeelToggle.addEventListener("click", () => {
      const next = els.galleryPeelToggle.getAttribute("aria-pressed") !== "true";
      els.galleryPeelToggle.setAttribute("aria-pressed", String(next));
      els.galleryPeelToggle.querySelector(".bb-switch-label").textContent =
        next ? t("peelPreviewOn") : t("peelPreviewOff");
      els.shell.classList.toggle("is-peel-preview", next);
    });

    els.roadmapToggle.addEventListener("click", () => {
      const hidden = !els.roadmapGrid.hidden;
      els.roadmapGrid.hidden = hidden;
      els.roadmapToggle.setAttribute("aria-expanded", String(!hidden));
      els.roadmapToggle.textContent = hidden ? t("roadmapExpand") : t("roadmapCollapse");
    });

    [els.langToggle, els.theaterLangToggle].forEach((btn) => {
      if (!btn) return;
      btn.addEventListener("click", (e) => {
        const opt = e.target.closest("[data-lang-opt]");
        if (opt && opt.dataset.langOpt) {
          i18n.setLang(opt.dataset.langOpt);
        } else {
          i18n.toggleLang();
        }
      });
    });

    i18n.onChange(() => applyShellLanguage());

    els.theaterFrame.addEventListener("load", () => {
      i18n.broadcastToStage(i18n.getLang());
    });

    els.theaterClose.addEventListener("click", closeTheater);
    els.theaterPeelBtn.addEventListener("click", () => setPeelOpen(!state.peelOpen));
    els.peelClose.addEventListener("click", () => setPeelOpen(false));
    els.theaterPrev.addEventListener("click", () => stepDemo(-1));
    els.theaterNext.addEventListener("click", () => stepDemo(1));

    document.querySelectorAll(".bb-amp-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.backdropOverride = btn.dataset.backdropMode;
        if (state.currentDemo) applyTheaterStageStyle(i18n.localizeDemo(state.currentDemo));
      });
    });

    const handleShortcut = (code) => {
      if (code === "Escape") {
        if (state.currentDemo) closeTheater();
      } else if (code === "KeyP" && state.currentDemo) {
        setPeelOpen(!state.peelOpen);
      }
    };

    window.addEventListener("keydown", (e) => handleShortcut(e.code));
    window.addEventListener("message", (e) => {
      if (e.data && e.data.type === "bb:key") handleShortcut(e.data.code);
      if (e.data && e.data.type === "bb:lang" && e.data.lang) {
        i18n.setLang(e.data.lang);
      }
    });

    window.addEventListener("hashchange", () => {
      const m = window.location.hash.match(/^#\/play\/(.+)$/);
      if (m) {
        const target = state.demos.find((d) => d.id === m[1]);
        if (target && (!state.currentDemo || state.currentDemo.id !== target.id)) {
          openTheater(target, state.peelOpen);
        }
      } else if (state.currentDemo) {
        closeTheater();
      }
    });
  }

  async function init() {
    bindEvents();
    applyShellLanguage();

    const res = await fetch("demos/registry.json", { cache: "no-store" });
    if (!res.ok) throw new Error(`Failed to load demos/registry.json: ${res.status}`);
    const data = await res.json();
    state.demos = data.demos || [];
    updateFamilyCounts();
    els.specStamp.querySelector("span:last-child").textContent = t("specStamp", pad2(state.demos.length));

    renderRoadmap();
    renderGallery();

    const m = window.location.hash.match(/^#\/play\/(.+)$/);
    if (m) {
      const target = state.demos.find((d) => d.id === m[1]);
      if (target) openTheater(target, false);
    }
  }

  init().catch((err) => {
    console.error(err);
    els.grid.innerHTML = `<div style="padding:24px;border:2px solid #111214;background:#fff;">${t("loadError", err.message)}</div>`;
  });
})();
