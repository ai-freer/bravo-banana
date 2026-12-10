/**
 * Bravo Banana — Portal & Theater Bilingual (zh / en) Store
 */
(function () {
  const STORAGE_KEY = "bb_lang";
  const VALID_LANGS = new Set(["zh", "en"]);

  const ROADMAP_SLOTS = {
    zh: [
      { num: "#06", family: "01 空间与光影", title: "3D 立体折纸绘本", desc: "围绕折痕轴的铰链动力学，翻页瞬间多层镂空插画立体弹起。" },
      { num: "#07", family: "01 空间与光影", title: "单图提灯夜游重打光", desc: "Depth + Normal 实时点光源追光，微角度视差浮雕画廊。" },
      { num: "#08", family: "01 空间与光影", title: "白模相机投射 3D 舞台", desc: "极简 3D 白模锚定手绘贴图再投射回几何体，支持大幅环绕运镜。" },
      { num: "#09", family: "02 拆层与叙事", title: "多幕 2.5D 滚动视差故事", desc: "6 层全画幅对齐透明前景+补底远景，随滚轮演绎多幕电影叙事。" },
      { num: "#10", family: "02 拆层与叙事", title: "2.5D 皮影关节木偶舞台", desc: "头身臂衣摆分件补齐，正弦呼吸与风阻物理驱动 60fps 互动皮影。" },
      { num: "#11", family: "03 触感与表面", title: "2D 物理微缩奇物玩具盒", desc: "批量透明 PNG 自动提取 Alpha 碰撞轮廓，喂给物理引擎拖拽把玩。" },
      { num: "#12", family: "03 触感与表面", title: "昼夜四季无级滑块画卷", desc: "机位锁死的晨雾/烈日/晚霞/冬雪多态加亮遮罩渐变融合。" },
      { num: "#13", family: "04 语义与建造", title: "锈湖风局部手术刀密室", desc: "硬蒙版定向改图与热区 JSON 同步生成，零走样点选解谜。" },
      { num: "#14", family: "04 语义与建造", title: "等轴测微缩沙盘造景器", desc: "14 图锁定 30° 机位批量生成模块化地块，网页实时拼搭江南水院。" },
      { num: "#15", family: "05 矢量与尺度", title: "一笔生长活体矢量海报", desc: "svg_layering 分层可编辑 SVG，支持笔顺描线生长、改字与音频律动。" }
    ],
    en: [
      { num: "#06", family: "01 Space & Light", title: "3D Pop-up Origami Book", desc: "Crease-hinge kinematics that pop multi-layer cut-paper illustrations upright as pages open." },
      { num: "#07", family: "01 Space & Light", title: "Lantern Night Relighting", desc: "Depth + Normal real-time point light tracking with subtle parallax relief." },
      { num: "#08", family: "01 Space & Light", title: "White-Model Camera Projection", desc: "Minimal 3D proxy geometry anchored with hand-painted textures for wide orbit shots." },
      { num: "#09", family: "02 Layers & Story", title: "Multi-Act 2.5D Parallax Scroll", desc: "6 aligned foreground RGBA layers + inpainted vistas driven by scroll." },
      { num: "#10", family: "02 Layers & Story", title: "2.5D Articulated Shadow Puppet", desc: "Modular head/torso/limb cutouts with sine breathing and wind physics at 60fps." },
      { num: "#11", family: "03 Tactile & Surface", title: "2D Physics Curio Toybox", desc: "Auto-extracted Alpha collision hulls for draggable rigid-body desktop curios." },
      { num: "#12", family: "03 Tactile & Surface", title: "Four Seasons Continuum Slider", desc: "Camera-locked dawn/noon/dusk/snow states blended via physical light masks." },
      { num: "#13", family: "04 Semantic & Build", title: "Zero-Drift Forensic Anomaly Room", desc: "Surgical hard masks and aligned region JSON for pixel-locked anomaly hunting." },
      { num: "#14", family: "04 Semantic & Build", title: "Isometric Diorama Builder", desc: "Camera-locked 30° modular tiles assembled live into a waterside courtyard." },
      { num: "#15", family: "05 Vector & Scale", title: "Living Stroke SVG Poster", desc: "Layered editable SVG with path-draw growth, live typography, and audio reactivity." }
    ]
  };

  const UI_STRINGS = {
    zh: {
      docTitle: "Bravo Banana // Interactive Banana 3 Lab",
      tagline: "Banana 3 结构化视觉能力 · 可把玩交互卡带聚合站",
      specStamp: (count) => `${count} LIVE CARTRIDGES · 15 PATTERNS · 0 VIDEO`,
      peelPreviewTitle: "在画廊卡片上直接预览 Banana 3 底牌资产",
      peelPreviewOn: "🍌 PEEL PREVIEW · ON",
      peelPreviewOff: "🍌 PEEL PREVIEW · OFF",
      langSwitchAria: "切换中英文 / Switch Language",
      filterAria: "Banana 3 能力象限筛选",
      families: {
        all: "ALL",
        spatial: "01 空间与光影",
        layers: "02 拆层与叙事",
        tactile: "03 触感与表面",
        semantic: "04 语义与建造",
        vector: "05 矢量与尺度"
      },
      labChip: "外潮玩画廊 × 内自适应剧场",
      labNote: "点开卡带进入沉浸舞台，舞台底色随作品光学气质自动切换（暗房 / 工作室 / 宣纸）",
      gridAria: "首批首发镇馆作品卡带",
      cardOpenAria: (title) => `打开 ${title}`,
      cardAssetsCount: (n) => `${n} ASSETS`,
      playBtn: "进入剧场 ▶",
      peelSmBtn: "🍌 Peel",
      loadError: (msg) => `加载卡带索引失败：${msg}`,
      roadmapAria: "其余 10 种 Banana 3 玩法预留卡槽",
      roadmapKicker: "CARTRIDGE EXPANSION BAY · #06 – #15",
      roadmapTitle: "其余 10 个待插卡槽蓝图（随时按 DEMO_SPEC.md 扩展上架）",
      roadmapCollapse: "收起蓝图",
      roadmapExpand: "展开蓝图",
      roadmapBadge: "BLUEPRINT",
      footerShortcutsHtml: '按 <kbd>P</kbd> 一键剥皮看素材 · 按 <kbd>Esc</kbd> 返回画廊',
      backBtnHtml: '← 画廊 <kbd>Esc</kbd>',
      backBtnTitle: "返回画廊 (Esc)",
      defaultAmbience: "自适应舞台",
      ambienceGroupAria: "舞台沉浸底色预览",
      ampAuto: "推荐",
      ampAutoTitle: "作品推荐沉浸底色",
      ampDark: "暗房",
      ampDarkTitle: "对比纯暗房黑",
      ampLight: "亮底",
      ampLightTitle: "对比亮白宣纸/画廊底",
      peelBtnClosedHtml: '🍌 Peel 看底牌 <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> 收起底牌 ✓ <kbd>P</kbd>',
      peelBtnTitle: "剥开香蕉看 Banana 3 原始素材 (P)",
      standaloneBtn: "↗ 独立打开",
      standaloneBtnTitle: "在新标签页独立打开此作品",
      stageFrameTitle: "交互作品舞台",
      peelDrawerAria: "🍌 Peel 资产解剖台",
      peelKicker: "🍌 PEEL ANATOMY // 底牌拆解",
      peelDefaultHeadline: "底牌拆解",
      peelCloseAria: "关闭解剖台",
      dockPrev: "← 上一个",
      dockNext: "下一个 →",
      dockStripAria: "快速切换卡带",
      layerSpreadLabel: "3D 图层爆炸间距",
      layerSpreadAria: "调整 3D 图层爆炸间距",
      leftChannelAria: "左侧对比通道",
      rightChannelAria: "右侧对比通道",
      stageFitPrefix: "舞台底色适配",
      tabChannels: "⇄ 按住拉帘对比",
      tabLayers: "🥞 3D 爆炸叠层"
    },
    en: {
      docTitle: "Bravo Banana // Interactive Banana 3 Lab",
      tagline: "Banana 3 Structured Visuals · Interactive Playable Cartridge Lab",
      specStamp: (count) => `${count} LIVE CARTRIDGES · 15 PATTERNS · 0 VIDEO`,
      peelPreviewTitle: "Preview Banana 3 raw structural assets directly on gallery cards",
      peelPreviewOn: "🍌 PEEL PREVIEW · ON",
      peelPreviewOff: "🍌 PEEL PREVIEW · OFF",
      langSwitchAria: "切换中英文 / Switch Language",
      filterAria: "Filter by Banana 3 capability family",
      families: {
        all: "ALL",
        spatial: "01 Space & Light",
        layers: "02 Layers & Story",
        tactile: "03 Tactile & Surface",
        semantic: "04 Semantic & Build",
        vector: "05 Vector & Scale"
      },
      labChip: "POP GALLERY × ADAPTIVE STAGE",
      labNote: "Open any cartridge to enter an adaptive stage whose backdrop shifts with each piece's optical mood (Darkroom / Atelier / Paper)",
      gridAria: "Interactive Cartridge Gallery",
      cardOpenAria: (title) => `Open ${title}`,
      cardAssetsCount: (n) => `${n} ASSETS`,
      playBtn: "Enter Stage ▶",
      peelSmBtn: "🍌 Peel",
      loadError: (msg) => `Failed to load cartridge registry: ${msg}`,
      roadmapAria: "Reserved expansion cartridge slots",
      roadmapKicker: "CARTRIDGE EXPANSION BAY · #06 – #15",
      roadmapTitle: "Reserved Cartridge Blueprints (Extend anytime via DEMO_SPEC.md)",
      roadmapCollapse: "Hide Blueprints",
      roadmapExpand: "Show Blueprints",
      roadmapBadge: "BLUEPRINT",
      footerShortcutsHtml: 'Press <kbd>P</kbd> to Peel raw assets · Press <kbd>Esc</kbd> for Gallery',
      backBtnHtml: '← Gallery <kbd>Esc</kbd>',
      backBtnTitle: "Back to Gallery (Esc)",
      defaultAmbience: "Adaptive Stage",
      ambienceGroupAria: "Stage backdrop preview",
      ampAuto: "Auto",
      ampAutoTitle: "Recommended stage backdrop",
      ampDark: "Dark",
      ampDarkTitle: "Compare pure darkroom black",
      ampLight: "Light",
      ampLightTitle: "Compare bright paper / atelier backdrop",
      peelBtnClosedHtml: '🍌 Peel Assets <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> Hide Peel ✓ <kbd>P</kbd>',
      peelBtnTitle: "Inspect Banana 3 raw structural assets (P)",
      standaloneBtn: "↗ Standalone",
      standaloneBtnTitle: "Open this cartridge in a new tab",
      stageFrameTitle: "Interactive Cartridge Stage",
      peelDrawerAria: "🍌 Peel Asset Anatomy",
      peelKicker: "🍌 PEEL ANATOMY // RAW ASSETS",
      peelDefaultHeadline: "Asset Breakdown",
      peelCloseAria: "Close Peel Drawer",
      dockPrev: "← Prev",
      dockNext: "Next →",
      dockStripAria: "Quick cartridge switcher",
      layerSpreadLabel: "3D Layer Spread",
      layerSpreadAria: "Adjust 3D layer explosion spread",
      leftChannelAria: "Left comparison channel",
      rightChannelAria: "Right comparison channel",
      stageFitPrefix: "Stage Backdrop Fit",
      tabChannels: "⇄ Curtain Split",
      tabLayers: "🥞 3D Layer Stack"
    }
  };

  function normalizeLang(raw) {
    const val = String(raw || "").trim().toLowerCase();
    if (val === "en" || val.startsWith("en-")) return "en";
    if (val === "zh" || val.startsWith("zh-")) return "zh";
    return null;
  }

  function detectInitialLang() {
    try {
      const params = new URLSearchParams(window.location.search);
      const q = normalizeLang(params.get("lang"));
      if (q && VALID_LANGS.has(q)) {
        try {
          localStorage.setItem(STORAGE_KEY, q);
        } catch (_) {}
        return q;
      }
    } catch (_) {}
    try {
      const saved = normalizeLang(localStorage.getItem(STORAGE_KEY));
      if (saved && VALID_LANGS.has(saved)) return saved;
    } catch (_) {}
    return "zh";
  }

  let currentLang = detectInitialLang();
  const listeners = new Set();

  function applyDocumentMeta(lang) {
    document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
    document.title = UI_STRINGS[lang].docTitle;
  }

  function broadcastToStage(lang) {
    const frame = document.getElementById("theater-frame");
    if (frame && frame.contentWindow) {
      try {
        frame.contentWindow.postMessage({ type: "bb:lang", lang }, "*");
      } catch (_) {}
    }
  }

  function setLang(next, opts = {}) {
    const normalized = normalizeLang(next) || "zh";
    const changed = normalized !== currentLang;
    currentLang = normalized;
    if (!opts.skipPersist) {
      try {
        localStorage.setItem(STORAGE_KEY, currentLang);
      } catch (_) {}
    }
    applyDocumentMeta(currentLang);
    broadcastToStage(currentLang);
    if (changed || opts.forceNotify) {
      listeners.forEach((cb) => {
        try {
          cb(currentLang);
        } catch (err) {
          console.error("[BBI18n] listener error:", err);
        }
      });
    }
    return currentLang;
  }

  function toggleLang() {
    return setLang(currentLang === "zh" ? "en" : "zh");
  }

  function t(key, ...args) {
    const dict = UI_STRINGS[currentLang] || UI_STRINGS.zh;
    const val = dict[key] !== undefined ? dict[key] : UI_STRINGS.zh[key];
    if (typeof val === "function") return val(...args);
    return val;
  }

  function localizeDemo(demo, langOverride) {
    if (!demo) return demo;
    const lang = normalizeLang(langOverride) || currentLang;
    if (lang !== "en") return demo;

    const en = demo.en || {};
    const stageSrc = demo.stage || {};
    const enStage = en.stage || {};
    const peelSrc = demo.peel || {};
    const enPeel = en.peel || {};

    let ambienceLabel = enStage.ambienceLabel;
    if (!ambienceLabel && typeof stageSrc.ambienceLabel === "string") {
      const parts = stageSrc.ambienceLabel.split("·");
      ambienceLabel = parts.length > 1 ? parts[parts.length - 1].trim() : stageSrc.ambienceLabel;
    }

    const localizedItems = (peelSrc.items || []).map((item, idx) => ({
      ...item,
      label: (enPeel.items && enPeel.items[idx]) || item.label
    }));

    return {
      ...demo,
      title: en.title || demo.title,
      subtitle: en.subtitle || demo.subtitle,
      summary: en.summary || demo.summary,
      familyLabel: en.familyLabel || UI_STRINGS.en.families[demo.family] || demo.familyLabel,
      capabilities: Array.isArray(en.capabilities) && en.capabilities.length ? en.capabilities : demo.capabilities,
      gesture: en.gesture || demo.gesture,
      stats: en.stats || demo.stats,
      stage: {
        ...stageSrc,
        ambienceLabel: ambienceLabel || UI_STRINGS.en.defaultAmbience,
        note: enStage.note || stageSrc.note
      },
      peel: {
        ...peelSrc,
        headline: enPeel.headline || peelSrc.headline,
        summary: enPeel.summary || peelSrc.summary,
        items: localizedItems
      }
    };
  }

  applyDocumentMeta(currentLang);

  window.addEventListener("storage", (e) => {
    if (e.key === STORAGE_KEY && e.newValue) {
      const next = normalizeLang(e.newValue);
      if (next && next !== currentLang) {
        setLang(next, { skipPersist: true });
      }
    }
  });

  window.BBI18n = {
    getLang: () => currentLang,
    setLang,
    toggleLang,
    t,
    getRoadmapSlots: (langOverride) => {
      const lang = normalizeLang(langOverride) || currentLang;
      return ROADMAP_SLOTS[lang] || ROADMAP_SLOTS.zh;
    },
    localizeDemo,
    broadcastToStage,
    onChange(cb) {
      if (typeof cb === "function") listeners.add(cb);
      return () => listeners.delete(cb);
    }
  };
})();
