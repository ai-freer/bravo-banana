/**
 * Bravo Banana — Universal Peel Inspector
 * Renders 3D exploded layer stacks ("layers") or interactive channel curtain comparators ("channels")
 * inside the adaptive theater drawer, with instant mode switching and true hold-and-drag scrubbing.
 */
(function () {
  function resolveSrc(demo, rel) {
    return `${demo.basePath}/${rel}`;
  }

  function t(key, ...args) {
    return window.BBI18n ? window.BBI18n.t(key, ...args) : key;
  }

  function renderLayersMode(container, demo) {
    const items = demo.peel.items || [];
    const defaultGap = Math.max(10, Math.min(24, Math.round(180 / Math.max(1, items.length))));
    const controls = document.createElement("div");
    controls.className = "bb-stack-controls";
    controls.innerHTML = `
      <span>${t("layerSpreadLabel")}</span>
      <input type="range" min="6" max="36" value="${defaultGap}" aria-label="${t("layerSpreadAria")}" />
      <span class="bb-stack-val">${defaultGap}px</span>
    `;

    const stage = document.createElement("div");
    stage.className = "bb-stack-stage";

    const stack3d = document.createElement("div");
    stack3d.className = "bb-stack-3d";

    const planes = items.map((item) => {
      const plane = document.createElement("div");
      plane.className = "bb-stack-plane";
      plane.innerHTML = `<img draggable="false" src="${resolveSrc(demo, item.src)}" alt="${item.label}" loading="lazy" />`;
      stack3d.appendChild(plane);
      return plane;
    });

    const applySpread = (gap) => {
      const mid = (planes.length - 1) / 2;
      planes.forEach((plane, idx) => {
        const z = (idx - mid) * gap;
        plane.style.transform = `translateZ(${z}px)`;
      });
    };
    applySpread(defaultGap);

    const slider = controls.querySelector("input");
    const valEl = controls.querySelector(".bb-stack-val");
    slider.addEventListener("input", () => {
      const gap = Number(slider.value);
      valEl.textContent = `${gap}px`;
      applySpread(gap);
    });

    stage.appendChild(stack3d);
    container.appendChild(controls);
    container.appendChild(stage);

    return {
      highlight(index) {
        planes.forEach((p, i) => {
          p.classList.toggle("is-focused", index === i);
          p.classList.toggle("is-dimmed", index !== null && index !== i);
        });
      }
    };
  }

  function renderChannelsMode(container, demo) {
    const items = demo.peel.items || [];
    if (items.length < 2) return { highlight() {} };

    let leftIdx = 0;
    let rightIdx = items.findIndex((it, i) => i > 0 && !(it.tag || "").includes("POPOUT"));
    if (rightIdx < 0) rightIdx = 1;
    let splitPct = 50;

    const selects = document.createElement("div");
    selects.className = "bb-curtain-selects";

    const makeSelect = (initialIdx, label) => {
      const wrap = document.createElement("div");
      wrap.className = "bb-select-wrap";

      const txt = document.createElement("span");
      txt.className = "bb-select-label";

      const caret = document.createElement("span");
      caret.className = "bb-select-caret";
      caret.setAttribute("aria-hidden", "true");
      caret.textContent = "▾";

      const sel = document.createElement("select");
      sel.setAttribute("aria-label", label);
      items.forEach((it, i) => {
        const opt = document.createElement("option");
        opt.value = String(i);
        opt.textContent = it.label;
        if (i === initialIdx) opt.selected = true;
        sel.appendChild(opt);
      });

      const syncLabel = () => {
        const cur = items[Number(sel.value)] || items[0];
        txt.textContent = cur ? cur.label : "";
        wrap.title = txt.textContent;
      };
      syncLabel();

      wrap.appendChild(txt);
      wrap.appendChild(caret);
      wrap.appendChild(sel);
      return { wrap, sel, syncLabel };
    };

    const leftCtrl = makeSelect(leftIdx, t("leftChannelAria"));
    const rightCtrl = makeSelect(rightIdx, t("rightChannelAria"));
    const selLeft = leftCtrl.sel;
    const selRight = rightCtrl.sel;
    selects.appendChild(leftCtrl.wrap);
    selects.appendChild(rightCtrl.wrap);

    const box = document.createElement("div");
    box.className = "bb-curtain-box";
    box.innerHTML = `
      <img class="bb-curtain-img bb-curtain-right" draggable="false" src="${resolveSrc(demo, items[rightIdx].src)}" alt="${items[rightIdx].label}" />
      <div class="bb-curtain-top-wrap" style="clip-path: inset(0 ${100 - splitPct}% 0 0);">
        <img class="bb-curtain-img bb-curtain-left" draggable="false" src="${resolveSrc(demo, items[leftIdx].src)}" alt="${items[leftIdx].label}" />
      </div>
      <div class="bb-curtain-divider" style="left: ${splitPct}%;"></div>
      <div class="bb-curtain-handle" style="left: ${splitPct}%;">⇄</div>
    `;

    const imgRight = box.querySelector(".bb-curtain-right");
    const imgLeft = box.querySelector(".bb-curtain-left");
    const topWrap = box.querySelector(".bb-curtain-top-wrap");
    const divider = box.querySelector(".bb-curtain-divider");
    const handle = box.querySelector(".bb-curtain-handle");

    const fitAspect = () => {
      const nw = imgLeft.naturalWidth || imgRight.naturalWidth;
      const nh = imgLeft.naturalHeight || imgRight.naturalHeight;
      if (!nw || !nh) return;
      const maxW = container.clientWidth || 380;
      const maxH = 268;
      const ar = nw / nh;
      let w = maxW;
      let h = w / ar;
      if (h > maxH) {
        h = maxH;
        w = h * ar;
      }
      box.style.width = `${Math.round(w)}px`;
      box.style.height = `${Math.round(h)}px`;
    };

    imgLeft.addEventListener("load", fitAspect);
    imgRight.addEventListener("load", fitAspect);

    const updateSplit = (pct) => {
      splitPct = Math.max(2, Math.min(98, pct));
      topWrap.style.clipPath = `inset(0 ${100 - splitPct}% 0 0)`;
      divider.style.left = `${splitPct}%`;
      handle.style.left = `${splitPct}%`;
    };

    let dragging = false;
    let activePointerId = null;

    const moveAt = (clientX) => {
      const rect = box.getBoundingClientRect();
      if (!rect.width) return;
      updateSplit(((clientX - rect.left) / rect.width) * 100);
    };

    box.addEventListener("dragstart", (e) => e.preventDefault());
    box.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      dragging = true;
      activePointerId = e.pointerId;
      try {
        box.setPointerCapture(e.pointerId);
      } catch (_) {}
      moveAt(e.clientX);
    });
    box.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      e.preventDefault();
      moveAt(e.clientX);
    });
    const endDrag = (e) => {
      if (!dragging) return;
      dragging = false;
      if (activePointerId !== null) {
        try {
          box.releasePointerCapture(activePointerId);
        } catch (_) {}
        activePointerId = null;
      }
    };
    box.addEventListener("pointerup", endDrag);
    box.addEventListener("pointercancel", endDrag);
    box.addEventListener("lostpointercapture", () => {
      dragging = false;
      activePointerId = null;
    });

    selLeft.addEventListener("change", () => {
      leftIdx = Number(selLeft.value);
      leftCtrl.syncLabel();
      imgLeft.src = resolveSrc(demo, items[leftIdx].src);
    });
    selRight.addEventListener("change", () => {
      rightIdx = Number(selRight.value);
      rightCtrl.syncLabel();
      imgRight.src = resolveSrc(demo, items[rightIdx].src);
    });

    container.appendChild(selects);
    container.appendChild(box);
    requestAnimationFrame(fitAspect);

    return {
      highlight(index) {
        if (index !== null && index !== leftIdx) {
          rightIdx = index;
          selRight.value = String(index);
          rightCtrl.syncLabel();
          imgRight.src = resolveSrc(demo, items[rightIdx].src);
        }
      }
    };
  }

  window.PeelInspector = {
    _activeViewMode: null,
    _lastDemoId: null,
    render(demo, viewOverride) {
      const content = document.getElementById("peel-content");
      const headline = document.getElementById("peel-headline");
      const stageNote = document.getElementById("peel-stage-note");
      const footprint = document.getElementById("peel-footprint");

      const localized = window.BBI18n ? window.BBI18n.localizeDemo(demo) : demo;
      if (this._lastDemoId !== localized.id) {
        this._lastDemoId = localized.id;
        this._activeViewMode = null;
      }

      headline.textContent = localized.peel.headline || t("peelDefaultHeadline");
      stageNote.innerHTML = `<strong>${t("stageFitPrefix")} · ${localized.stage.ambienceLabel}</strong><br/>${localized.stage.note}`;
      footprint.textContent = `🍌 ${localized.stats}`;

      const activeMode = viewOverride || this._activeViewMode || localized.peel.mode || "channels";
      this._activeViewMode = activeMode;

      content.innerHTML = "";
      const summary = document.createElement("p");
      summary.className = "bb-peel-summary";
      summary.textContent = localized.peel.summary || "";
      content.appendChild(summary);

      const tabs = document.createElement("div");
      tabs.className = "bb-peel-view-tabs";
      tabs.innerHTML = `
        <button type="button" class="bb-peel-view-tab ${activeMode === "channels" ? "is-active" : ""}" data-mode="channels">${t("tabChannels")}</button>
        <button type="button" class="bb-peel-view-tab ${activeMode === "layers" ? "is-active" : ""}" data-mode="layers">${t("tabLayers")}</button>
      `;
      tabs.addEventListener("click", (e) => {
        const btn = e.target.closest(".bb-peel-view-tab");
        if (!btn) return;
        this._activeViewMode = btn.dataset.mode;
        window.PeelInspector.render(demo, btn.dataset.mode);
      });
      content.appendChild(tabs);

      const visualizer =
        activeMode === "layers"
          ? renderLayersMode(content, localized)
          : renderChannelsMode(content, localized);

      const list = document.createElement("div");
      list.className = "bb-asset-list";

      (localized.peel.items || []).forEach((item, idx) => {
        const card = document.createElement("div");
        card.className = "bb-asset-card";
        card.innerHTML = `
          <div class="bb-asset-thumb">
            <img draggable="false" src="${resolveSrc(localized, item.src)}" alt="${item.label}" loading="lazy" />
          </div>
          <div class="bb-asset-meta">
            <div class="bb-asset-tag">${item.tag || "ASSET"}</div>
            <div class="bb-asset-name">${item.label}</div>
          </div>
        `;
        card.addEventListener("mouseenter", () => visualizer.highlight(idx));
        card.addEventListener("mouseleave", () => visualizer.highlight(null));
        card.addEventListener("click", () => visualizer.highlight(idx));
        list.appendChild(card);
      });

      content.appendChild(list);
    }
  };
})();
