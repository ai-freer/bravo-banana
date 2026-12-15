/**
 * Bravo Banana — Shared 6-Language (zh / en / ja / ko / es / fr) Runtime for All 15 Demos
 */
(function () {
  const trackedAudioContexts = new Set();
  const visibilitySuspendedContexts = new Set();
  let isDemoAudioTornDown = false;

  function wrapAudioContextCtor(Ctor) {
    if (typeof Ctor !== "function" || Ctor.__bbWrapped) return Ctor;
    const Wrapped = new Proxy(Ctor, {
      construct(target, args, newTarget) {
        const ctx = Reflect.construct(target, args, newTarget === Wrapped ? target : newTarget);
        if (typeof ctx.resume === "function") {
          const origResume = ctx.resume.bind(ctx);
          ctx.resume = function () {
            if (isDemoAudioTornDown) return Promise.resolve();
            return origResume();
          };
        }
        if (isDemoAudioTornDown) {
          try { ctx.close().catch(() => {}); } catch (_) {}
        } else {
          trackedAudioContexts.add(ctx);
        }
        return ctx;
      }
    });
    try {
      Object.defineProperty(Wrapped, "__bbWrapped", { value: true });
    } catch (_) {}
    return Wrapped;
  }

  const NativeAC = window.AudioContext;
  const NativeWebkitAC = window.webkitAudioContext;
  if (typeof NativeAC === "function") {
    const wrappedAC = wrapAudioContextCtor(NativeAC);
    window.AudioContext = wrappedAC;
    if (NativeWebkitAC === NativeAC) {
      window.webkitAudioContext = wrappedAC;
    } else if (typeof NativeWebkitAC === "function") {
      window.webkitAudioContext = wrapAudioContextCtor(NativeWebkitAC);
    }
  } else if (typeof NativeWebkitAC === "function") {
    window.webkitAudioContext = wrapAudioContextCtor(NativeWebkitAC);
  }

  function silenceAllDemoAudio() {
    isDemoAudioTornDown = true;
    visibilitySuspendedContexts.clear();
    trackedAudioContexts.forEach((ctx) => {
      if (ctx && ctx.state !== "closed") {
        try {
          if (typeof ctx.suspend === "function") ctx.suspend().catch(() => {});
        } catch (_) {}
        try {
          if (typeof ctx.close === "function") ctx.close().catch(() => {});
        } catch (_) {}
      }
    });
    trackedAudioContexts.clear();
    document.querySelectorAll("audio, video").forEach((el) => {
      try {
        el.pause();
        el.muted = true;
      } catch (_) {}
    });
  }

  window.__bbSilenceAllAudio = silenceAllDemoAudio;
  window.addEventListener("pagehide", silenceAllDemoAudio);
  window.addEventListener("beforeunload", silenceAllDemoAudio);
  window.addEventListener("unload", silenceAllDemoAudio);
  document.addEventListener("visibilitychange", () => {
    if (isDemoAudioTornDown) return;
    if (document.hidden) {
      trackedAudioContexts.forEach((ctx) => {
        if (ctx && ctx.state === "running") {
          visibilitySuspendedContexts.add(ctx);
          try { ctx.suspend().catch(() => {}); } catch (_) {}
        }
      });
    } else {
      visibilitySuspendedContexts.forEach((ctx) => {
        if (ctx && ctx.state === "suspended") {
          try { ctx.resume().catch(() => {}); } catch (_) {}
        }
      });
      visibilitySuspendedContexts.clear();
    }
  });

  const STORAGE_KEY = "bb_lang";
  const ATTRS = ["title", "aria-label", "placeholder", "alt"];
  const LANG_INDEX = { en: 0, ja: 1, ko: 2, es: 3, fr: 4 };

  const LANG_OPTIONS = [
    {
      code: "zh",
      htmlLang: "zh-CN",
      label: "简体中文",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#DE2910"/>' +
        '<polygon points="4.2,2.1 4.8,3.9 6.7,3.9 5.2,5 5.8,6.8 4.2,5.7 2.6,6.8 3.2,5 1.7,3.9 3.6,3.9" fill="#FFDE00"/>' +
        '<circle cx="8.2" cy="2.3" r="0.65" fill="#FFDE00"/><circle cx="9.6" cy="3.6" r="0.65" fill="#FFDE00"/>' +
        '<circle cx="9.6" cy="5.5" r="0.65" fill="#FFDE00"/><circle cx="8.2" cy="6.8" r="0.65" fill="#FFDE00"/>' +
        "</svg>"
    },
    {
      code: "en",
      htmlLang: "en",
      label: "English",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFF"/>' +
        '<path d="M0 1h20M0 3h20M0 5h20M0 7h20M0 9h20M0 11h20M0 13h20" stroke="#B22234" stroke-width="1.15"/>' +
        '<rect width="9.5" height="7.6" fill="#3C3B6E"/>' +
        '<g fill="#FFF"><circle cx="2" cy="1.8" r="0.55"/><circle cx="4.8" cy="1.8" r="0.55"/><circle cx="7.5" cy="1.8" r="0.55"/>' +
        '<circle cx="3.4" cy="3.8" r="0.55"/><circle cx="6.2" cy="3.8" r="0.55"/><circle cx="2" cy="5.8" r="0.55"/>' +
        '<circle cx="4.8" cy="5.8" r="0.55"/><circle cx="7.5" cy="5.8" r="0.55"/></g></svg>'
    },
    {
      code: "ja",
      htmlLang: "ja",
      label: "日本語",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFFFFF"/>' +
        '<circle cx="10" cy="7" r="4" fill="#BC002D"/></svg>'
    },
    {
      code: "ko",
      htmlLang: "ko",
      label: "한국어",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFFFFF"/>' +
        '<g transform="translate(10 7)">' +
        '<path d="M-3.3,0 A3.3,3.3 0 0,1 3.3,0 A1.65,1.65 0 0,1 0,0 A1.65,1.65 0 0,0 -3.3,0 Z" fill="#CD2E3A"/>' +
        '<path d="M3.3,0 A3.3,3.3 0 0,1 -3.3,0 A1.65,1.65 0 0,1 0,0 A1.65,1.65 0 0,0 3.3,0 Z" fill="#0047A0"/></g>' +
        '<g stroke="#111" stroke-width="0.85">' +
        '<path d="M3.1,4.3 L4.9,2.1 M4.1,5.1 L5.9,2.9 M5.1,5.9 L6.9,3.7"/>' +
        '<path d="M13.1,3.7 L14.9,5.9 M14.1,2.9 L15.9,5.1 M15.1,2.1 L16.9,4.3"/>' +
        '<path d="M3.1,9.7 L4.9,11.9 M4.1,8.9 L5.9,11.1 M5.1,8.1 L6.9,10.3"/>' +
        '<path d="M13.1,10.3 L14.9,8.1 M14.1,11.1 L15.9,8.9 M15.1,11.9 L16.9,9.7"/></g></svg>'
    },
    {
      code: "es",
      htmlLang: "es",
      label: "Español",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#AA151B"/>' +
        '<rect y="3.5" width="20" height="7" fill="#F1BF00"/>' +
        '<rect x="4.2" y="5" width="2.4" height="3.6" rx="0.6" fill="#AA151B"/>' +
        '<circle cx="5.4" cy="4.6" r="0.8" fill="#AA151B"/></svg>'
    },
    {
      code: "fr",
      htmlLang: "fr",
      label: "Français",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="16" height="11" aria-hidden="true">' +
        '<rect width="6.7" height="14" fill="#002395"/>' +
        '<rect x="6.7" width="6.6" height="14" fill="#FFFFFF"/>' +
        '<rect x="13.3" width="6.7" height="14" fill="#ED2939"/></svg>'
    }
  ];

  const VALID_LANGS = new Set(LANG_OPTIONS.map((l) => l.code));

  function getDemoId() {
    const m = window.location.pathname.match(/\/demos\/([^/]+)\//);
    return m ? m[1] : "";
  }

  function normalizeLang(raw) {
    const val = String(raw || "").trim().toLowerCase();
    if (val === "zh" || val.startsWith("zh-")) return "zh";
    if (val === "en" || val.startsWith("en-")) return "en";
    if (val === "ja" || val.startsWith("ja-")) return "ja";
    if (val === "ko" || val.startsWith("ko-")) return "ko";
    if (val === "es" || val.startsWith("es-")) return "es";
    if (val === "fr" || val.startsWith("fr-")) return "fr";
    return null;
  }

  function getLangMeta(code) {
    const norm = normalizeLang(code) || currentLang;
    return LANG_OPTIONS.find((l) => l.code === norm) || LANG_OPTIONS[0];
  }

  function detectInitialLang() {
    try {
      const params = new URLSearchParams(window.location.search);
      const q = normalizeLang(params.get("lang"));
      if (q && VALID_LANGS.has(q)) {
        try { localStorage.setItem(STORAGE_KEY, q); } catch (_) {}
        return q;
      }
    } catch (_) {}
    try {
      const saved = normalizeLang(localStorage.getItem(STORAGE_KEY));
      if (saved && VALID_LANGS.has(saved)) return saved;
    } catch (_) {}
    return "zh";
  }

  const DEMO_ID = getDemoId();
  let currentLang = detectInitialLang();

  const DEMO_DICT = {
  "01-dragon-holo-card": {
    "exact": {
      "山海鎏金 · 应龙 — 裸眼 3D 破框全息闪卡": [
        "Gilded Mythos · Winged Yinglong — Frame-Breaking 3D Holo Card",
        "山海鎏金 · 応龍 — 枠を破る裸眼 3D ホログラムカード",
        "산해유금 · 응룡 — 프레임 돌파 무안경 3D 홀로그램 카드",
        "Mito Dorado · Dragón Yinglong — Carta Holográfica 3D",
        "Mythe Doré · Dragon Yinglong — Carte Holographique 3D"
      ],
      "山海鎏金 · 应龙": [
        "Gilded Mythos · Winged Yinglong",
        "山海鎏金 · 応龍",
        "산해유금 · 응룡",
        "Mito Dorado · Yinglong",
        "Mythe Doré · Yinglong"
      ],
      "破框应龙": [
        "Pop-Out Yinglong",
        "枠外飛び出し応龍",
        "프레임 돌파 응룡",
        "Yinglong Fuera de Marco",
        "Yinglong Hors-Cadre"
      ],
      "全息闪卡模式控制": [
        "Holographic Card Mode Controls",
        "ホログラムカード操作",
        "홀로그램 카드 모드 제어",
        "Controles de Carta Holográfica",
        "Contrôles de Carte Holographique"
      ],
      "🌈 彩虹薄膜干涉": [
        "🌈 Rainbow Interference",
        "🌈 虹彩薄膜干渉",
        "🌈 무지개 박막 간섭",
        "🌈 Interferencia Arcoíris",
        "🌈 Interférence Arc-en-Ciel"
      ],
      "✨ 鎏金星芒": [
        "✨ Gilded Starburst",
        "✨ 金箔スターバースト",
        "✨ 금박 별빛 광채",
        "✨ Destello Dorado",
        "✨ Éclat Doré"
      ],
      "💎 棱镜碎钻": [
        "💎 Prism Crackle",
        "💎 プリズム砕ダイヤ",
        "💎 프리즘 크래클",
        "💎 Prisma Diamante",
        "💎 Éclats de Prisme"
      ],
      "● 自动巡游：开": [
        "● Auto Orbit: ON",
        "● 自動巡回：ON",
        "● 자동 궤도：ON",
        "● Órbita Auto: ON",
        "● Orbite Auto : ON"
      ],
      "○ 自动巡游：关": [
        "○ Auto Orbit: OFF",
        "○ 自動巡回：OFF",
        "○ 자동 궤도：OFF",
        "○ Órbita Auto: OFF",
        "○ Orbite Auto : OFF"
      ]
    }
  },
  "02-astrolabe-watch-xray": {
    "exact": {
      "天工浑天怀表 — X 光透视镜 & 12 层 2.5D 机械爆炸图": [
        "Celestial Armillary Pocket Watch — X-Ray Loupe & 12-Layer Exploded View",
        "天工渾天懐中時計 — X線ルーペ ＆ 12層メカニカル分解図",
        "천공 혼천 회중시계 — X선 투시 루페 & 12층 기계식 분해 뷰",
        "Reloj Armilar Celestial — Lupa de Rayos X y Despiece en 12 Capas",
        "Montre Armillaire Céleste — Loupe Rayons X & Vue Éclatée 12 Couches"
      ],
      "🔍 移动鼠标启动 X 光透视镜 · 向下滚动拆解 12 层精密机械": [
        "🔍 Move pointer for X-Ray lens · Scroll down to explode 12 precision layers",
        "🔍 カーソルで X線ルーペ起動 · 下スクロールで 12層機構を分解",
        "🔍 커서로 X선 투시경 작동 · 아래로 스크롤해 12층 정밀 기계 분해",
        "🔍 Mueve el cursor para Rayos X · Haz scroll para explotar 12 capas",
        "🔍 Bougez le curseur pour Rayons X · Molette pour éclater les 12 couches"
      ],
      "💥 12 层精密机械爆炸 · 滚轮控制深度 / 拖拽画面可 3D 环绕视角": [
        "💥 12-Layer Mechanical Explode · Scroll depth / Drag to 3D orbit",
        "💥 12層メカニカル分解中 · ホイールで深度制御 / ドラッグで 3D 回転",
        "💥 12층 정밀 기계 분해 · 휠로 깊이 조절 / 드래그로 3D 궤도 회전",
        "💥 Despiece en 12 Capas · Rueda para profundidad / Arrastra para orbitar",
        "💥 Vue Éclatée 12 Couches · Molette profondeur / Glisser pour orbiter"
      ],
      "怀表机芯内部": [
        "Astrolabe watch movement interior",
        "懐中時計ムーブメント内部",
        "회중시계 무브먼트 내부",
        "Interior del calibre armilar",
        "Intérieur du mouvement armillaire"
      ],
      "怀表景泰蓝表盖": [
        "Cloisonné astrolabe watch cover",
        "七宝焼の懐中時計外蓋",
        "칠보 성좌 회중시계 커버",
        "Tapa cloisonné del reloj",
        "Couvercle cloisonné de la montre"
      ],
      "12 层爆炸进度": [
        "12-Layer Explode",
        "12層 分解進捗",
        "12층 분해 진행도",
        "Despiece 12 Capas",
        "Éclatement 12 Couches"
      ],
      "💥 一键爆炸拆解": [
        "💥 Explode Layers",
        "💥 一括分解展開",
        "💥 원클릭 분해 전개",
        "💥 Explotar Capas",
        "💥 Éclater les Couches"
      ],
      "🔧 复位合盖": [
        "🔧 Reset & Close",
        "🔧 元の蓋へ戻す",
        "🔧 원위치 복귀",
        "🔧 Cerrar Caja",
        "🔧 Refermer"
      ],
      "🔭 超距爆炸 (1.6×)": [
        "🔭 Hyper Explode (1.6×)",
        "🔭 超広域分解 (1.6×)",
        "🔭 초광폭 분해 (1.6×)",
        "🔭 Hiper-Despiece (1.6×)",
        "🔭 Hyper-Éclatement (1.6×)"
      ],
      "🏷️ 标注：开": [
        "🏷️ Labels: ON",
        "🏷️ 注釈：ON",
        "🏷️ 라벨：ON",
        "🏷️ Etiquetas: ON",
        "🏷️ Repères : ON"
      ],
      "🏷️ 标注：关": [
        "🏷️ Labels: OFF",
        "🏷️ 注釈：OFF",
        "🏷️ 라벨：OFF",
        "🏷️ Etiquetas: OFF",
        "🏷️ Repères : OFF"
      ],
      "L01 · 鎏金雕花底盖": [
        "L01 · Engraved Caseback",
        "L01 · 鎏金彫花裏蓋",
        "L01 · 금도금 조각 백케이스",
        "L01 · Fondo Grabado",
        "L01 · Fond Gravé Doré"
      ],
      "L02 · 蟠龙表冠与吊环": [
        "L02 · Dragon Crown & Bow",
        "L02 · 蟠龍りゅうずと吊り環",
        "L02 · 반룡 용두 및 보우 링",
        "L02 · Corona y Anilla",
        "L02 · Couronne & Bélière"
      ],
      "L03 · 镂空黑金主夹板": [
        "L03 · Black-Gold Mainplate",
        "L03 · 透かし黒金地板",
        "L03 · 흑금 메인플레이트",
        "L03 · Platina Negro y Oro",
        "L03 · Platine Or Noir"
      ],
      "L04 · 九点发条传动轮系": [
        "L04 · 9H Going Train",
        "L04 · 9時ゼンマイ輪列",
        "L04 · 9시 태엽 기어열",
        "L04 · Tren de Rodaje 9h",
        "L04 · Rouage Barillet 9h"
      ],
      "L05 · 三点烤蓝星象轮": [
        "L05 · 3H Blued Star Wheel",
        "L05 · 3時青焼き星車",
        "L05 · 3시 청화 별바퀴",
        "L05 · Rueda Estelar 3h",
        "L05 · Roue Étoilée 3h"
      ],
      "L06 · 六点陀飞轮擒纵笼": [
        "L06 · 6H Tourbillon Cage",
        "L06 · 6時トゥールビヨン",
        "L06 · 6시 투르비용 케이지",
        "L06 · Tourbillon 6h",
        "L06 · Tourbillon 6h"
      ],
      "L07 · 十二点日月星轨盘": [
        "L07 · 12H Sun-Moon Subdial",
        "L07 · 12時日月星軌盤",
        "L07 · 12시 일월 성궤판",
        "L07 · Subesfera Sol-Luna 12h",
        "L07 · Soleil & Lune 12h"
      ],
      "L08 · 雕花鎏金过桥骨架": [
        "L08 · Gilded Bridges",
        "L08 · 彫金ブリッジ骨格",
        "L08 · 금도금 조각 브리지",
        "L08 · Puentes Grabados",
        "L08 · Ponts Ciselés"
      ],
      "L09 · 红宝石轴眼与螺钉": [
        "L09 · Ruby Jewels & Screws",
        "L09 · ルビー軸受とネジ",
        "L09 · 루비 축석과 나사",
        "L09 · Rubíes y Tornillos",
        "L09 · Rubis & Visserie"
      ],
      "L10 · 浑天周天刻度内圈": [
        "L10 · Astrolabe Ring",
        "L10 · 渾天周天目盛リング",
        "L10 · 혼천 주천 눈금 링",
        "L10 · Anillo Armilar",
        "L10 · Bague Armillaire"
      ],
      "L11 · 双龙戏珠雕花外圈": [
        "L11 · Twin-Dragon Bezel",
        "L11 · 双龍彫花ベゼル",
        "L11 · 쌍룡 조각 베젤",
        "L11 · Bisel Doble Dragón",
        "L11 · Lunette Deux Dragons"
      ],
      "L12 · 景泰蓝星宿表盖": [
        "L12 · Cloisonné Cover",
        "L12 · 七宝星宿外蓋",
        "L12 · 칠보 성수 커버",
        "L12 · Tapa Cloisonné",
        "L12 · Couvercle Cloisonné"
      ]
    }
  },
  "12-neon-frost-window": {
    "exact": {
      "雨夜霓虹霜窗 — 凝霜涂抹与真实融水折射画布": [
        "Frostbound Neon Window — Frost Melting & Refractive Raindrops",
        "雨夜ネオンの霜窓 — 霜拭き取り ＆ 融解水滴屈折",
        "비 내리는 네온 성에 창 — 성에 닦기 & 빗방울 굴절",
        "Ventana Helada de Neón — Desempañado y Gotas Refractivas",
        "Vitre Givrée au Néon — Givre Tactile & Gouttes Réfractives"
      ],
      "🖌️ 在结霜车窗上滑动涂抹，融化冰晶并触发重力水珠折射": [
        "🖌️ Drag across the frosted glass to melt ice crystals & spawn refractive droplets",
        "🖌️ 結霜ガラスを指でなぞり、氷晶を溶かして重力水滴の屈折を発生させます",
        "🖌️ 성에 낀 차창을 문질러 얼음 결정을 녹이고 중력 물방울 굴절을 만드세요",
        "🖌️ Desliza sobre el cristal helado para fundir escarcha y crear gotas refractivas",
        "🖌️ Glissez sur la vitre givrée pour fondre le givre et libérer des gouttes réfractives"
      ],
      "🌬️ 哈气重新结霜": [
        "🌬️ Re-Frost Glass",
        "🌬️ 息を吹きかけ再結霜",
        "🌬️ 입김으로 다시 성에",
        "🌬️ Volver a Helar",
        "🌬️ Regivrer la Vitre"
      ],
      "笔刷：精细": [
        "Brush: Fine",
        "ブラシ：極細",
        "브러시：세밀",
        "Pincel: Fino",
        "Pinceau : Fin"
      ],
      "笔刷：中等": [
        "Brush: Medium",
        "ブラシ：標準",
        "브러시：보통",
        "Pincel: Medio",
        "Pinceau : Moyen"
      ],
      "笔刷：宽掌": [
        "Brush: Wide",
        "ブラシ：ワイド",
        "브러시：넓게",
        "Pincel: Ancho",
        "Pinceau : Large"
      ],
      "✨ 缓慢凝雾：开": [
        "✨ Slow Refrost: ON",
        "✨ 緩やか再結霜：ON",
        "✨ 서서히 결빙：ON",
        "✨ Rehelado Lento: ON",
        "✨ Regivre Doux : ON"
      ],
      "✨ 缓慢凝雾：关": [
        "✨ Slow Refrost: OFF",
        "✨ 緩やか再結霜：OFF",
        "✨ 서서히 결빙：OFF",
        "✨ Rehelado Lento: OFF",
        "✨ Regivre Doux : OFF"
      ],
      "💧 一键擦亮全窗": [
        "💧 Clear Window",
        "💧 窓全体を一気に拭く",
        "💧 창문 전체 닦기",
        "💧 Limpiar Cristal",
        "💧 Tout Essuyer"
      ]
    }
  },
  "04-retro-garage-reskin": {
    "exact": {
      "复古未来改装间 — 密集实例分割实时无损换肤": [
        "Retro-Future Coachworks — Dense Segmentation Material Restyling",
        "レトロフューチャー・ガレージ — 高密度分割リスキン",
        "레트로 퓨처 커스텀 개러지 — 고밀도 분할 무손실 리스킨",
        "Taller Retro-Futurista — Segmentación Densa y Reacabado",
        "Carrosserie Rétro-Futuriste — Segmentation Dense Sans Perte"
      ],
      "🎯 移动鼠标拾取车身 / 轮毂 / 座舱 / 灯牌 / 地坪": [
        "🎯 Hover to pick Body / Wheels / Canopy / Neon / Floor",
        "🎯 カーソルでボディ / ホイール / キャノピー / ネオン / 床を選択",
        "🎯 커서로 차체 / 휠 / 캐노피 / 네온 / 바닥 선택",
        "🎯 Pasa el cursor por Carrocería / Llantas / Cúpula / Neón / Suelo",
        "🎯 Survolez Carrosserie / Jantes / Verrière / Néon / Sol"
      ],
      "车壳涂装": [
        "Bodywork",
        "ボディ塗装",
        "차체 도색",
        "Carrocería",
        "Carrosserie"
      ],
      "锻造轮毂": [
        "Wheels",
        "鍛造ホイール",
        "단조 휠",
        "Llantas",
        "Jantes"
      ],
      "座舱天幕": [
        "Canopy",
        "キャノピー",
        "캐노피 유리",
        "Cúpula",
        "Verrière"
      ],
      "工坊灯牌": [
        "Neon Sign",
        "ネオン看板",
        "네온 간판",
        "Neón",
        "Néon"
      ],
      "环氧地坪": [
        "Floor",
        "フロア床",
        "에폭시 바닥",
        "Suelo",
        "Sol"
      ],
      "🎲 随机潮改": [
        "🎲 Randomize",
        "🎲 ランダムカスタム",
        "🎲 랜덤 커스텀",
        "🎲 Aleatorio",
        "🎲 Aléatoire"
      ],
      "👁️ 透视分割 ID 图": [
        "👁️ Seg ID Overlay",
        "👁️ 分割 ID オーバーレイ",
        "👁️ 분할 ID 오버레이",
        "👁️ Ver Mapa ID",
        "👁️ Calque ID"
      ],
      "👁️ 分割 ID 图：已开启": [
        "👁️ Seg ID Overlay: ON",
        "👁️ 分割 ID 表示：ON",
        "👁️ 분할 ID 표시：ON",
        "👁️ Mapa ID: ON",
        "👁️ Calque ID : ON"
      ],
      "背景墙体 (静态环境)": [
        "Background Wall (Static)",
        "背景壁面 (静的環境)",
        "배경 벽면 (정적 환경)",
        "Muro de Fondo (Estático)",
        "Mur de Fond (Statique)"
      ],
      "车壳涂装 Bodywork": [
        "Bodywork",
        "ボディ塗装 Bodywork",
        "차체 도색 Bodywork",
        "Carrocería",
        "Carrosserie"
      ],
      "锻造轮毂 Forged Wheels": [
        "Forged Wheels",
        "鍛造ホイール Wheels",
        "단조 휠 Wheels",
        "Llantas Forjadas",
        "Jantes Forgées"
      ],
      "座舱天幕 Canopy Glass": [
        "Canopy Glass",
        "キャノピー Canopy",
        "캐노피 유리 Canopy",
        "Cúpula Acristalada",
        "Verrière"
      ],
      "工坊灯牌 Studio Neon": [
        "Studio Neon",
        "ネオン看板 Neon",
        "공방 네온 Neon",
        "Neón del Taller",
        "Néon d'Atelier"
      ],
      "环氧地坪 Atelier Floor": [
        "Atelier Floor",
        "工房フロア Floor",
        "아틀리에 바닥 Floor",
        "Suelo del Taller",
        "Sol d'Atelier"
      ],
      "原厂银灰": [
        "OEM Silver",
        "純正シルバー",
        "순정 실버",
        "Plata OEM",
        "Argent OEM"
      ],
      "法拉利红": [
        "Corsa Red",
        "コルサレッド",
        "코르사 레드",
        "Rojo Corsa",
        "Rouge Corsa"
      ],
      "香蕉电黄": [
        "Banana Volt",
        "バナナボルト黄",
        "바나나 볼트 옐로우",
        "Amarillo Volt",
        "Jaune Volt"
      ],
      "海湾粉蓝": [
        "Gulf Blue",
        "ガルフブルー",
        "걸프 블루",
        "Azul Gulf",
        "Bleu Gulf"
      ],
      "英国赛车绿": [
        "Racing Green",
        "レーシンググリーン",
        "레이싱 그린",
        "Verde Racing",
        "Vert Racing"
      ],
      "锻造碳纤维": [
        "Forged Carbon",
        "フォージドカーボン",
        "포지드 카본",
        "Carbono Forjado",
        "Carbone Forgé"
      ],
      "原厂暗枪灰": [
        "OEM Gunmetal",
        "純正ガンメタ",
        "순정 건메탈",
        "Gris Gunmetal",
        "Gris Anthracite"
      ],
      "冠军香槟金": [
        "Champagne Gold",
        "シャンパンゴールド",
        "샴페인 골드",
        "Oro Champán",
        "Or Champagne"
      ],
      "亮白拉力": [
        "Rally White",
        "ラリーホワイト",
        "랠리 화이트",
        "Blanco Rally",
        "Blanc Rallye"
      ],
      "熔岩橙": [
        "Lava Orange",
        "ラヴァオレンジ",
        "라바 오렌지",
        "Naranja Lava",
        "Orange Lave"
      ],
      "原厂深青玻": [
        "OEM Teal Tint",
        "純正ダークティール",
        "순정 딥 틸 글라스",
        "Tinte Teal OEM",
        "Teinte Sarcelle"
      ],
      "琥珀金镀膜": [
        "Amber Visor",
        "アンバーゴールド",
        "앰버 골드 코팅",
        "Visor Ámbar",
        "Visière Ambre"
      ],
      "电光紫幻彩": [
        "Violet Iridescent",
        "偏光バイオレット",
        "일렉트릭 바이올렛",
        "Violeta Iridiscente",
        "Violet Irisé"
      ],
      "深邃黑武士": [
        "Stealth Black",
        "ステルスブラック",
        "스텔스 블랙",
        "Negro Sigilo",
        "Noir Furtif"
      ],
      "原厂暖橘灯": [
        "OEM Warm Amber",
        "純正ウォームアンバー",
        "순정 웜 앰버",
        "Ámbar Cálido OEM",
        "Ambre Chaud OEM"
      ],
      "赛博冰青": [
        "Cyber Cyan",
        "サイバーシアン",
        "사이버 시안",
        "Cian Ciber",
        "Cyan Cyber"
      ],
      "香蕉亮黄": [
        "Banana Bright",
        "バナナブライト黄",
        "바나나 브라이트",
        "Amarillo Banana",
        "Jaune Banane"
      ],
      "洋红霓虹": [
        "Magenta Neon",
        "マゼンタネオン",
        "마젠타 네온",
        "Neón Magenta",
        "Néon Magenta"
      ],
      "原厂陶土岩": [
        "OEM Terracotta",
        "純正テラコッタ",
        "순정 테라코타",
        "Terracota OEM",
        "Terre Cuite OEM"
      ],
      "冷冽水泥": [
        "Raw Concrete",
        "打ち放しコンクリ",
        "생 콘크리트",
        "Hormigón Crudo",
        "Béton Brut"
      ],
      "深空展台黑": [
        "Obsidian Plinth",
        "黒曜ショーケース",
        "옵시디언 플린스",
        "Podio Obsidiana",
        "Socle Obsidienne"
      ],
      "浅暖米岩": [
        "Warm Limestone",
        "ウォーム石灰岩",
        "웜 라임스톤",
        "Caliza Cálida",
        "Calcaire Chaud"
      ]
    },
    "patterns": [
      [
        "^🎯 语义命中 \\[(.+?)\\] · 点击选中并切换下方材质$",
        [
          "🎯 Hit [$1] · Click to select & swap material below",
          "🎯 選択候補 [$1] · クリックして下の素材を変更",
          "🎯 픽업 [$1] · 클릭해 아래 재질로 교체",
          "🎯 Zona [$1] · Clic para elegir y cambiar acabado",
          "🎯 Cible [$1] · Cliquer pour choisir et texturer"
        ]
      ]
    ]
  },
  "15-teapot-infinite-zoom": {
    "exact": {
      "镜廊回响 · Bravo Banana #15": [
        "Hall of Infinite Echoes · Bravo Banana #15",
        "鏡廊の残響 · Bravo Banana #15",
        "경랑의 메아리 · Bravo Banana #15",
        "Galería de Ecos Infinitos · Bravo Banana #15",
        "Galerie aux Échos Infinis · Bravo Banana #15"
      ],
      "白昼 ⇄ 暮蓝同构回廊": [
        "Day ⇄ Twilight Isomorphic Corridor",
        "昼光 ⇄ 暮藍 同構無限回廊",
        "주간 ⇄ 황혼 동형 무한 회랑",
        "Corredor Isomorfo Día ⇄ Crepúsculo",
        "Couloir Isomorphe Jour ⇄ Crépuscule"
      ],
      "正在加载 2400×1350 镂空 RGBA 建筑门廊…": [
        "Loading 2400×1350 hollow RGBA architectural portals…",
        "2400×1350 くり抜き RGBA 建築ポータル読込中…",
        "2400×1350 중공 RGBA 건축 포털 불러오는 중…",
        "Cargando portales arquitectónicos RGBA 2400×1350…",
        "Chargement des portails architecturaux RGBA 2400×1350…"
      ],
      "镜廊回响控制栏": [
        "Infinite Echo Controls",
        "鏡廊の残響コントロール",
        "경랑 제어 막대",
        "Controles de Ecos Infinitos",
        "Contrôles Galerie Infinie"
      ],
      "🌗 昼夜同构穿越": [
        "🌗 Day/Twilight Loop",
        "🌗 昼夜同構トラバース",
        "🌗 주야 동형 순환",
        "🌗 Bucle Día/Crepúsculo",
        "🌗 Boucle Jour/Crépuscule"
      ],
      "☀️ 纯白昼单图": [
        "☀️ Daylight Only",
        "☀️ 白昼単態",
        "☀️ 주간 단일 상태",
        "☀️ Solo Día",
        "☀️ Jour Uniquement"
      ],
      "🌙 纯暮蓝单图": [
        "🌙 Twilight Only",
        "🌙 暮藍単態",
        "🌙 황혼 단일 상태",
        "🌙 Solo Crepúsculo",
        "🌙 Crépuscule Seul"
      ],
      "⏸ 自动巡航": [
        "⏸ Auto Cruise",
        "⏸ 自動巡航",
        "⏸ 자동 순항",
        "⏸ Crucero Auto",
        "⏸ Croisière Auto"
      ],
      "▶ 自动巡航": [
        "▶ Auto Cruise",
        "▶ 自動巡航",
        "▶ 자동 순항",
        "▶ Crucero Auto",
        "▶ Croisière Auto"
      ],
      "⟲ 反向穿越": [
        "⟲ Reverse",
        "⟲ 逆方向へ",
        "⟲ 역방향 진행",
        "⟲ Invertir",
        "⟲ Inverser"
      ],
      "⟲ 正在后退": [
        "⟲ Reversing",
        "⟲ 後退中",
        "⟲ 후진 중",
        "⟲ Retrocediendo",
        "⟲ Recul en Cours"
      ],
      "速度": [
        "Speed",
        "速度",
        "속도",
        "Velocidad",
        "Vitesse"
      ],
      "调节穿越速度": [
        "Adjust cruise speed",
        "移動速度を調整",
        "순항 속도 조절",
        "Ajustar velocidad",
        "Régler la vitesse"
      ],
      "暮蓝夜展厅 → 白昼天光厅": [
        "Twilight Hall → Daylight Atrium",
        "暮藍ホール → 白昼天光室",
        "황혼 홀 → 주간 천광실",
        "Sala Crepuscular → Atrio Diurno",
        "Salle Crépusculaire → Atrium Diurne"
      ],
      "白昼天光厅 → 暮蓝夜展厅": [
        "Daylight Atrium → Twilight Hall",
        "白昼天光室 → 暮藍ホール",
        "주간 천광실 → 황혼 홀",
        "Atrio Diurno → Sala Crepuscular",
        "Atrium Diurne → Salle Crépusculaire"
      ],
      "纯白昼单图自相似回廊": [
        "Daylight Self-Similar Corridor",
        "白昼 自己相似回廊",
        "주간 자기유사 회랑",
        "Corredor Autosemejante Diurno",
        "Couloir Auto-Similaire Diurne"
      ],
      "纯暮蓝单图自相似回廊": [
        "Twilight Self-Similar Corridor",
        "暮藍 自己相似回廊",
        "황혼 자기유사 회랑",
        "Corredor Autosemejante Nocturno",
        "Couloir Auto-Similaire Nocturne"
      ]
    },
    "patterns": [
      [
        "^第\\s*(\\d+)\\s*层$",
        [
          "Layer $1",
          "第 $1 層",
          "제 $1 층",
          "Capa $1",
          "Strate $1"
        ]
      ]
    ]
  },
  "06-pop-up-origami-book": {
    "exact": {
      "江南折桂 · 立体绘本 — 折痕铰链 3D 立体折纸书": [
        "Cranes Over Jiangnan — Crease-Hinge 3D Pop-Up Book",
        "江南折桂 · 飛び出す絵本 — 折り目ヒンジ 3D 仕掛け絵本",
        "강남절계 · 입체 그림책 — 접힘 힌지 3D 팝업북",
        "Grullas en Jiangnan — Libro Pop-Up 3D",
        "Grues du Jiangnan — Livre Pop-Up 3D"
      ],
      "江南折桂 · 立体绘本": [
        "Cranes Over Jiangnan · Pop-Up Book",
        "江南折桂 · 飛び出す絵本",
        "강남절계 · 입체 그림책",
        "Grullas en Jiangnan · Pop-Up",
        "Grues du Jiangnan · Pop-Up"
      ],
      "折": [
        "06",
        "折",
        "절",
        "06",
        "06"
      ],
      "宣纸手工立体绘本 · 陆": [
        "Handmade Washi Pop-Up Book · #06",
        "手漉き和紙仕掛け絵本 · 陸",
        "수제 한지 입체 그림책 · 육",
        "Libro Artesanal Pop-Up · #06",
        "Livre Pop-Up Artisanal · #06"
      ],
      "开合": [
        "OPEN",
        "開閉",
        "개폐",
        "ABRIR",
        "OUVRIR"
      ],
      "江南折桂": [
        "Jiangnan",
        "江南折桂",
        "강남절계",
        "Jiangnan",
        "Jiangnan"
      ],
      "· 竖起": [
        "· POP-UP",
        "· 立上",
        "· 입체",
        "· POP-UP",
        "· POP-UP"
      ],
      "合拢 0°": [
        "Closed 0°",
        "閉 0°",
        "닫힘 0°",
        "Cerrado 0°",
        "Fermé 0°"
      ],
      "半启 95°": [
        "Half 95°",
        "半開 95°",
        "반개 95°",
        "Medio 95°",
        "Mi-ouvert 95°"
      ],
      "全展 180°": [
        "Open 180°",
        "全開 180°",
        "전개 180°",
        "Abierto 180°",
        "Ouvert 180°"
      ],
      "书页开合角度": [
        "Page fold angle",
        "ページの開き角度",
        "책장 펼침 각도",
        "Ángulo de apertura",
        "Angle d'ouverture"
      ],
      "音效": [
        "Audio",
        "効果音",
        "효과음",
        "Audio",
        "Audio"
      ],
      "切换折纸音效": [
        "Toggle paper fold sound",
        "紙折り効果音を切替",
        "종이 접힘 효과음 켜기/끄기",
        "Activar sonido de papel",
        "Son du pliage papier"
      ],
      "纸影": [
        "Shadow",
        "紙影",
        "종이 그림자",
        "Sombra",
        "Ombre"
      ],
      "切换纸雕投影": [
        "Toggle cast paper shadow",
        "切り絵投影を切替",
        "종이 그림자 투영 전환",
        "Alternar sombra proyectada",
        "Ombres portées papier"
      ],
      "左右拖拽书页 · 滚轮翻折开合 · 悬停轻晃视角": [
        "Drag pages left/right · Scroll to fold · Hover to tilt view",
        "左右ドラッグで開閉 · ホイールで折り畳み · ホバーで視点傾き",
        "좌우 드래그 · 휠로 책장 여닫기 · 호버로 시점 기울기",
        "Arrastra a los lados · Rueda para plegar · Pasa para inclinar",
        "Glissez latéralement · Molette pour plier · Survol pour incliner"
      ],
      "远山左翼": [
        "Mountains Left Wing",
        "遠山 左翼",
        "먼 산 좌측 날개",
        "Montañas Ala Izq.",
        "Montagnes Aile G."
      ],
      "远山右翼": [
        "Mountains Right Wing",
        "遠山 右翼",
        "먼 산 우측 날개",
        "Montañas Ala Der.",
        "Montagnes Aile D."
      ],
      "拱桥左翼": [
        "Arch Bridge Left Wing",
        "太鼓橋 左翼",
        "아치교 좌측 날개",
        "Puente Ala Izq.",
        "Pont Aile G."
      ],
      "拱桥右翼": [
        "Arch Bridge Right Wing",
        "太鼓橋 右翼",
        "아치교 우측 날개",
        "Puente Ala Der.",
        "Pont Aile D."
      ],
      "红亭左翼": [
        "Pavilion Left Wing",
        "朱楼閣 左翼",
        "붉은 누각 좌측 날개",
        "Pabellón Ala Izq.",
        "Pavillon Aile G."
      ],
      "红亭右翼": [
        "Pavilion Right Wing",
        "朱楼閣 右翼",
        "붉은 누각 우측 날개",
        "Pabellón Ala Der.",
        "Pavillon Aile D."
      ],
      "仙鹤左翼": [
        "Cranes Left Wing",
        "仙鶴 左翼",
        "학 좌측 날개",
        "Grullas Ala Izq.",
        "Grues Aile G."
      ],
      "仙鹤右翼": [
        "Cranes Right Wing",
        "仙鶴 右翼",
        "학 우측 날개",
        "Grullas Ala Der.",
        "Grues Aile D."
      ]
    }
  },
  "05-living-svg-jazz-poster": {
    "exact": {
      "午夜蓝调 · 活体矢量海报 — Bravo Banana #05": [
        "Midnight Blue · Living Vector Poster — Bravo Banana #05",
        "ミッドナイト・ブルー · 生きているSVGポスター — Bravo Banana #05",
        "미드나이트 블루 · 살아있는 벡터 포스터 — Bravo Banana #05",
        "Midnight Blue · Póster Vectorial Vivo — Bravo Banana #05",
        "Midnight Blue · Affiche Vectorielle Vivante — Bravo Banana #05"
      ],
      "展开或收起工坊编排面板": [
        "Toggle print workshop drawer",
        "工房パネルを開閉",
        "공방 편집 패널 토글",
        "Alternar panel de taller",
        "Ouvrir/fermer l'atelier"
      ],
      "工坊面板": [
        "Workshop",
        "工房パネル",
        "공방 패널",
        "Taller",
        "Atelier"
      ],
      "海报工坊控制面板": [
        "Poster Workshop Controls",
        "ポスター工房コントロール",
        "포스터 공방 제어 패널",
        "Controles del Taller",
        "Panneau d'Atelier"
      ],
      "丝网套色与活字编排": [
        "Screenprint & Live Typography",
        "シルクスクリーン分版 ＆ 活字組版",
        "실크스크린 별색 & 활자 편집",
        "Serigrafía y Tipografía Viva",
        "Sérigraphie & Typo Live"
      ],
      "收起": [
        "Hide",
        "閉じる",
        "접기",
        "Ocultar",
        "Masquer"
      ],
      "收起面板": [
        "Collapse panel",
        "パネルを閉じる",
        "패널 접기",
        "Cerrar panel",
        "Replier le panneau"
      ],
      "五层分色胶片 · Click to Toggle": [
        "5 Color Plates · Click to Toggle",
        "5層分版フィルム · クリックで切替",
        "5도 분판 필름 · 클릭해 전환",
        "5 Fotolitos · Clic para Alternar",
        "5 Films Couleur · Cliquer"
      ],
      "01 · 瑞士套准网格": [
        "01 · Swiss Registration Grid",
        "01 · スイス見当グリッド",
        "01 · 스위스 레지스트레이션 그리드",
        "01 · Retícula Suiza",
        "01 · Grille Suisse"
      ],
      "02 · 黑胶唱片与谐波": [
        "02 · Vinyl & Soundwaves",
        "02 · レコード＆調和音波",
        "02 · 바이닐과 배음 파형",
        "02 · Vinilo y Ondas",
        "02 · Vinyle & Ondes"
      ],
      "03 · 黄铜萨克斯与小号": [
        "03 · Brass Sax & Trumpet",
        "03 · ブラスサックス＆トランペット",
        "03 · 브라스 색소폰과 트럼펫",
        "03 · Saxo y Trompeta",
        "03 · Saxo & Trompette"
      ],
      "04 · 原子星芒与琴键": [
        "04 · Starburst & Keys",
        "04 · アトミック星芒＆鍵盤",
        "04 · 스타버스트와 건반",
        "04 · Estrella y Teclas",
        "04 · Étoile & Touches"
      ],
      "05 · Reid Miles 活字": [
        "05 · Reid Miles Typography",
        "05 · Reid Miles 風活字",
        "05 · Reid Miles 활자",
        "05 · Tipografía Reid Miles",
        "05 · Typo Reid Miles"
      ],
      "丝网套色方案 · Colorways": [
        "Screenprint Colorways",
        "シルクスクリーン配色 · Colorways",
        "실크스크린 배색 · Colorways",
        "Paletas de Serigrafía",
        "Coloris Sérigraphie"
      ],
      "Blue Note 钴蓝": [
        "Blue Note Cobalt",
        "Blue Note コバルト",
        "Blue Note 코발트",
        "Cobalto Blue Note",
        "Cobalt Blue Note"
      ],
      "Swiss 朱红": [
        "Swiss Vermilion",
        "Swiss バーミリオン",
        "Swiss 버밀리온",
        "Bermellón Suizo",
        "Vermillon Suisse"
      ],
      "Bauhaus 琥珀": [
        "Bauhaus Amber",
        "Bauhaus アンバー",
        "Bauhaus 앰버",
        "Ámbar Bauhaus",
        "Ambre Bauhaus"
      ],
      "实时活字篡改 · Live SVG Text": [
        "Live Editable SVG Type",
        "ライブ活字編集 · Live SVG Text",
        "실시간 활자 수정 · Live SVG Text",
        "Texto SVG Editable en Vivo",
        "Typo SVG Éditable en Direct"
      ],
      "主标题 Line 1": [
        "Headline Line 1",
        "見出し Line 1",
        "메인 제목 Line 1",
        "Titular Línea 1",
        "Titre Ligne 1"
      ],
      "主标题 Line 2": [
        "Headline Line 2",
        "見出し Line 2",
        "메인 제목 Line 2",
        "Titular Línea 2",
        "Titre Ligne 2"
      ],
      "城市与场馆": [
        "City & Venue",
        "都市・会場",
        "도시 및 공연장",
        "Ciudad y Sala",
        "Ville & Salle"
      ],
      "演出时间": [
        "Showtime",
        "開演日時",
        "공연 일시",
        "Fecha y Hora",
        "Date & Heure"
      ],
      "落墨时间轴与音频控制": [
        "Ink Timeline & Audio Controls",
        "運筆タイムライン ＆ 音響操作",
        "드로잉 타임라인 & 오디오 제어",
        "Línea de Tinta y Audio",
        "Chronologie d'Encrage & Audio"
      ],
      "落墨生长": [
        "Ink Draw",
        "運筆成長",
        "드로잉 진행",
        "Trazado",
        "Encrage"
      ],
      "SVG 落墨生长进度": [
        "SVG ink-draw progress",
        "SVG 運筆成長進捗",
        "SVG 드로잉 진행도",
        "Progreso de trazo SVG",
        "Progression du tracé SVG"
      ],
      "重绘落墨": [
        "Replay Ink",
        "描き直し",
        "다시 그리기",
        "Reproducir",
        "Rejouer"
      ],
      "重新播放全矢量描线落墨动画": [
        "Replay full vector stroke-draw animation",
        "全ベクター線画アニメーションを再再生",
        "전체 벡터 드로잉 애니메이션 재생",
        "Repetir animación vectorial",
        "Rejouer l'animation vectorielle"
      ],
      "演奏爵士律动": [
        "Play Jazz Groove",
        "ジャズ演奏を再生",
        "재즈 그루브 연주",
        "Tocar Jazz",
        "Jouer le Jazz"
      ],
      "暂停爵士律动": [
        "Pause Jazz Groove",
        "ジャズ演奏を一時停止",
        "재즈 그루브 일시정지",
        "Pausar Jazz",
        "Pause Jazz"
      ],
      "开启或暂停 WebAudio 爵士四重奏": [
        "Play or pause WebAudio jazz quartet",
        "WebAudio ジャズ四重奏を再生／停止",
        "WebAudio 재즈 4중주 재생/정지",
        "Reproducir o pausar cuarteto WebAudio",
        "Lire/pauser le quartet WebAudio"
      ]
    }
  },
  "14-lantern-night-relight": {
    "exact": {
      "提灯夜游 · 青石巷 | Night Lantern Relighting": [
        "Night Lantern · Bluestone Alley | 3D Relighting",
        "提灯夜行 · 青石の路地 | Night Lantern Relighting",
        "제등 야행 · 청석 골목 | Night Lantern Relighting",
        "Farol Nocturno · Callejón Azul | Reiluminación 3D",
        "Lanterne Nocturne · Ruelle Bleue | Rééclairage 3D"
      ],
      "正在加载青石巷通道贴图 · DEPTH + NORMAL": [
        "Loading alley channel maps · DEPTH + NORMAL",
        "青石路地のチャンネルマップ読込中 · DEPTH + NORMAL",
        "청석 골목 채널 맵 로딩 중 · DEPTH + NORMAL",
        "Cargando mapas del callejón · DEPTH + NORMAL",
        "Chargement des cartes · DEPTH + NORMAL"
      ],
      "当前浏览器不支持 WebGL2": [
        "WebGL2 is not supported in this browser",
        "このブラウザは WebGL2 に対応していません",
        "현재 브라우저는 WebGL2를 지원하지 않습니다",
        "Este navegador no soporta WebGL2",
        "Ce navigateur ne supporte pas WebGL2"
      ],
      "贴图加载失败，请检查 assets 目录": [
        "Failed to load textures; check assets directory",
        "テクスチャ読込失敗：assets フォルダを確認してください",
        "텍스처 로드 실패: assets 폴더를 확인하세요",
        "Error al cargar texturas; revisa assets",
        "Échec de chargement des textures ; vérifiez assets"
      ],
      "提灯夜游": [
        "Lantern Walk",
        "提灯夜行",
        "제등 야행",
        "Farol Nocturno",
        "Lanterne Nocturne"
      ],
      "光影预设与通道检视": [
        "Lighting Presets & Channel Inspector",
        "光影プリセット ＆ チャンネル検証",
        "조명 프리셋 & 채널 검사",
        "Ajustes de Luz y Canales",
        "Préréglages Lumière & Canaux"
      ],
      "完整打光": [
        "Full Relit",
        "フル照明",
        "전체 조명",
        "Luz Completa",
        "Éclairage Complet"
      ],
      "暖纸灯 2400K": [
        "Warm 2400K",
        "暖色灯 2400K",
        "따뜻한 등불 2400K",
        "Cálido 2400K",
        "Chaud 2400K"
      ],
      "冷月光 6500K": [
        "Moon 6500K",
        "冷月光 6500K",
        "차가운 달빛 6500K",
        "Luna 6500K",
        "Lune 6500K"
      ],
      "双灯巡游": [
        "Dual Patrol",
        "双灯巡回",
        "쌍등 순회",
        "Doble Farol",
        "Double Lanterne"
      ],
      "深度通道": [
        "Depth Z",
        "深度チャンネル",
        "깊이 채널",
        "Canal Depth",
        "Canal Profondeur"
      ],
      "法线通道": [
        "Normal XYZ",
        "法線チャンネル",
        "노멀 채널",
        "Canal Normal",
        "Canal Normales"
      ],
      "滚轮或拖动调节提灯前后景深 Z": [
        "Scroll or drag to adjust lantern Z depth",
        "ホイールまたはドラッグで提灯の奥行き Z を調整",
        "휠 또는 드래그로 등불 Z 깊이 조절",
        "Rueda o arrastra para ajustar profundidad Z",
        "Molette/glisser pour régler la profondeur Z"
      ],
      "移动提灯": [
        "Move Lantern",
        "提灯を移動",
        "등불 이동",
        "Mover Farol",
        "Déplacer Lanterne"
      ],
      "调景深": [
        "Z-Depth",
        "奥行き Z",
        "Z 깊이",
        "Profundidad Z",
        "Profondeur Z"
      ],
      "滚轮": [
        "Scroll",
        "ホイール",
        "스크롤",
        "Rueda",
        "Molette"
      ],
      "切光效": [
        "Cycle Light",
        "光効果切替",
        "조명 전환",
        "Cambiar Luz",
        "Changer Lumière"
      ],
      "· 景深": [
        "· DEPTH",
        "· 深度",
        "· 깊이",
        "· PROF.",
        "· PROF."
      ]
    },
    "patterns": [
      [
        "^近景\\s+([0-9.]+)$",
        [
          "Near $1",
          "近景 $1",
          "근경 $1",
          "Cerca $1",
          "Proche $1"
        ]
      ],
      [
        "^穿拱门\\s+([0-9.]+)$",
        [
          "Arch $1",
          "門下 $1",
          "아치문 $1",
          "Arco $1",
          "Arche $1"
        ]
      ],
      [
        "^深巷\\s+([0-9.]+)$",
        [
          "Deep $1",
          "奥路地 $1",
          "깊은 골목 $1",
          "Fondo $1",
          "Fond $1"
        ]
      ]
    ]
  },
  "09-vinyl-curio-physics-desk": {
    "exact": {
      "午夜黑胶奇物桌 · Walnut Vinyl & Curio Desk": [
        "Midnight Vinyl & Curio Desk",
        "真夜中のアナログレコード卓",
        "자정의 바이닐 골동품 데스크",
        "Mesa Nocturna de Vinilos y Curiosidades",
        "Bureau Nocturne Vinyles & Curiosités"
      ],
      "午夜黑胶奇物桌": [
        "Walnut Vinyl & Curio Desk",
        "真夜中のアナログレコード卓",
        "자정의 바이닐 골동품 데스크",
        "Mesa Nocturna de Vinilos",
        "Bureau Vinyles & Curiosités"
      ],
      "抓抛碰撞 · 放盘听曲 · 搓盘划碟": [
        "Toss & Collide · Spin LP · Live Scratch",
        "掴んで投げる · 盤を載せて再生 · スクラッチ",
        "잡아 던지기 · 음반 감상 · 스크래치 연주",
        "Lanza y Choca · Reproduce · Haz Scratch",
        "Saisir & Lancer · Jouer · Scratcher"
      ],
      "点击桌面激活黑胶音轨": [
        "Click desk to unlock turntable audio",
        "卓上をクリックして音源を有効化",
        "책상을 클릭해 오디오 활성화",
        "Clic en la mesa para activar audio",
        "Cliquez pour activer le son"
      ],
      "切换 33⅓ / 45 RPM": [
        "Toggle 33⅓ / 45 RPM",
        "33⅓ / 45 RPM 切替",
        "33⅓ / 45 RPM 전환",
        "Alternar 33⅓ / 45 RPM",
        "Basculer 33⅓ / 45 RPM"
      ],
      "抬起或落下黄铜唱臂": [
        "Lift or drop brass tonearm",
        "真鍮トーンアームを上げ下げ",
        "황동 톤암 올리기/내리기",
        "Subir o bajar brazo de latón",
        "Lever/baisser le bras en laiton"
      ],
      "唱臂 · 落针": [
        "Tonearm · Down",
        "アーム · 針降下",
        "톤암 · 바늘 내림",
        "Brazo · Abajo",
        "Bras · Posé"
      ],
      "唱臂 · 抬起": [
        "Tonearm · Up",
        "アーム · 上げ",
        "톤암 · 들어올림",
        "Brazo · Arriba",
        "Bras · Levé"
      ],
      "整理桌面": [
        "Tidy Desk",
        "机を片付ける",
        "책상 정리",
        "Ordenar Mesa",
        "Ranger Bureau"
      ],
      "随机抛洒": [
        "Scatter",
        "ランダム散布",
        "무작위 흩뿌리기",
        "Esparcir",
        "Disperser"
      ],
      "🔊 声音": [
        "🔊 Sound",
        "🔊 音声",
        "🔊 소리",
        "🔊 Sonido",
        "🔊 Son"
      ],
      "🔇 静音": [
        "🔇 Muted",
        "🔇 消音",
        "🔇 음소거",
        "🔇 Silencio",
        "🔇 Muet"
      ],
      "黄铜航海罗盘": [
        "Brass Compass",
        "真鍮航海コンパス",
        "황동 항해 나침반",
        "Brújula de Latón",
        "Boussole en Laiton"
      ],
      "烟熏琥珀磁带": [
        "Amber Cassette",
        "琥珀カセットテープ",
        "호박색 카세트테이프",
        "Casete Ámbar",
        "Cassette Ambrée"
      ],
      "黑陶浓缩咖啡": [
        "Espresso Cup",
        "黒陶エスプレッソ",
        "흑도 에스프레소",
        "Taza Espresso",
        "Tasse Espresso"
      ],
      "转盘空置 ·": [
        "Platter empty ·",
        "ターンテーブル空 ·",
        "턴테이블 비어 있음 ·",
        "Plato vacío ·",
        "Plateau vide ·"
      ],
      "拖入黑胶唱片开播": [
        "Drop an LP onto the spindle",
        "LPレコードを載せて再生",
        "바이닐 음반을 올려 재생하세요",
        "Coloca un vinilo en el eje",
        "Posez un vinyle sur l'axe"
      ],
      "抓抛黑胶与桌面奇物，拖上转盘自动落针发声": [
        "Grab & toss vinyls or curios; drop an LP on the platter to spin",
        "レコードや小物を掴んで投げ、プラッターに載せると自動で針が降ります",
        "바이닐과 소품을 잡아 던지고 턴테이블에 올리면 자동으로 바늘이 내려갑니다",
        "Lanza vinilos y objetos; pon un LP en el plato para reproducir",
        "Saisissez disques et curiosités ; posez un 33 tours sur le plateau"
      ]
    },
    "patterns": [
      [
        "^已装入 (.+?) · 按住唱片左右摩擦可搓盘，拖出转盘可取下$",
        [
          "Loaded $1 · Scrub LP to scratch, drag off platter to remove",
          "$1 をセット · 盤面を左右に擦ってスクラッチ、引き出すと取外し",
          "$1 장착됨 · 음반을 좌우로 문질러 스크래치, 밖으로 드래그해 분리",
          "Cargado $1 · Frota para scratch o arrastra fuera para quitar",
          "Chargé $1 · Frottez pour scratcher ou tirez hors du plateau"
        ]
      ],
      [
        "^已架臂 · (.+?) 旋转待命$",
        [
          "Armed · $1 standing by",
          "待機中 · $1 回転スタンバイ",
          "대기 중 · $1 회전 준비",
          "Listo · $1 en espera",
          "Armé · $1 prêt"
        ]
      ],
      [
        "^已架臂 ·$",
        [
          "Armed ·",
          "待機中 ·",
          "대기 중 ·",
          "Listo ·",
          "Armé ·"
        ]
      ],
      [
        "^旋转待命$",
        [
          "standing by",
          "回転スタンバイ",
          "회전 대기",
          "en espera",
          "prêt"
        ]
      ],
      [
        "^旋转中 (.+?) · 点击任意处解锁音频$",
        [
          "Spinning $1 · Click anywhere to unlock audio",
          "再生待機 $1 · どこかをクリックで音声解除",
          "회전 중 $1 · 아무 곳이나 클릭해 오디오 잠금 해제",
          "Girando $1 · Clic en cualquier lugar para audio",
          "En rotation $1 · Cliquez pour déverrouiller le son"
        ]
      ],
      [
        "^旋转中$",
        [
          "Spinning",
          "回転中",
          "회전 중",
          "Girando",
          "En rotation"
        ]
      ],
      [
        "^· 点击任意处解锁音频$",
        [
          "· Click anywhere to unlock audio",
          "· どこかをクリックで音声解除",
          "· 아무 곳이나 클릭해 오디오 잠금 해제",
          "· Clic para activar audio",
          "· Cliquez pour activer le son"
        ]
      ]
    ]
  },
  "13-watertown-isometric-builder": {
    "exact": {
      "水院叠叠乐 · 30° 等轴测江南微缩沙盘": [
        "Pocket Canal Courtyard · 30° Isometric Diorama Builder",
        "水郷中庭・重ね遊び · 30° アイソメ江南ジオラマ",
        "수향 정원 블록 쌓기 · 30° 아이소메트릭 디오라마",
        "Patio Fluvial Isométrico · Constructor a 30°",
        "Cour d'Eau Isométrique · Éditeur 30°"
      ],
      "水院": [
        "WT",
        "水院",
        "수향",
        "WT",
        "WT"
      ],
      "水院叠叠乐": [
        "Pocket Canal Courtyard",
        "水郷中庭・重ね遊び",
        "수향 정원 블록 쌓기",
        "Patio Fluvial Isométrico",
        "Cour d'Eau Isométrique"
      ],
      "30° 锁机位等轴测 · 左键落子 / 右键拆移": [
        "30° Locked Isometric · Left-Click Place / Right-Click Erase",
        "30° カメラ固定アイソメ · 左クリック配置 / 右クリック撤去",
        "30° 고정 아이소메트릭 · 좌클릭 배치 / 우클릭 삭제",
        "Isométrico Fijo 30° · Clic Izq. Colocar / Der. Borrar",
        "Isométrique 30° Verrouillé · Clic G. Poser / D. Retirer"
      ],
      "天光时段": [
        "Atmosphere Mood",
        "空光・時間帯",
        "하늘빛 시간대",
        "Atmósfera",
        "Ambiance"
      ],
      "晴昼": [
        "Day",
        "晴昼",
        "맑은 낮",
        "Día",
        "Jour"
      ],
      "晴昼天光 (Space)": [
        "Daylight (Space)",
        "晴昼の天光 (Space)",
        "맑은 낮 햇살 (Space)",
        "Luz de Día (Space)",
        "Plein Jour (Space)"
      ],
      "暮金": [
        "Dusk",
        "暮色",
        "황혼",
        "Ocaso",
        "Crépuscule"
      ],
      "暮金余晖 (Space)": [
        "Golden Dusk (Space)",
        "黄金の夕暮れ (Space)",
        "황금빛 노을 (Space)",
        "Ocaso Dorado (Space)",
        "Crépuscule Doré (Space)"
      ],
      "烟雨": [
        "Rain",
        "煙雨",
        "안개비",
        "Lluvia",
        "Pluie"
      ],
      "江南烟雨 (Space)": [
        "Misty Rain (Space)",
        "江南の煙雨 (Space)",
        "강남 안개비 (Space)",
        "Lluvia Brumosa (Space)",
        "Bruine Fine (Space)"
      ],
      "瓷音开关": [
        "Toggle ceramic chimes",
        "磁器チャイム音切替",
        "자기음 효과음 켜기/끄기",
        "Timbres de cerámica",
        "Carillons céramique"
      ],
      "快捷键 1-6 选块 · R 转向 · E 拆移 · Space 换天光": [
        "Keys 1–6 Pick · R Rotate · E Erase · Space Mood",
        "1–6 選択 · R 回転 · E 撤去 · Space 空光切替",
        "1–6 선택 · R 회전 · E 지우개 · Space 조명 전환",
        "Teclas 1–6 Elegir · R Girar · E Borrar · Space Luz",
        "Touches 1–6 Choisir · R Pivoter · E Effacer · Space Ambiance"
      ],
      "转向编辑": [
        "Rotate 90°",
        "90° 回転",
        "90° 회전",
        "Girar 90°",
        "Pivoter 90°"
      ],
      "↻ 点击转 90°": [
        "↻ Click Rotate 90°",
        "↻ クリックで 90° 回転",
        "↻ 클릭해 90° 회전",
        "↻ Clic para Girar 90°",
        "↻ Cliquer : Pivoter 90°"
      ],
      "烟雨双桥": [
        "Twin Bridges",
        "煙雨の双橋",
        "안개비 쌍교",
        "Puentes Gemelos",
        "Ponts Jumeaux"
      ],
      "水巷宝塔": [
        "Canal Pagoda",
        "水路と宝塔",
        "수로와 보탑",
        "Pagoda del Canal",
        "Pagode du Canal"
      ],
      "随机造院": [
        "Randomize",
        "ランダム造園",
        "무작위 배치",
        "Aleatorio",
        "Aléatoire"
      ],
      "清空沙盘": [
        "Clear Grid",
        "盤面をクリア",
        "보드 비우기",
        "Limpiar Todo",
        "Tout Effacer"
      ],
      "江南造景构件": [
        "Isometric Courtyard Tiles",
        "江南ジオラマ・タイル",
        "강남 조경 타일",
        "Losetas del Patio",
        "Tuiles du Jardin"
      ],
      "青石水巷": [
        "Stone Canal",
        "青石の水路",
        "청석 물길",
        "Canal Piedra",
        "Canal Pierre"
      ],
      "石拱桥": [
        "Arch Bridge",
        "石造太鼓橋",
        "돌 아치교",
        "Puente Arco",
        "Pont en Arc"
      ],
      "乌篷码头": [
        "Boat Dock",
        "烏篷船着き場",
        "오봉선 나루",
        "Embarcadero",
        "Embarcadère"
      ],
      "临水茶亭": [
        "Tea Pavilion",
        "水辺の茶亭",
        "물가 차 정자",
        "Pabellón Té",
        "Pavillon Thé"
      ],
      "竹石月门": [
        "Bamboo Yard",
        "竹石月洞門",
        "대나무 월문",
        "Patio Bambú",
        "Cour Bambou"
      ],
      "天青古塔": [
        "Celadon Pagoda",
        "青磁の古塔",
        "청자 고탑",
        "Pagoda Azul",
        "Pagode Céladon"
      ],
      "拆移橡皮": [
        "Eraser",
        "撤去ツール",
        "지우개",
        "Borrador",
        "Gomme"
      ]
    },
    "patterns": [
      [
        "^(\\d+)\\s*/\\s*36\\s*块$",
        [
          "$1 / 36 Tiles",
          "$1 / 36 枚",
          "$1 / 36 타일",
          "$1 / 36 Losetas",
          "$1 / 36 Tuiles"
        ]
      ]
    ]
  },
  "11-misty-tea-parallax-scroll": {
    "exact": {
      "雾岭茶舍 · 5 幕 2.5D 景深视差叙事画卷": [
        "Misty Ridge Tea House · Five-Act 2.5D Parallax Handscroll",
        "霧嶺の茶寮 · 五幕構成 2.5D 視差絵巻",
        "안개 고개 다실 · 5막 2.5D 시차 산수 두루마리",
        "Casa de Té en la Bruma · Rollo 2.5D en Cinco Actos",
        "Pavillon de Thé dans la Brume · Rouleau 2.5D en Cinq Actes"
      ],
      "茶": [
        "T",
        "茶",
        "차",
        "T",
        "T"
      ],
      "青绿长卷展卷中…": [
        "Unrolling blue-green ink handscroll…",
        "青緑山水絵巻を展開中…",
        "청록산수 두루마리를 펼치는 중…",
        "Desenrollando paisaje en tinta azul-verde…",
        "Déroulement du lavis bleu-vert…"
      ],
      "雾": [
        "M",
        "霧",
        "무",
        "M",
        "M"
      ],
      "第一幕 · ACT I": [
        "ACT I · DAWN",
        "第一幕 · ACT I",
        "제1막 · ACT I",
        "ACTO I · ALBA",
        "ACTE I · AUBE"
      ],
      "初入云麓": [
        "Into Cloud-Veiled Foothills",
        "雲麓への入口",
        "구름 기슭으로",
        "Al Pie de la Niebla",
        "Au Pied des Nuages"
      ],
      "晨光破岫，千嶂入翠微": [
        "First light cleaves the misted crags, a thousand emerald peaks awake;",
        "朝陽が霧峰を裂き、千の山々が翠色に目覚める。",
        "새벽빛이 봉우리를 가르니 천 겹 산이 비취빛으로 열리고,",
        "La luz del alba hiende las crestas y despierta mil cumbres;",
        "L'aube fend les cimes brumeuses et éveille mille crêtes ;"
      ],
      "山气日夕佳，云起青绿间": [
        "Mountain airs breathe dusk and dawn as clouds drift over blue-green hills.",
        "山気は朝夕に澄み、雲は青緑の嶺をゆったりと渡る。",
        "산 기운 맑은 조석으로 푸른 산자락 사이 구름이 피어오르네.",
        "el aire serrano respira calma y la nube flota entre el azul y el verde.",
        "l'air des monts s'apaise tandis que glissent les nuées."
      ],
      "第二幕 · ACT II": [
        "ACT II · CASCADE",
        "第二幕 · ACT II",
        "제2막 · ACT II",
        "ACTO II · CASCADA",
        "ACTE II · CASCADE"
      ],
      "涧底听泉": [
        "Listening at the Gorge Cascade",
        "渓谷の滝を聴く",
        "계곡 물소리 듣기",
        "Escuchando la Cascada",
        "Écoute au Fond du Val"
      ],
      "素练悬崖落，空谷响清湍": [
        "A white silk ribbon plunges down the cliff; clear rapids echo through the gorge,",
        "白絹のごとき滝が断崖を落ち、清流の響きが谷に満ちる。",
        "흰 비단 같은 폭포가 절벽을 타고 떨어져 골짜기에 맑게 울리고,",
        "Un lienzo blanco cae del risco y el torrente resuena en el valle,",
        "Un ruban blanc tombe de la falaise, l'onde claire résonne,"
      ],
      "飞瀑穿云过，松风洗耳尘": [
        "As waterfall threads drifting clouds and pine winds wash away worldly dust.",
        "雲を貫く飛沫と松風は、耳に残る俗塵を洗い流す。",
        "구름을 뚫고 흐르는 물줄기와 솔바람이 세속의 티끌을 씻어주네.",
        "entre nubes rotas y viento de pinos que lava el ruido del mundo.",
        "perçant les nuages tandis que le vent des pins lave l'esprit."
      ],
      "第三幕 · ACT III": [
        "ACT III · PAVILION",
        "第三幕 · ACT III",
        "제3막 · ACT III",
        "ACTO III · PABELLÓN",
        "ACTE III · PAVILLON"
      ],
      "半山茶寮": [
        "Mid-Mountain Tea House",
        "中腹の茶寮",
        "산허리 다실",
        "Casa de Té Serrano",
        "Pavillon à Mi-Pente"
      ],
      "梯田叠翠色，石径绕云阶": [
        "Jade terraces climb in emerald tiers while stone steps wind through cloud-kissed stairs;",
        "幾重の茶畑が翠を積み上げ、石畳の小径は雲の階段を巡る。",
        "층층이 쌓인 푸른 차밭을 따라 돌길이 구름 계단을 휘감아 오르고,",
        "Las terrazas escalan en jade y el sendero de piedra ciñe las nubes;",
        "Les terrasses de jade s'étagent et le sentier épouse les marches de nuée ;"
      ],
      "竹炉初沸水，一盏待归人": [
        "Over the bamboo stove, spring water sings — one warm cup awaits the traveler's return.",
        "竹の炉に湯が沸き立ち、一碗の茶が帰る人を静かに待つ。",
        "대나무 화로에 물이 끓기 시작하니 한 잔 차가 돌아오는 이를 기다리네.",
        "hierve el agua en el hornillo de bambú; una taza espera al viajero.",
        "l'eau chante sur le foyer de bambou — une tasse attend le voyageur."
      ],
      "第四幕 · ACT IV": [
        "ACT IV · PINE WIND",
        "第四幕 · ACT IV",
        "제4막 · ACT IV",
        "ACTO IV · PINARES",
        "ACTE IV · PINÈDE"
      ],
      "松风煮茗": [
        "Steeping Tea in Pine Winds",
        "松風に茶を煮る",
        "솔바람 속 다도",
        "Infusión bajo los Pinos",
        "Thé sous le Vent des Pins"
      ],
      "苍松笼翠幄，清茗浮幽香": [
        "Ancient pines spread a jade canopy while delicate tea breathes quiet fragrance;",
        "蒼き松が翠の天蓋を広げ、清らかな茶湯から幽香が立ち昇る。",
        "푸른 소나무가 비취빛 그늘을 드리우고 맑은 차에서 그윽한 향이 피어나며,",
        "Pinos antiguos tejen un dosel verde y el té exhala su aroma sereno;",
        "Les vieux pins tendent un dais d'émeraude où monte l'arôme du thé ;"
      ],
      "坐看云舒卷，尘心自此忘": [
        "Seated here watching clouds unfurl and gather, every worldly care quietly dissolves.",
        "座して雲の去来を眺めれば、塵世の思いもいつしか消えてゆく。",
        "앉아 구름이 피고 지는 모습을 바라보니 속세의 시름이 절로 잊히네.",
        "sentado viendo las nubes abrirse y cerrarse, todo afán se disipa.",
        "à contempler les nuages qui se déploient, tout souci s'efface."
      ],
      "第五幕 · ACT V": [
        "ACT V · HOMING GEESE",
        "第五幕 · ACT V",
        "제5막 · ACT V",
        "ACTO V · MAR DE NUBES",
        "ACTE V · MER DE NUAGES"
      ],
      "云海归鸿": [
        "Sea of Clouds & Homing Geese",
        "雲海と帰雁",
        "구름 바다와 돌아가는 기러기",
        "Mar de Nubes y Ánsares",
        "Mer de Nuages & Oies Sauvages"
      ],
      "云海漫苍岭，孤鸿入杳冥": [
        "A sea of clouds brims over dark ridges; a lone wild goose vanishes into boundless sky,",
        "雲海は蒼き峰々を満たし、一羽の雁が遙かな空へと溶け入る。",
        "구름 바다가 푸른 산맥을 채우고 외로운 기러기 아득한 하늘로 날아드니,",
        "El mar de nuubes colma la sierra y un ánser solitario se pierde en el cielo;",
        "La mer de nuages déborde les crêtes, une oie sauvage fond dans l'infini ;"
      ],
      "山中无甲子，长卷意未穷": [
        "Here in the hills no calendar turns — the handscroll's spirit knows no end.",
        "山中に歳月の暦はなく、長巻の余韻は果てしなく続く。",
        "산중에는 세월의 달력조차 없으니 긴 화첩의 여운은 끝이 없구나.",
        "aquí en la montaña no corren los años y el rollo no conoce fin.",
        "dans la montagne le temps s'oublie et le rouleau demeure sans fin."
      ],
      "对焦层": [
        "Focus",
        "フォーカス層",
        "초점 레이어",
        "Enfoque",
        "Focale"
      ],
      "推进": [
        "Progress",
        "進行度",
        "진행도",
        "Avance",
        "Progrès"
      ],
      "五幕章节导航": [
        "5-Act Chapter Navigation",
        "五幕チャプター案内",
        "5막 챕터 탐색",
        "Navegación de 5 Actos",
        "Navigation 5 Actes"
      ],
      "一": [
        "I",
        "一",
        "I",
        "I",
        "I"
      ],
      "二": [
        "II",
        "二",
        "II",
        "II",
        "II"
      ],
      "三": [
        "III",
        "三",
        "III",
        "III",
        "III"
      ],
      "四": [
        "IV",
        "四",
        "IV",
        "IV",
        "IV"
      ],
      "五": [
        "V",
        "五",
        "V",
        "V",
        "V"
      ],
      "一 · 初入云麓": [
        "I · Cloud-Veiled Foothills",
        "一 · 雲麓の入口",
        "I · 구름 기슭",
        "I · Al Pie de la Niebla",
        "I · Pied des Nuages"
      ],
      "二 · 涧底听泉": [
        "II · Gorge Cascade",
        "二 · 渓谷の滝",
        "II · 계곡 폭포",
        "II · La Cascada",
        "II · La Cascade"
      ],
      "三 · 半山茶寮": [
        "III · Mid-Mountain Tea House",
        "三 · 中腹の茶寮",
        "III · 산허리 다실",
        "III · Casa de Té",
        "III · Pavillon de Thé"
      ],
      "四 · 松风煮茗": [
        "IV · Pine Wind Tea",
        "四 · 松風の茶",
        "IV · 솔바람 다도",
        "IV · Té bajo Pinos",
        "IV · Thé sous Pins"
      ],
      "五 · 云海归鸿": [
        "V · Homing Geese",
        "五 · 雲海と帰雁",
        "V · 구름과 기러기",
        "V · Mar de Nubes",
        "V · Mer de Nuages"
      ],
      "Z0 · 晨曦天光": [
        "Z0 · Dawn Sky",
        "Z0 · 朝曦の空",
        "Z0 · 새벽 하늘",
        "Z0 · Cielo del Alba",
        "Z0 · Ciel d'Aube"
      ],
      "Z1 · 远黛叠嶂": [
        "Z1 · Indigo Peaks",
        "Z1 · 遠黛の峰",
        "Z1 · 청록 산봉우리",
        "Z1 · Picos Índigo",
        "Z1 · Crêtes Indigo"
      ],
      "Z2 · 崖壁飞瀑": [
        "Z2 · Cliff Cascade",
        "Z2 · 崖壁の飛瀑",
        "Z2 · 절벽 폭포",
        "Z2 · Cascada",
        "Z2 · Cascade"
      ],
      "Z3 · 梯田茶垄": [
        "Z3 · Tea Terraces",
        "Z3 · 段々茶畑",
        "Z3 · 계단식 차밭",
        "Z3 · Terrazas Té",
        "Z3 · Terrasses Thé"
      ],
      "Z4 · 半山茶寮": [
        "Z4 · Tea House",
        "Z4 · 中腹の茶寮",
        "Z4 · 산중 다실",
        "Z4 · Casa de Té",
        "Z4 · Pavillon Thé"
      ],
      "Z5 · 苍松迎客": [
        "Z5 · Fore Pine",
        "Z5 · 迎客の蒼松",
        "Z5 · 전경 소나무",
        "Z5 · Pino Frontal",
        "Z5 · Pin Frontal"
      ],
      "Z0 · 云海归鸿": [
        "Z0 · Homing Geese",
        "Z0 · 雲海と帰雁",
        "Z0 · 구름과 기러기",
        "Z0 · Mar de Nubes",
        "Z0 · Mer de Nuages"
      ],
      "滚轮 / 拖拽推进五幕画卷 · 移动指针晃动景深": [
        "Scroll or drag through 5 acts · Move pointer for depth parallax",
        "ホイール／ドラッグで五幕絵巻を進行 · カーソル移動で視差揺らぎ",
        "스크롤·드래그로 5막 화첩 진행 · 포인터 이동으로 깊이 시차",
        "Desplaza o arrastra los 5 actos · Mueve el cursor para paralaje",
        "Défilez/glissez sur 5 actes · Bougez le curseur pour la parallaxe"
      ],
      "自动巡游画卷": [
        "Auto-cruise scroll",
        "絵巻を自動巡航",
        "화첩 자동 순항",
        "Crucero automático",
        "Défilement auto"
      ],
      "自动巡游": [
        "Auto Cruise",
        "自動巡航",
        "자동 순항",
        "Crucero Auto",
        "Croisière Auto"
      ],
      "点击跳转画卷进度": [
        "Click to seek scroll progress",
        "クリックして進行位置へ移動",
        "클릭해 화첩 위치 이동",
        "Clic para saltar en el rollo",
        "Cliquer pour naviguer"
      ],
      "切换动态景深散焦": [
        "Cycle dynamic depth-of-field",
        "動的被写界深度を切替",
        "동적 심도 흐림 전환",
        "Cambiar desenfoque DOF",
        "Changer la profondeur de champ"
      ],
      "景深：全清": [
        "DOF: Sharp",
        "被写界：全域鮮明",
        "심도：전체 선명",
        "DOF: Nítido",
        "PdC : Net"
      ],
      "景深：移轴": [
        "DOF: Tilt-Shift",
        "被写界：チルトシフト",
        "심도：틸트시프트",
        "DOF: Tilt-Shift",
        "PdC : Tilt-Shift"
      ],
      "景深：微距": [
        "DOF: Macro",
        "被写界：マクロ",
        "심도：매크로",
        "DOF: Macro",
        "PdC : Macro"
      ],
      "切换山岚雾气浓度": [
        "Cycle mountain mist density",
        "山霧の濃度を切替",
        "산안개 농도 전환",
        "Cambiar densidad de niebla",
        "Densité de la brume"
      ],
      "岚雾：轻岚": [
        "Mist: Light",
        "山霧：薄霧",
        "안개：옅음",
        "Niebla: Ligera",
        "Brume : Légère"
      ],
      "岚雾：适中": [
        "Mist: Medium",
        "山霧：適度",
        "안개：보통",
        "Niebla: Media",
        "Brume : Moyenne"
      ],
      "岚雾：漫山": [
        "Mist: Dense",
        "山霧：濃霧",
        "안개：짙음",
        "Niebla: Densa",
        "Brume : Dense"
      ],
      "开启松风泉韵环境音": [
        "Toggle pine wind & spring ambience",
        "松風と渓流の環境音を切替",
        "솔바람·물소리 환경음 토글",
        "Sonido ambiental pinos/agua",
        "Ambiance vent & source"
      ],
      "松风泉韵": [
        "Ambience",
        "松風泉韻",
        "환경음",
        "Ambiente",
        "Ambiance"
      ],
      "回到第一幕起始视角": [
        "Reset to Act I start",
        "第一幕の冒頭へ戻る",
        "제1막 처음으로 복귀",
        "Volver al Acto I",
        "Retour Acte I"
      ],
      "归零": [
        "Reset",
        "最初へ",
        "초기화",
        "Reiniciar",
        "Réinitialiser"
      ]
    }
  },
  "03-shadow-puppet-stage": {
    "exact": {
      "华州灯影 · 牵线戏台": [
        "Huazhou Lamplit Shadow Stage",
        "華州灯影 · 操り影絵舞台",
        "화주 등영 · 그림자 인형극 무대",
        "Teatro de Sombras de Huazhou",
        "Théâtre d'Ombres de Huazhou"
      ],
      "拖拽三根竹签牵线操演 · 或点选下方锣鼓身段": [
        "Drag the 3 bamboo rods to puppet · or pick a percussion act",
        "3本の操作ロッドをドラッグ · または下の演目を選択",
        "세 대나무 막대를 드래그 · 또는 아래 장단 연기를 선택하세요",
        "Arrastra las 3 varillas · o elige una escena abajo",
        "Tirez les 3 baguettes · ou choisissez une scène ci-dessous"
      ],
      "拖拽三根牵引细线操演 · 或点选下方锣鼓身段": [
        "Drag 3 subtle wires to puppet · or pick a percussion act",
        "3本の糸をドラッグして操演 · または下の銅鑼演目を選択",
        "세 가닥 실을 드래그해 조종 · 또는 아래 장단 연기를 선택하세요",
        "Arrastra los 3 hilos · o elige una escena abajo",
        "Tirez les 3 fils · ou choisissez une scène ci-dessous"
      ],
      "正在演艺：锣鼓亮相（拖拽任意签位可随时接管）": [
        "Performing: Entrance Pose (drag any wire to take over)",
        "演目中：銅鑼亮相（任意の糸をドラッグで操作介入）",
        "연기 중：징·북 등장 자세（줄을 드래그하면 즉시 조종 전환）",
        "En escena: Pose de Entrada (arrastra un hilo para tomar control)",
        "En scène : Entrée Solennelle (tirez un fil pour reprendre)"
      ],
      "正在演艺：云手趟马（展现双臂肘腕联动，拖拽可接管）": [
        "Performing: Cloud Hands (2-bone IK limbs, drag to take over)",
        "演目中：雲手・趟馬（二関節連動演舞・ドラッグで介入可）",
        "연기 중：운수 탕마（양팔 관절 연동·드래그로 전환 가능）",
        "En escena: Manos de Nube (brazos IK, arrastra para controlar)",
        "En scène : Mains de Nuage (bras IK, tirez pour contrôler)"
      ],
      "正在演艺：紧打慢唱舞剑（拖拽任意签位可随时接管）": [
        "Performing: Sword Dance (drag any wire to take over)",
        "演目中：剣舞の段（任意の糸をドラッグで操作介入）",
        "연기 중：검무 한판（아무 줄이나 드래그해 즉시 조종）",
        "En escena: Danza de Espada (arrastra un hilo para tomar control)",
        "En scène : Danse de l'Épée (tirez un fil pour reprendre)"
      ],
      "正在演艺：飞身腾跃（离幕化虚影 · 贴幕显重彩）": [
        "Performing: Aerial Leap (dynamic screen-gap blur)",
        "演目中：飛翔跳躍（幕離れで残像・密着で鮮明）",
        "연기 중：비상 도약（막 이격 흐림 · 밀착 선명 효과）",
        "En escena: Salto Aéreo (desenfoque dinámico al telón)",
        "En scène : Bond Aérien (flou optique dynamique)"
      ],
      "正在演艺：夜巡探海（矮身背剑远眺，拖拽可接管）": [
        "Performing: Night Prowl (crouch & gaze, drag to take over)",
        "演目中：夜巡探海（低い構えと遠見・ドラッグで介入可）",
        "연기 중：야간 순찰（낮은 자세로 멀리 관망·드래그 전환）",
        "En escena: Ronda Nocturna (acecho y vigía, arrastra para guiar)",
        "En scène : Ronde Nocturne (guet accroupi, tirez pour guider)"
      ],
      "正在演艺：礼成谢幕（拖拽任意签位可随时接管）": [
        "Performing: Finale Bow (drag any wire to take over)",
        "演目中：礼成謝幕（任意の糸をドラッグで操作介入）",
        "연기 중：예필 사막 인사（아무 줄이나 드래그해 조종 가능）",
        "En escena: Saludo Final (arrastra un hilo para tomar control)",
        "En scène : Salut Final (tirez un fil pour reprendre)"
      ],
      "正在连演全本：六折连台 · 亮相→云手→舞剑→飞身→探海→谢幕": [
        "Full Medley: 6-Act Shadow Opera Suite",
        "全本通し上演：六折連続 · 亮相→雲手→舞剣→飛身→探海→謝幕",
        "전막 연속 공연：6막 연작 · 등장→운수→검무→비상→순찰→인사",
        "Función Completa: Suite de 6 Actos de Sombras",
        "Spectacle Complet : Suite d'Ombres en 6 Actes"
      ],
      "第一折 · 亮相": [
        "Act I · Entrance",
        "第一折 · 亮相",
        "제1막 · 등장",
        "Acto I · Entrada",
        "Acte I · Entrée"
      ],
      "第二折 · 云手": [
        "Act II · Cloud Hands",
        "第二折 · 雲手",
        "제2막 · 운수",
        "Acto II · Nubes",
        "Acte II · Nuages"
      ],
      "第三折 · 舞剑": [
        "Act III · Sword Dance",
        "第三折 · 舞剣",
        "제3막 · 검무",
        "Acto III · Espada",
        "Acte III · Épée"
      ],
      "第四折 · 飞身": [
        "Act IV · Aerial Leap",
        "第四折 · 飛身",
        "제4막 · 비상",
        "Acto IV · Salto",
        "Acte IV · Bond"
      ],
      "第五折 · 探海": [
        "Act V · Night Prowl",
        "第五折 · 探海",
        "제5막 · 순찰",
        "Acto V · Ronda",
        "Acte V · Ronde"
      ],
      "第六折 · 谢幕": [
        "Act VI · Finale Bow",
        "第六折 · 謝幕",
        "제6막 · 사막",
        "Acto VI · Saludo",
        "Acte VI · Salut"
      ],
      "自由操演": [
        "Free Play",
        "自由操演",
        "자유 조종",
        "Libre",
        "Jeu Libre"
      ],
      "亮相": [
        "Entrance",
        "亮相",
        "등장",
        "Entrada",
        "Entrée"
      ],
      "云手": [
        "Cloud Hands",
        "雲手",
        "운수",
        "Nubes",
        "Nuages"
      ],
      "舞剑": [
        "Sword",
        "舞剣",
        "검무",
        "Espada",
        "Épée"
      ],
      "飞身": [
        "Aerial Leap",
        "飛身",
        "비상",
        "Salto",
        "Bond"
      ],
      "探海": [
        "Prowl",
        "探海",
        "순찰",
        "Ronda",
        "Ronde"
      ],
      "谢幕": [
        "Bow",
        "謝幕",
        "인사",
        "Saludo",
        "Salut"
      ],
      "连演全本": [
        "Full Show",
        "全本通し",
        "전막 연작",
        "Obra Completa",
        "Spectacle"
      ],
      "贴幕 / 离幕": [
        "Screen Gap",
        "幕との距離",
        "막 거리",
        "Distancia Telón",
        "Distance Écran"
      ],
      "调节皮影贴紧桑皮幕布或离幕远近的景深虚影": [
        "Adjust optical blur between screen contact and offset",
        "桑紙スクリーンとの密着度と離幕ボケを調整",
        "닥종이 막 밀착·이격에 따른 광학 흐림 조절",
        "Ajusta el desenfoque entre contacto y separación del telón",
        "Régler le flou optique selon l'écartement à l'écran"
      ],
      "贴幕锐透": [
        "Flush Sharp",
        "密着くっきり",
        "밀착 선명",
        "Nítido Pegado",
        "Net Collé"
      ],
      "油灯微焰": [
        "Oil Lamp",
        "油灯の揺らぎ",
        "등잔 불꽃",
        "Lámpara Aceite",
        "Lampe Huile"
      ],
      "油灯呼吸明暗": [
        "Toggle warm oil-lamp flicker",
        "油灯の呼吸明滅を切替",
        "따뜻한 기름 등잔 일렁임 전환",
        "Parpadeo de lámpara de aceite",
        "Vacillement lampe à huile"
      ],
      "锣鼓声": [
        "Percussion",
        "銅鑼太鼓",
        "징·북 소리",
        "Percusión",
        "Percussions"
      ],
      "传统锣鼓点音效": [
        "Toggle traditional percussion audio",
        "伝統銅鑼太鼓サウンドを切替",
        "전통 징·북 타악기 음향 전환",
        "Sonido de gong y tambor",
        "Percussions traditionnelles"
      ],
      "重定身段": [
        "Reset Pose",
        "構えを初期化",
        "자세 초기화",
        "Reiniciar Pose",
        "Réinitialiser"
      ],
      "重置皮影身段": [
        "Reset puppet pose",
        "影絵人形の姿勢をリセット",
        "그림자 인형 자세 초기화",
        "Restablecer pose",
        "Réinitialiser la pose"
      ],
      "主签": [
        "MAIN",
        "主棒",
        "주봉",
        "EJE",
        "AXE"
      ],
      "手签": [
        "HAND",
        "手棒",
        "수봉",
        "MANO",
        "MAIN"
      ],
      "剑签": [
        "SWORD",
        "剣棒",
        "검봉",
        "ESPADA",
        "ÉPÉE"
      ]
    },
    "patterns": [
      [
        "^离幕\\s*(\\d+mm)$",
        [
          "Gap $1",
          "離幕 $1",
          "이격 $1",
          "Sep. $1",
          "Écart $1"
        ]
      ],
      [
        "^虚影\\s*(\\d+mm)$",
        [
          "Blur $1",
          "ぼけ $1",
          "흐림 $1",
          "Desenf. $1",
          "Flou $1"
        ]
      ],
      [
        "^连演全本：(.+)（拖拽任意签位可随时接管）$",
        [
          "Full Show: $1 (drag any wire to take over)",
          "全本通し：$1（糸をドラッグで操作介入）",
          "전막 연작：$1（아무 줄이나 드래그해 조종 가능）",
          "Obra Completa: $1 (arrastra un hilo para guiar)",
          "Spectacle : $1 (tirez un fil pour reprendre)"
        ]
      ]
    ]
  },
  "10-alchemist-room-anomaly": {
    "exact": {
      "炼金密室 · 时空勘验 — Bravo Banana #10": [
        "The Alchemist's Study · Chrono-Forensics — Bravo Banana #10",
        "錬金術師の書斎 · 時空鑑定 — Bravo Banana #10",
        "연금술사의 밀실 · 시공 감식 — Bravo Banana #10",
        "Estudio del Alquimista · Crono-Forense — Bravo Banana #10",
        "Cabinet de l'Alchimiste · Chrono-Forensique — Bravo Banana #10"
      ],
      "炼金密室 · 时空勘验": [
        "The Alchemist's Study · Chrono-Forensics",
        "錬金術師の書斎 · 時空鑑定",
        "연금술사의 밀실 · 시공 감식",
        "Estudio del Alquimista · Crono-Forense",
        "Cabinet de l'Alchimiste · Chrono-Forensique"
      ],
      "勘验完成 · ZERO-DRIFT": [
        "ALL VERIFIED · ZERO-DRIFT",
        "鑑定完了 · ZERO-DRIFT",
        "감식 완료 · ZERO-DRIFT",
        "TODO VERIFICADO · ZERO-DRIFT",
        "TOUT VÉRIFIÉ · ZERO-DRIFT"
      ],
      "关闭档案": [
        "Close dossier",
        "調査記録を閉じる",
        "파일 닫기",
        "Cerrar expediente",
        "Fermer le dossier"
      ],
      "蒙版外零漂移 · 100%": [
        "Zero Drift Outside Masks · 100%",
        "マスク外ゼロドリフト · 100%",
        "마스크 외부 오차 제로 · 100%",
        "Cero Deriva Fuera de Máscaras · 100%",
        "Dérive Nulle Hors Masques · 100%"
      ],
      "勘验模式": [
        "Forensic Inspection Modes",
        "鑑定モード",
        "감식 모드",
        "Modos Forenses",
        "Modes Forensiques"
      ],
      "裂隙镜": [
        "Chrono-Lens",
        "時空ルーペ",
        "크로노 렌즈",
        "Crono-Lupa",
        "Chrono-Loupe"
      ],
      "拉帘对照": [
        "Curtain Split",
        "カーテン比較",
        "커튼 비교",
        "Cortina Dividida",
        "Rideau Comparatif"
      ],
      "闪切对比": [
        "A/B Flicker",
        "A/B 点滅比較",
        "A/B 깜박임 비교",
        "Parpadeo A/B",
        "Clignotement A/B"
      ],
      "硬蒙版": [
        "Hard Masks",
        "ハードマスク",
        "하드 마스크",
        "Máscaras Rígidas",
        "Masques Stricts"
      ],
      "差值热图": [
        "Diff Heatmap",
        "差分ヒートマップ",
        "차분 히트맵",
        "Mapa Térmico",
        "Carte Diff"
      ],
      "查看差值取证热图": [
        "Inspect amplified diff heatmap",
        "増幅差分ヒートマップを表示",
        "증폭 차분 포렌식 히트맵 보기",
        "Ver mapa térmico de diferencias",
        "Inspecter carte différentielle"
      ],
      "叠加 7 色硬蒙版真值": [
        "Overlay 7-color ground-truth hard masks",
        "7色ハードマスク正解図を重ねる",
        "7색 하드 마스크 정답지 겹쳐보기",
        "Superponer 7 máscaras rígidas",
        "Superposer les 7 masques stricts"
      ],
      "切换放大倍率": [
        "Cycle lens magnification",
        "レンズ倍率を切替",
        "확대 배율 전환",
        "Cambiar aumento de lupa",
        "Changer le grossissement"
      ],
      "线索脉冲": [
        "Hint Pulse",
        "手がかりパルス",
        "단서 펄스",
        "Pulso Pista",
        "Impulsion Indice"
      ],
      "发出下一处未发现异变的脉冲线索": [
        "Pulse next undiscovered anomaly",
        "未発見の異変へヒントパルスを発信",
        "미발견 이상 지점에 힌트 펄스 표시",
        "Señalar próxima anomalía oculta",
        "Signaler la prochaine anomalie"
      ],
      "音效开": [
        "Audio ON",
        "音声 ON",
        "소리 ON",
        "Audio ON",
        "Audio ON"
      ],
      "静音中": [
        "Muted",
        "消音中",
        "음소거",
        "Silenciado",
        "Muet"
      ],
      "开启或静音仪式音效": [
        "Toggle ritual chime audio",
        "儀式チャイム音を切替",
        "의식 음향 켜기/끄기",
        "Activar sonido ritual",
        "Son rituel"
      ],
      "重置": [
        "Reset",
        "リセット",
        "초기화",
        "Reiniciar",
        "Réinitialiser"
      ],
      "重置勘验钉选": [
        "Reset discovered anomalies",
        "鑑定済みピンをリセット",
        "발견한 이상 목록 초기화",
        "Reiniciar anomalías halladas",
        "Réinitialiser les découvertes"
      ],
      "全部 7 处时空异变已勘验完毕！": [
        "All 7 temporal anomalies verified!",
        "全7箇所の時空異変を鑑定完了！",
        "7곳의 시공간 이상 감식 완료!",
        "¡Las 7 anomalías temporales verificadas!",
        "Les 7 anomalies temporelles vérifiées !"
      ],
      "炼金座钟 · 逆时血盘": [
        "Alchemist Clock · Reversed Dial",
        "錬金大時計 · 逆行血盤",
        "연금술 괘종시계 · 역행 혈반",
        "Reloj Alquímico · Esfera Invertida",
        "Horloge Alchimique · Cadran Inversé"
      ],
      "象牙钟面浸染暗红血釉，双针逆转指向第十三瞬，表芯深处睁开一枚猩红窥视之瞳。": [
        "Crimson glaze stains the ivory dial as reversed hands point to the 13th hour and a scarlet eye opens within.",
        "象牙色の文字盤が暗紅の血釉に染まり、逆回転の針が第十三刻を指す中、深紅の瞳が見開く。",
        "상아색 시계판이 붉은 혈유로 물들고 두 바늘이 13시를 역방향으로 가리키며 붉은 눈동자가 열립니다.",
        "Un esmalte carmesí tiñe la esfera de marfil mientras las agujas marcan la hora trece y un ojo escarlata se abre.",
        "Un vernis pourpre tache le cadran d'ivoire, les aiguilles inversées pointent la 13e heure et un œil écarlate s'ouvre."
      ],
      "线索方向：左侧高大落地座钟的表盘中央。": [
        "Clue: Center dial of the tall grandfather clock on the left.",
        "手がかり：左手の大時計の文字盤中央。",
        "단서：왼쪽 큰 괘종시계 문자판 중앙.",
        "Pista: Esfera central del reloj alto a la izquierda.",
        "Indice : Cadran de la grande horloge à gauche."
      ],
      "浑天仪 · 星轨倒转": [
        "Armillary Sphere · Inverted Orbits",
        "渾天儀 · 逆転星軌",
        "혼천의 · 역전 성궤",
        "Esfera Armilar · Órbitas Invertidas",
        "Sphère Armillaire · Orbites Inversées"
      ],
      "黄铜星环化作幽银冷辉，天球腹腔内坍缩出漩涡星云与异界星图坐标。": [
        "Brass rings turn cold silver around a collapsing vortex nebula inside the celestial sphere.",
        "真鍮の星環が冷たい幽銀へ変じ、天球の内部に渦巻く星雲と異界の座標が凝縮する。",
        "황동 고리가 차가운 은빛으로 변하고 천구 내부에 소용돌이 성운과 이계 성도가 응축됩니다.",
        "Los aros de latón se tornan plata fría en torno a una nebulosa espiral dentro de la esfera.",
        "Les anneaux de laiton deviennent argent glacial autour d'une nébuleuse tourbillonnante."
      ],
      "线索方向：左前方木几上最大那座黄铜浑天仪。": [
        "Clue: Large brass armillary sphere on the front-left table.",
        "手がかり：左手前木机上の大型渾天儀。",
        "단서：왼쪽 앞 탁자 위 가장 큰 황동 혼천의.",
        "Pista: Gran esfera armilar de latón en la mesa frontal izquierda.",
        "Indice : Grande sphère armillaire sur la table avant gauche."
      ],
      "哥特月窗 · 血月蚀": [
        "Gothic Window · Blood Eclipse",
        "ゴシック月窓 · 血月食",
        "고딕 달창 · 붉은 월식",
        "Ventanal Gótico · Eclipse de Sangre",
        "Vitrail Gothique · Éclipse de Sang"
      ],
      "银白满月堕入深红日蚀般的血月黑影，幽蓝夜空与铅框玻璃映出暗影蝙蝠。": [
        "The silver full moon plunges into a crimson eclipse while shadow bats cross the leaded glass.",
        "白銀の満月が深紅の皆既血月へと堕ち、鉛枠のガラス越しに影のコウモリが横切る。",
        "은백색 보름달이 핏빛 월식에 잠기고 납틀 유리창 너머로 그림자 박쥐가 스칩니다.",
        "La luna llena plateada cae en un eclipse carmesí mientras murciélagos sombríos cruzan el vitral.",
        "La pleine lune argentée sombre dans une éclipse pourpre tandis que des chauves-souris traversent le vitrail."
      ],
      "线索方向：正中拱形哥特尖窗右上格的满月。": [
        "Clue: Upper-right pane of the central arched Gothic window.",
        "手がかり：中央ゴシック窓の右上区画に浮かぶ満月。",
        "단서：중앙 고딕 아치창 오른쪽 위 칸의 보름달.",
        "Pista: Panel superior derecho del ventanal gótico central.",
        "Indice : Panneau supérieur droit du vitrail gothique central."
      ],
      "药剂木架 · 异变魔药": [
        "Apothecary Rack · Mutated Elixirs",
        "薬棚 · 変異魔薬",
        "약재 선반 · 변이 마약",
        "Estante de Boticario · Elixires Mutados",
        "Étagère d'Apothicaire · Élixirs Mutés"
      ],
      "陈列于胡桃木架上的琥珀与草药试剂同时发生活体异变，涌动霓虹紫与幽冥青冷光气泡。": [
        "Amber and herbal vials on the walnut shelf ignite with luminescent violet and cyan bubbles.",
        "胡桃棚に並ぶ琥珀や薬草の瓶が一斉に変異し、紫と青の妖しい冷光泡が湧き上がる。",
        "호두나무 선반의 약병들이 일제히 변이해 형광 보라와 청록빛 기포가 솟구칩니다.",
        "Los frascos de ámbar y hierbas bullen con burbujas luminiscentes violetas y cian.",
        "Les flacons d'ambre et d'herbes s'embrasent de bulles luminescentes violettes et cyan."
      ],
      "线索方向：右上墙面三层药剂木架上的玻璃瓶阵。": [
        "Clue: Three-tier glass bottle rack on the upper-right wall.",
        "手がかり：右上壁面の三段薬瓶ラック。",
        "단서：오른쪽 위 벽면 3단 유리병 선반.",
        "Pista: Estantería de tres niveles en la pared superior derecha.",
        "Indice : Étagère à trois niveaux sur le mur en haut à droite."
      ],
      "渡鸦肖像 · 幽瞳觉醒": [
        "Raven Portrait · Crimson Eye",
        "渡鴉の肖像 · 紅瞳覚醒",
        "까마귀 초상 · 붉은 눈 각성",
        "Retrato del Cuervo · Ojo Carmesí",
        "Portrait du Corbeau · Œil Pourpre"
      ],
      "金框画布褪为黑曜虚空，渡鸦脑后浮现秘仪星环，右眼燃起穿透画框的猩红灵光。": [
        "The gilded canvas darkens into obsidian void; an arcane halo crowns the raven as its right eye blazes.",
        "金縁画布が黒曜の虚無へ沈み、ワタリガラスの背後に秘儀の光輪、右目に猩紅の霊光が灯る。",
        "금테 캔버스가 흑요석 허공으로 어두워지고 까마귀 머리 뒤의 비의 고리와 함께 오른쪽 눈이 붉게 타오릅니다.",
        "El lienzo dorado se vuelve vacío obsidiana; un halo arcano corona al cuervo cuyo ojo derecho arde.",
        "La toile dorée s'assombrit en vide d'obsidienne ; un halo arcane couronne le corbeau dont l'œil droit s'enflamme."
      ],
      "线索方向：右侧墙面椭圆鎏金画框内的黑羽渡鸦。": [
        "Clue: Oval gilded portrait of the raven on the right wall.",
        "手がかり：右壁の楕円金縁額縁に描かれたワタリガラス。",
        "단서：오른쪽 벽 타원형 금테 액자 속 까마귀.",
        "Pista: Retrato ovalado dorado del cuervo en la pared derecha.",
        "Indice : Portrait ovale doré du corbeau sur le mur droit."
      ],
      "羊皮魔典 · 灵能法阵": [
        "Parchment Grimoire · Hexagram Glow",
        "羊皮魔導書 · 霊能六芒陣",
        "양피지 마도서 · 영능 법진",
        "Grimorio de Pergamino · Hexagrama",
        "Grimoire sur Parchemin · Hexagramme"
      ],
      "米黄羊皮纸转为焦黑灵质底页，书页上原本沉默的墨线六芒星阵与手稿全数燃起荧光。": [
        "Parchment chars to obsidian as dormant ink hexagrams and alchemical script blaze with spectral light.",
        "羊皮紙が焦黒の霊質頁へ変貌し、沈黙していた墨線の六芒星陣と手稿が蛍光を放ち始める。",
        "미색 양피지가 검게 그을린 영질 페이지로 변하며 묵혀 있던 육망성 진법과 필사본이 형광으로 타오릅니다.",
        "El pergamino se carboniza mientras el hexagrama de tinta y los glifos arden con luz espectral.",
        "Le parchemin se carbonise tandis que l'hexagramme et les glyphes s'illuminent d'une lueur spectrale."
      ],
      "线索方向：桌面中央摊开的古旧炼金手稿。": [
        "Clue: Open ancient manuscript at the center of the workbench.",
        "手がかり：作業机中央に広げられた古文書。",
        "단서：작업대 중앙에 펼쳐진 고대 연금술 사본.",
        "Pista: Manuscrito abierto en el centro de la mesa.",
        "Indice : Manuscrit ouvert au centre de l'établi."
      ],
      "骸骨颅首 · 冥瞳符印": [
        "Scholar Skull · Occult Sigil",
        "頭蓋骨 · 冥瞳の印",
        "해골 · 명동 부적 각인",
        "Cráneo Erudito · Sigilo Oculto",
        "Crâne d'Érudit · Sceau Occulte"
      ],
      "象牙颅骨额骨裂开秘仪三角天眼印记，空洞眼眶与鼻腔溢出幽青与紫罗兰冥火。": [
        "A glowing third-eye sigil splits the ivory brow while cyan and violet spectral flames spill from the sockets.",
        "象牙の頭蓋額に第三の目の秘印が裂け開き、空洞の眼窩から蒼と菫の冥火が溢れ出す。",
        "상아색 해골 이마에 삼각 천안 인장이 갈라지며 텅 빈 눈구멍에서 청록과 보랏빛 도깨비불이 흘러나옵니다.",
        "Un sigilo del tercer ojo parte la frente de marfil mientras llamas espectrales brotan de las cuencas.",
        "Un sceau du troisième œil fend le front d'ivoire tandis que des flammes spectrales jaillissent des orbites."
      ],
      "线索方向：工作台右侧烛台旁边的陈旧人骨颅首。": [
        "Clue: Aged skull beside the candelabra on the right workbench.",
        "手がかり：作業台右側の燭台脇にある頭蓋骨。",
        "단서：작업대 오른쪽 촛대 옆의 낡은 해골.",
        "Pista: Cráneo junto al candelabro en la mesa derecha.",
        "Indice : Crâne près du candélabre sur l'établi droit."
      ]
    },
    "patterns": [
      [
        "^([0-9.]+)×\\s*倍率$",
        [
          "$1× Zoom",
          "$1× 倍率",
          "$1× 배율",
          "Zoom $1×",
          "Zoom $1×"
        ]
      ],
      [
        "^未勘验异常\\s*#(\\d+)$",
        [
          "Unverified Anomaly #$1",
          "未鑑定異変 #$1",
          "미감식 이상 #$1",
          "Anomalía #$1 sin verificar",
          "Anomalie #$1 à vérifier"
        ]
      ],
      [
        "^硬蒙版像素域:\\s*(.+?)\\s*px$",
        [
          "Hard-Mask Domain: $1 px",
          "ハードマスク画素域: $1 px",
          "하드 마스크 픽셀 영역: $1 px",
          "Dominio de Máscara: $1 px",
          "Domaine du Masque : $1 px"
        ]
      ]
    ]
  },
  "08-four-seasons-window-slider": {
    "exact": {
      "山窗四时令 · Four Seasons Chrono Window": [
        "Mountain Window · Four Seasons",
        "山窓の四季暦 · Four Seasons Window",
        "산창 사시령 · Four Seasons Window",
        "Ventana de Montaña · Cuatro Estaciones",
        "Fenêtre sur la Montagne · Quatre Saisons"
      ],
      "山窗四时令": [
        "Mountain Window · Four Seasons",
        "山窓の四季暦",
        "산창 사시령",
        "Ventana · Cuatro Estaciones",
        "Fenêtre · Quatre Saisons"
      ],
      "山窗四时令 · 载入光影底片": [
        "Mountain Window · Loading Seasonal Plates",
        "山窓の四季暦 · 光影プレート読込中",
        "산창 사시령 · 계절 광원 원판 로딩 중",
        "Ventana de Montaña · Cargando Láminas",
        "Fenêtre · Chargement des Planches"
      ],
      "需要 WebGL2 支持": [
        "WebGL2 Support Required",
        "WebGL2 対応が必要です",
        "WebGL2 지원이 필요합니다",
        "Requiere WebGL2",
        "WebGL2 Requis"
      ],
      "春晓 · 清明樱落": [
        "Spring Dawn · Falling Sakura",
        "春暁 · 清明桜散る",
        "춘효 · 청명 벚꽃",
        "Alba de Primavera · Cerezos",
        "Aube de Printemps · Cerisiers"
      ],
      "夏霖 · 芒种听雨": [
        "Summer Rain · Lush Canopy",
        "夏霖 · 芒種の雨音",
        "하림 · 망종 빗소리",
        "Lluvia de Verano · Fronda",
        "Pluie d'Été · Feuillage"
      ],
      "秋暝 · 霜降枫燃": [
        "Autumn Dusk · Crimson Maples",
        "秋暝 · 霜降の紅葉",
        "추명 · 상강 단풍",
        "Ocaso de Otoño · Arces",
        "Crépuscule d'Automne · Érables"
      ],
      "冬夜 · 大雪映灯": [
        "Winter Night · Snow & Lanterns",
        "冬夜 · 大雪と灯火",
        "동야 · 대설과 등불",
        "Noche de Invierno · Nieve",
        "Nuit d'Hiver · Neige & Lanternes"
      ],
      "四时切面 · 并置对照": [
        "Four-Season Quad Comparison",
        "四季断面 · 四面並列比較",
        "사계 단면 · 병렬 비교",
        "Comparativa en 4 Paneles",
        "Comparaison en 4 Volets"
      ],
      "左右拖拽窗景 · 切换四时 | 1-4 快速跳季 | Space 巡礼": [
        "Drag Vista · Scrub Seasons | 1–4 Jump | Space Cycle",
        "左右ドラッグで四季切替 | 1–4 季節ジャンプ | Space 自動循環",
        "좌우 드래그로 사계절 전환 | 1–4 계절 이동 | Space 자동 순환",
        "Arrastra la vista · 1–4 Saltar estación | Space Ciclo",
        "Glissez la vue · 1–4 Sauter saison | Space Cycle"
      ],
      "四季时相滑块": [
        "Four-season continuum slider",
        "四季位相スライダー",
        "사계절 위상 슬라이더",
        "Deslizador de cuatro estaciones",
        "Curseur des quatre saisons"
      ],
      "樱落": [
        "Sakura",
        "桜散",
        "벚꽃",
        "Cerezos",
        "Cerisiers"
      ],
      "骤雨": [
        "Rain",
        "夏雨",
        "소나기",
        "Lluvia",
        "Pluie"
      ],
      "枫燃": [
        "Maple",
        "紅葉",
        "단풍",
        "Arces",
        "Érables"
      ],
      "雪灯": [
        "Snow",
        "雪灯",
        "눈등",
        "Nieve",
        "Neige"
      ],
      "时相控制台": [
        "Season Continuum Controls",
        "季節コンソール",
        "계절 위상 제어바",
        "Controles Estacionales",
        "Contrôles Saisonniers"
      ],
      "春晓": [
        "Spring",
        "春暁",
        "춘효",
        "Primavera",
        "Printemps"
      ],
      "春晓 (1)": [
        "Spring Dawn (1)",
        "春暁 (1)",
        "춘효 (1)",
        "Primavera (1)",
        "Printemps (1)"
      ],
      "夏霖": [
        "Summer",
        "夏霖",
        "하림",
        "Verano",
        "Été"
      ],
      "夏霖 (2)": [
        "Summer Rain (2)",
        "夏霖 (2)",
        "하림 (2)",
        "Verano (2)",
        "Été (2)"
      ],
      "秋暝": [
        "Autumn",
        "秋暝",
        "추명",
        "Otoño",
        "Automne"
      ],
      "秋暝 (3)": [
        "Autumn Dusk (3)",
        "秋暝 (3)",
        "추명 (3)",
        "Otoño (3)",
        "Automne (3)"
      ],
      "冬夜": [
        "Winter",
        "冬夜",
        "동야",
        "Invierno",
        "Hiver"
      ],
      "冬夜 (4)": [
        "Winter Night (4)",
        "冬夜 (4)",
        "동야 (4)",
        "Invierno (4)",
        "Hiver (4)"
      ],
      "四时切面": [
        "Quad Split",
        "四面比較",
        "사계 비교",
        "4 Paneles",
        "4 Volets"
      ],
      "四栏手风琴切面对比 (Tab)": [
        "Four-panel season comparison (Tab)",
        "4列アコーディオン季節比較 (Tab)",
        "4단 아코디언 사계절 비교 (Tab)",
        "Comparación en 4 paneles (Tab)",
        "Comparaison en 4 volets (Tab)"
      ],
      "物候": [
        "Particles",
        "季節粒子",
        "계절 입자",
        "Partículas",
        "Particules"
      ],
      "物候粒子开关": [
        "Toggle seasonal particles",
        "季節パーティクルを切替",
        "계절 입자 효과 켜기/끄기",
        "Partículas estacionales",
        "Particules saisonnières"
      ],
      "巡礼": [
        "Cycle",
        "自動巡礼",
        "자동 순회",
        "Ciclo",
        "Cycle"
      ],
      "自动呼吸循环 (Space)": [
        "Auto breathing cycle (Space)",
        "自動ブレス循環 (Space)",
        "자동 호흡 순환 (Space)",
        "Ciclo automático (Space)",
        "Cycle automatique (Space)"
      ],
      "声景": [
        "Sound",
        "環境音",
        "환경음",
        "Sonido",
        "Son"
      ],
      "环境声景开关": [
        "Toggle ambient soundscape",
        "環境サウンドスケープを切替",
        "환경 사운드스케이프 켜기/끄기",
        "Paisaje sonoro ambiental",
        "Paysage sonore ambiant"
      ]
    }
  },
  "07-camera-projection-papercraft": {
    "exact": {
      "潮玩纸模刀版台 · Bravo Banana #07": [
        "Designer Papercraft Workbench · Bravo Banana #07",
        "ペーパークラフト展開図ベンチ · Bravo Banana #07",
        "디자이너 페이퍼크래프트 작업대 · Bravo Banana #07",
        "Banco de Recortables Papercraft · Bravo Banana #07",
        "Établi Maquette Papier UV · Bravo Banana #07"
      ],
      "潮玩纸模刀版台": [
        "Designer Papercraft Workbench",
        "ペーパークラフト展開図ベンチ",
        "디자이너 페이퍼크래프트 작업대",
        "Banco Papercraft",
        "Établi Maquette Papier"
      ],
      "2D UV 平面贴花 ↔ 3D 实时折叠与相机投射": [
        "2D UV Stamping ↔ Live 3D Fold & Camera Projection",
        "2D UV 平面貼付 ↔ 3D リアルタイム折畳み ＆ カメラ投影",
        "2D UV 평면 스티커 ↔ 실시간 3D 접기 & 카메라 투영",
        "Pegatinas UV 2D ↔ Plegado 3D y Proyección en Vivo",
        "Tampons UV 2D ↔ Pliage 3D & Projection en Direct"
      ],
      "2D UV ↔ 3D 同步": [
        "2D UV ↔ 3D Sync",
        "2D UV ↔ 3D 同期",
        "2D UV ↔ 3D 동기화",
        "Sincro UV 2D ↔ 3D",
        "Synchro UV 2D ↔ 3D"
      ],
      "贴花": [
        "Stamp",
        "貼付",
        "스티커",
        "Sello",
        "Tampon"
      ],
      "🍌 香蕉徽章": [
        "🍌 Banana",
        "🍌 バナナ印",
        "🍌 바나나 배지",
        "🍌 Banana",
        "🍌 Banane"
      ],
      "★ 霓虹星": [
        "★ Neon Star",
        "★ ネオン星",
        "★ 네온 스타",
        "★ Estrella",
        "★ Étoile"
      ],
      "赛博拉面": [
        "Cyber Ramen",
        "サイバー麺",
        "사이버 라멘",
        "Ramen Ciber",
        "Ramen Cyber"
      ],
      "撤销": [
        "Undo",
        "元に戻す",
        "실행 취소",
        "Deshacer",
        "Annuler"
      ],
      "撤销上一次贴花": [
        "Undo last sticker stamp",
        "直前のステッカーを取り消す",
        "마지막 스티커 취소",
        "Deshacer último sello",
        "Annuler le dernier tampon"
      ],
      "配色": [
        "Tint",
        "配色",
        "색조",
        "Tinte",
        "Teinte"
      ],
      "原色卡纸": [
        "Raw Stock",
        "無地厚紙",
        "원색 종이",
        "Papel Crudo",
        "Carton Brut"
      ],
      "珊瑚橘滤镜": [
        "Coral Tint",
        "コーラル色",
        "코랄 오렌지",
        "Tinte Coral",
        "Teinte Corail"
      ],
      "薄荷青滤镜": [
        "Mint Tint",
        "ミント青",
        "민트 시안",
        "Tinte Menta",
        "Teinte Menthe"
      ],
      "赛博夜靛": [
        "Cyber Indigo",
        "サイバー藍",
        "사이버 인디고",
        "Índigo Ciber",
        "Indigo Cyber"
      ],
      "重置": [
        "Reset",
        "リセット",
        "초기화",
        "Reiniciar",
        "Réinitialiser"
      ],
      "重置刀版原图": [
        "Reset UV die-cut net",
        "UV 展開図を初期状態に戻す",
        "UV 칼선 도면 초기화",
        "Restablecer red UV",
        "Réinitialiser le patron UV"
      ],
      "2D UV 刀版图纸 · DIE-CUT NET": [
        "2D UV DIE-CUT NET",
        "2D UV 展開図 · DIE-CUT NET",
        "2D UV 칼선 도면 · DIE-CUT NET",
        "RED UV 2D · DIE-CUT NET",
        "PATRON UV 2D · DIE-CUT NET"
      ],
      "悬停面预览 · 点击贴花": [
        "Hover face · Click to stamp",
        "面ホバー確認 · クリック貼付",
        "면 호버 미리보기 · 클릭해 부착",
        "Pasa por cara · Clic para sellar",
        "Survolez face · Cliquer tamponner"
      ],
      "WebGL2 实时折纸": [
        "WebGL2 Live Origami",
        "WebGL2 リアルタイム折り紙",
        "WebGL2 실시간 종이접기",
        "Origami WebGL2 en Vivo",
        "Origami WebGL2 Direct"
      ],
      "正交机位": [
        "Ortho View",
        "正射視点",
        "정투영 시점",
        "Vista Orto",
        "Vue Ortho"
      ],
      "正立面": [
        "Front",
        "正面",
        "정면",
        "Frontal",
        "Face"
      ],
      "街机侧": [
        "Arcade L",
        "左筐体面",
        "좌측 아케이드",
        "Arcade I.",
        "Arcade G."
      ],
      "贩卖机": [
        "Vending R",
        "右自販機",
        "우측 자판기",
        "Expended.",
        "Distrib. D."
      ],
      "后门": [
        "Back",
        "背面",
        "후면",
        "Trasera",
        "Arrière"
      ],
      "俯视": [
        "Top",
        "俯瞰",
        "평면도",
        "Planta",
        "Dessus"
      ],
      "🎯 投射机位锁 Sweet-Spot": [
        "🎯 Lock Sweet-Spot",
        "🎯 投影ベストアングル固定",
        "🎯 투영 스위트 스폿 고정",
        "🎯 Fijar Punto Óptimo",
        "🎯 Angle Sweet-Spot"
      ],
      "投射视线框 ON": [
        "Projection Rays ON",
        "投影レイ枠 ON",
        "투영 시선 프레임 ON",
        "Rayos Proyección ON",
        "Rayons Projection ON"
      ],
      "投射视线框 OFF": [
        "Projection Rays OFF",
        "投影レイ枠 OFF",
        "투영 시선 프레임 OFF",
        "Rayos Proyección OFF",
        "Rayons Projection OFF"
      ],
      "折叠进度 Fold": [
        "Fold Progress",
        "折り畳み Fold",
        "접기 진행 Fold",
        "Pliegue Fold",
        "Pliage Fold"
      ],
      "展开 0%": [
        "Flat 0%",
        "展開 0%",
        "펼침 0%",
        "Plano 0%",
        "À plat 0%"
      ],
      "半折 55%": [
        "Half 55%",
        "半折 55%",
        "반접 55%",
        "Medio 55%",
        "Mi-plié 55%"
      ],
      "成盒 100%": [
        "Folded 100%",
        "完成 100%",
        "완성 100%",
        "Armado 100%",
        "Plié 100%"
      ],
      "自动折叠动画": [
        "Auto Fold",
        "自動折り畳み",
        "자동 접기",
        "Auto-Plegar",
        "Pliage Auto"
      ],
      "01 · 正门拉面柜台 (FRONT)": [
        "01 · Ramen Counter (FRONT)",
        "01 · 正面ラーメン屋台 (FRONT)",
        "01 · 정면 라멘 카운터 (FRONT)",
        "01 · Barra Ramen (FRONT)",
        "01 · Comptoir Ramen (FRONT)"
      ],
      "02 · 左侧街机墙面 (LEFT)": [
        "02 · Arcade Wall (LEFT)",
        "02 · 左側面ゲーム機壁 (LEFT)",
        "02 · 좌측 오락기 벽면 (LEFT)",
        "02 · Pared Arcade (LEFT)",
        "02 · Mur Arcade (LEFT)"
      ],
      "03 · 右侧自动贩卖机 (RIGHT)": [
        "03 · Vending Wall (RIGHT)",
        "03 · 右側面自販機 (RIGHT)",
        "03 · 우측 자판기 (RIGHT)",
        "03 · Pared Expendedora (RIGHT)",
        "03 · Mur Distributeur (RIGHT)"
      ],
      "04 · 后部维修门 (BACK)": [
        "04 · Service Door (BACK)",
        "04 · 背面勝手口 (BACK)",
        "04 · 후면 점검문 (BACK)",
        "04 · Puerta Trasera (BACK)",
        "04 · Porte Arrière (BACK)"
      ],
      "05 · 底部平面地台 (BASE)": [
        "05 · Base Plinth (BASE)",
        "05 · 底面土台 (BASE)",
        "05 · 바닥 기단 (BASE)",
        "05 · Base Plinto (BASE)",
        "05 · Socle Base (BASE)"
      ],
      "06 · 条纹遮阳雨棚 (AWNING)": [
        "06 · Striped Awning (AWNING)",
        "06 · 縞模様の日除け (AWNING)",
        "06 · 줄무늬 차양 (AWNING)",
        "06 · Toldo Rayado (AWNING)",
        "06 · Auvent Rayé (AWNING)"
      ],
      "07 · 后坡浪板屋顶 (ROOF BACK)": [
        "07 · Rear Roof (ROOF BACK)",
        "07 · 後側トタン屋根 (ROOF BACK)",
        "07 · 뒤쪽 슬레이트 지붕 (ROOF BACK)",
        "07 · Tejado Trasero (ROOF BACK)",
        "07 · Toit Arrière (ROOF BACK)"
      ],
      "08 · 前坡赤陶瓦顶 (ROOF FRONT)": [
        "08 · Front Roof (ROOF FRONT)",
        "08 · 前側赤瓦屋根 (ROOF FRONT)",
        "08 · 앞쪽 적색 기와 (ROOF FRONT)",
        "08 · Tejado Frontal (ROOF FRONT)",
        "08 · Toit Avant (ROOF FRONT)"
      ],
      "09 · 左山墙三角 (GABLE L)": [
        "09 · Left Gable (GABLE L)",
        "09 · 左妻壁三角 (GABLE L)",
        "09 · 좌측 박공 삼각 (GABLE L)",
        "09 · Hastial Izq. (GABLE L)",
        "09 · Pignon Gauche (GABLE L)"
      ],
      "10 · 右山墙三角 (GABLE R)": [
        "10 · Right Gable (GABLE R)",
        "10 · 右妻壁三角 (GABLE R)",
        "10 · 우측 박공 삼각 (GABLE R)",
        "10 · Hastial Der. (GABLE R)",
        "10 · Pignon Droit (GABLE R)"
      ],
      "已恢复出厂 2D UV 刀版净图": [
        "Restored clean 2D UV die-cut sheet",
        "初期 2D UV 展開図へ復元しました",
        "초기 2D UV 칼선 도면으로 복원했습니다",
        "Plantilla UV 2D restaurada",
        "Patron UV 2D d'origine restauré"
      ],
      "已锁定相机投射 Sweet-Spot 机位": [
        "Locked Sweet-Spot camera projection",
        "カメラ投影 Sweet-Spot 視点へ固定",
        "카메라 투영 Sweet-Spot 구도 고정",
        "Proyección Sweet-Spot fijada",
        "Projection Sweet-Spot verrouillée"
      ],
      "已锁定相机投射 Sweet-Spot 机位 (YAW -32° / FOLD 100%)": [
        "Locked Sweet-Spot camera projection (YAW -32° / FOLD 100%)",
        "投影 Sweet-Spot 視点に固定 (YAW -32° / FOLD 100%)",
        "투영 Sweet-Spot 구도 고정 (YAW -32° / FOLD 100%)",
        "Proyección Sweet-Spot fijada (YAW -32° / FOLD 100%)",
        "Projection Sweet-Spot verrouillée (YAW -32° / FOLD 100%)"
      ],
      "正立面相机 (+Z)": [
        "Front Orthographic (+Z)",
        "正面カメラ (+Z)",
        "정면 카메라 (+Z)",
        "Ortográfica Frontal (+Z)",
        "Orthographique Face (+Z)"
      ],
      "街机左侧相机 (-X)": [
        "Left Arcade Camera (-X)",
        "左側面カメラ (-X)",
        "좌측 아케이드 카메라 (-X)",
        "Cámara Arcade Izq. (-X)",
        "Caméra Arcade Gauche (-X)"
      ],
      "贩卖机右侧相机 (+X)": [
        "Right Vending Camera (+X)",
        "右自販機カメラ (+X)",
        "우측 자판기 카메라 (+X)",
        "Cámara Expendedora Der. (+X)",
        "Caméra Distributeur Droit (+X)"
      ],
      "后门维修相机 (-Z)": [
        "Rear Service Camera (-Z)",
        "背面カメラ (-Z)",
        "후면 점검 카메라 (-Z)",
        "Cámara Trasera (-Z)",
        "Caméra Arrière (-Z)"
      ],
      "俯视正交投射 (+Y)": [
        "Top Orthographic (+Y)",
        "上面正射投影 (+Y)",
        "평면 정투영 (+Y)",
        "Ortográfica Superior (+Y)",
        "Orthographique Dessus (+Y)"
      ]
    },
    "patterns": [
      [
        "^贴花\\s*(\\d+)\\s*枚\\s*·\\s*拖拽环绕\\s*/\\s*滚轮缩放$",
        [
          "$1 Stamps · Drag to Orbit / Scroll to Zoom",
          "ステッカー $1 枚 · ドラッグ回転 / ホイール拡縮",
          "스티커 $1개 · 드래그 회전 / 휠 확대·축소",
          "$1 Sellos · Arrastra para Orbitar / Rueda Zoom",
          "$1 Tampons · Glisser Orbiter / Molette Zoom"
        ]
      ],
      [
        "^切换至\\s*(.+)$",
        [
          "Switched to $1",
          "$1 へ切替",
          "$1(으)로 전환",
          "Cambiado a $1",
          "Basculé vers $1"
        ]
      ]
    ]
  }
};

  const rawEntry = DEMO_DICT[DEMO_ID] || { exact: {}, patterns: [] };
  const compiledPatterns = (rawEntry.patterns || []).map(([pat, arr]) => [new RegExp(pat), arr]);

  function translateExactOrPattern(trimmed, lang) {
    if (!trimmed || lang === "zh") return trimmed;
    const idx = LANG_INDEX[lang];
    if (idx === undefined) return trimmed;

    if (rawEntry.exact && rawEntry.exact[trimmed] !== undefined) {
      const arr = rawEntry.exact[trimmed];
      return (arr && arr[idx]) || trimmed;
    }
    for (let i = 0; i < compiledPatterns.length; i++) {
      const [re, arr] = compiledPatterns[i];
      const m = trimmed.match(re);
      if (m) {
        let result = (arr && arr[idx]) || trimmed;
        for (let g = 1; g < m.length; g++) {
          const groupVal = translateExactOrPattern(m[g], lang);
          result = result.replace(`$${g}`, groupVal);
        }
        return result;
      }
    }
    return trimmed;
  }

  function translateStr(raw, langOverride) {
    const lang = normalizeLang(langOverride) || currentLang;
    if (lang === "zh" || typeof raw !== "string" || !/[\u4e00-\u9fff]/.test(raw)) return raw;
    const leading = raw.match(/^\s*/)[0];
    const trailing = raw.match(/\s*$/)[0];
    const trimmed = raw.slice(leading.length, raw.length - trailing.length);
    const translated = translateExactOrPattern(trimmed, lang);
    return translated === trimmed ? raw : leading + translated + trailing;
  }

  // Hop-safe reversible DOM storage
  const origZhText = new WeakMap();
  const appliedText = new WeakMap();
  const origZhAttr = new WeakMap();
  const appliedAttr = new WeakMap();
  let origDocTitle = document.title;
  let appliedDocTitle = null;
  let isApplying = false;

  function syncTextNode(node) {
    if (!node || node.nodeType !== 3) return;
    if (node.parentElement && (node.parentElement.tagName === "SCRIPT" || node.parentElement.tagName === "STYLE")) return;
    if (node.parentElement && node.parentElement.closest && node.parentElement.closest("#bb-demo-lang-pill")) return;

    const cur = node.nodeValue || "";
    const prevApplied = appliedText.get(node);
    if (cur !== prevApplied) {
      origZhText.set(node, cur);
    }
    const srcZh = origZhText.has(node) ? origZhText.get(node) : cur;

    if (currentLang === "zh") {
      appliedText.delete(node);
      if (cur !== srcZh) node.nodeValue = srcZh;
    } else {
      const next = translateStr(srcZh, currentLang);
      if (next !== srcZh) {
        appliedText.set(node, next);
        if (cur !== next) node.nodeValue = next;
      } else {
        appliedText.delete(node);
        if (cur !== srcZh) node.nodeValue = srcZh;
      }
    }
  }

  function syncElementAttrs(el) {
    if (!el || el.nodeType !== 1) return;
    if (el.id === "bb-demo-lang-pill" || (el.closest && el.closest("#bb-demo-lang-pill"))) return;

    let zhMap = origZhAttr.get(el);
    let apMap = appliedAttr.get(el);

    for (let i = 0; i < ATTRS.length; i++) {
      const attr = ATTRS[i];
      if (!el.hasAttribute(attr)) continue;
      const cur = el.getAttribute(attr);
      const prevApplied = apMap ? apMap.get(attr) : undefined;
      if (cur !== prevApplied) {
        if (!zhMap) { zhMap = new Map(); origZhAttr.set(el, zhMap); }
        zhMap.set(attr, cur);
      }
      const srcZh = zhMap && zhMap.has(attr) ? zhMap.get(attr) : cur;

      if (currentLang === "zh") {
        if (apMap) apMap.delete(attr);
        if (cur !== srcZh) el.setAttribute(attr, srcZh);
      } else {
        const next = translateStr(srcZh, currentLang);
        if (next !== srcZh) {
          if (!apMap) { apMap = new Map(); appliedAttr.set(el, apMap); }
          apMap.set(attr, next);
          if (cur !== next) el.setAttribute(attr, next);
        } else {
          if (apMap) apMap.delete(attr);
          if (cur !== srcZh) el.setAttribute(attr, srcZh);
        }
      }
    }
  }

  function syncTitle() {
    const cur = document.title;
    if (cur !== appliedDocTitle) {
      origDocTitle = cur;
    }
    const srcZh = origDocTitle || cur;
    if (currentLang === "zh") {
      appliedDocTitle = null;
      if (cur !== srcZh) document.title = srcZh;
    } else {
      const next = translateStr(srcZh, currentLang);
      if (next !== srcZh) {
        appliedDocTitle = next;
        if (cur !== next) document.title = next;
      } else {
        appliedDocTitle = null;
        if (cur !== srcZh) document.title = srcZh;
      }
    }
  }

  function applyTree(root) {
    if (!root || isApplying) return;
    isApplying = true;
    try {
      document.documentElement.lang = getLangMeta(currentLang).htmlLang;
      syncTitle();

      if (root.nodeType === 3) {
        syncTextNode(root);
        return;
      }
      if (root.nodeType === 1) {
        syncElementAttrs(root);
      }

      const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, null);
      let node = walker.nextNode();
      while (node) {
        if (node.nodeType === 3) syncTextNode(node);
        else if (node.nodeType === 1) syncElementAttrs(node);
        node = walker.nextNode();
      }
    } finally {
      isApplying = false;
    }
  }

  if (DEMO_ID === "03-shadow-puppet-stage" && typeof CanvasRenderingContext2D !== "undefined") {
    const origFillText = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (text, x, y, maxWidth) {
      let outText = text;
      if (currentLang !== "zh" && typeof text === "string") {
        outText = translateStr(text, currentLang);
      }
      if (arguments.length >= 4) {
        return origFillText.call(this, outText, x, y, maxWidth);
      }
      return origFillText.call(this, outText, x, y);
    };
  }

  // Standalone floating flag dropdown (only outside Theater iframe)
  let pillWrap = null;
  let pillTrigger = null;
  let pillMenu = null;

  function updateStandaloneDropdown() {
    if (!pillWrap || !pillTrigger || !pillMenu) return;
    const meta = getLangMeta(currentLang);
    const flagEl = pillTrigger.querySelector("[data-bb-flag]");
    const nameEl = pillTrigger.querySelector("[data-bb-name]");
    if (flagEl) flagEl.innerHTML = meta.flagSvg;
    if (nameEl) nameEl.textContent = meta.label;

    pillMenu.querySelectorAll("[data-bb-lang]").forEach((opt) => {
      const active = opt.getAttribute("data-bb-lang") === meta.code;
      opt.style.background = active ? "#FFE135" : "transparent";
      opt.style.color = active ? "#111214" : "#F4F4F5";
      opt.style.fontWeight = active ? "700" : "600";
      opt.setAttribute("aria-selected", String(active));
    });
  }

  function closeStandaloneMenu() {
    if (!pillMenu || !pillTrigger || pillMenu.hidden) return;
    pillMenu.hidden = true;
    pillTrigger.setAttribute("aria-expanded", "false");
    const caret = pillTrigger.querySelector("[data-bb-caret]");
    if (caret) caret.style.transform = "";
  }

  function mountStandaloneDropdown() {
    if (window.self !== window.top || pillWrap || !document.body) return;
    const isBottomRight =
      DEMO_ID === "09-vinyl-curio-physics-desk" ||
      DEMO_ID === "08-four-seasons-window-slider";

    pillWrap = document.createElement("div");
    pillWrap.id = "bb-demo-lang-pill";
    Object.assign(pillWrap.style, {
      position: "fixed",
      right: "14px",
      top: isBottomRight ? "auto" : "14px",
      bottom: isBottomRight ? "52px" : "auto",
      zIndex: "9999",
      display: "inline-flex",
      fontFamily: "system-ui, -apple-system, sans-serif"
    });

    pillTrigger = document.createElement("button");
    pillTrigger.type = "button";
    pillTrigger.setAttribute("aria-haspopup", "listbox");
    pillTrigger.setAttribute("aria-expanded", "false");
    pillTrigger.setAttribute("aria-label", "选择语言 / Select Language");
    Object.assign(pillTrigger.style, {
      display: "inline-flex",
      alignItems: "center",
      gap: "6px",
      height: "30px",
      padding: "0 9px",
      borderRadius: "999px",
      border: "1px solid rgba(255,255,255,0.24)",
      background: "rgba(15, 17, 22, 0.84)",
      backdropFilter: "blur(10px)",
      WebkitBackdropFilter: "blur(10px)",
      color: "#F4F4F5",
      fontSize: "11.5px",
      fontWeight: "600",
      cursor: "pointer",
      whiteSpace: "nowrap",
      boxShadow: "0 6px 18px rgba(0,0,0,0.32)"
    });
    pillTrigger.innerHTML =
      '<span data-bb-flag style="display:inline-flex;align-items:center;border-radius:2px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,0.22);"></span>' +
      '<span data-bb-name></span>' +
      '<span data-bb-caret style="font-size:9px;opacity:.7;transition:transform .14s ease;">▾</span>';

    pillMenu = document.createElement("div");
    pillMenu.setAttribute("role", "listbox");
    pillMenu.hidden = true;
    Object.assign(pillMenu.style, {
      position: "absolute",
      right: "0",
      top: isBottomRight ? "auto" : "calc(100% + 6px)",
      bottom: isBottomRight ? "calc(100% + 6px)" : "auto",
      minWidth: "100%",
      width: "max-content",
      padding: "4px",
      borderRadius: "8px",
      border: "1px solid rgba(255,255,255,0.2)",
      background: "rgba(16, 18, 24, 0.96)",
      backdropFilter: "blur(14px)",
      WebkitBackdropFilter: "blur(14px)",
      boxShadow: "0 12px 28px rgba(0,0,0,0.48)",
      display: "flex",
      flexDirection: "column",
      gap: "2px"
    });
    // hidden attribute needs explicit override for flex display
    const syncHiddenDisplay = () => {
      pillMenu.style.display = pillMenu.hidden ? "none" : "flex";
    };
    syncHiddenDisplay();

    pillMenu.innerHTML = LANG_OPTIONS.map(
      (opt) =>
        `<button type="button" role="option" data-bb-lang="${opt.code}" aria-selected="false" ` +
        'style="display:flex;align-items:center;gap:7px;width:100%;padding:5px 8px;border:0;border-radius:4px;' +
        'background:transparent;color:#F4F4F5;font-size:11.5px;font-weight:600;cursor:pointer;white-space:nowrap;text-align:left;">' +
        `<span style="display:inline-flex;align-items:center;border-radius:2px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,0.2);">${opt.flagSvg}</span>` +
        `<span>${opt.label}</span></button>`
    ).join("");

    pillTrigger.addEventListener("click", (e) => {
      e.stopPropagation();
      pillMenu.hidden = !pillMenu.hidden;
      syncHiddenDisplay();
      pillTrigger.setAttribute("aria-expanded", String(!pillMenu.hidden));
      const caret = pillTrigger.querySelector("[data-bb-caret]");
      if (caret) caret.style.transform = pillMenu.hidden ? "" : "rotate(180deg)";
    });

    pillMenu.addEventListener("click", (e) => {
      const opt = e.target.closest("[data-bb-lang]");
      if (!opt) return;
      setLang(opt.getAttribute("data-bb-lang"), { updateUrl: true });
      pillMenu.hidden = true;
      syncHiddenDisplay();
      pillTrigger.setAttribute("aria-expanded", "false");
      const caret = pillTrigger.querySelector("[data-bb-caret]");
      if (caret) caret.style.transform = "";
    });

    document.addEventListener("pointerdown", (e) => {
      if (!pillWrap.contains(e.target) && !pillMenu.hidden) {
        pillMenu.hidden = true;
        syncHiddenDisplay();
        pillTrigger.setAttribute("aria-expanded", "false");
        const caret = pillTrigger.querySelector("[data-bb-caret]");
        if (caret) caret.style.transform = "";
      }
    });

    pillWrap.appendChild(pillTrigger);
    pillWrap.appendChild(pillMenu);
    document.body.appendChild(pillWrap);
    updateStandaloneDropdown();
  }

  function setLang(next, opts = {}) {
    const normalized = normalizeLang(next) || "zh";
    if (normalized === currentLang && !opts.force) {
      updateStandaloneDropdown();
      return currentLang;
    }
    currentLang = normalized;
    if (!opts.skipPersist) {
      try { localStorage.setItem(STORAGE_KEY, currentLang); } catch (_) {}
    }
    if (opts.updateUrl && window.self === window.top) {
      try {
        const url = new URL(window.location.href);
        url.searchParams.set("lang", currentLang);
        history.replaceState(null, "", url.toString());
      } catch (_) {}
    }
    if (document.body) {
      applyTree(document.body);
    } else {
      syncTitle();
      document.documentElement.lang = getLangMeta(currentLang).htmlLang;
    }
    updateStandaloneDropdown();
    return currentLang;
  }

  const observer = new MutationObserver((mutations) => {
    if (isApplying) return;
    isApplying = true;
    try {
      for (let i = 0; i < mutations.length; i++) {
        const m = mutations[i];
        if (m.type === "characterData") {
          syncTextNode(m.target);
        } else if (m.type === "attributes") {
          syncElementAttrs(m.target);
        } else if (m.type === "childList") {
          for (let j = 0; j < m.addedNodes.length; j++) {
            const added = m.addedNodes[j];
            if (added.nodeType === 3) {
              syncTextNode(added);
            } else if (added.nodeType === 1) {
              syncElementAttrs(added);
              const w = document.createTreeWalker(added, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, null);
              let cur = w.nextNode();
              while (cur) {
                if (cur.nodeType === 3) syncTextNode(cur);
                else if (cur.nodeType === 1) syncElementAttrs(cur);
                cur = w.nextNode();
              }
            }
          }
        }
      }
      syncTitle();
    } finally {
      isApplying = false;
    }
  });

  function mountDemoXBadge() {
    if (!document.body || document.getElementById("bb-demo-x-badge")) return;
    const LIGHT_DEMOS = new Set([
      "15-teapot-infinite-zoom",
      "06-pop-up-origami-book",
      "05-living-svg-jazz-poster",
      "13-watertown-isometric-builder",
      "11-misty-tea-parallax-scroll",
      "07-camera-projection-papercraft"
    ]);
    const isLight = LIGHT_DEMOS.has(DEMO_ID);
    const isPapercraft = DEMO_ID === "07-camera-projection-papercraft";
    const isLantern = DEMO_ID === "14-lantern-night-relight";

    if (!document.getElementById("bb-demo-x-style")) {
      const style = document.createElement("style");
      style.id = "bb-demo-x-style";
      style.textContent =
        "#bb-demo-x-badge{" +
        "position:fixed;right:14px;bottom:14px;z-index:9998;" +
        "display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 10px 0 9px;" +
        "border-radius:999px;text-decoration:none;white-space:nowrap;" +
        "font:600 11.5px/1 'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,system-ui,sans-serif;" +
        "letter-spacing:0.01em;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);" +
        "transition:transform .16s ease,background .16s ease,border-color .16s ease,color .16s ease,box-shadow .16s ease;" +
        "}" +
        "#bb-demo-x-badge[data-theme='dark']{" +
        "background:rgba(14,16,22,0.74);color:rgba(244,244,245,0.88);" +
        "border:1px solid rgba(255,255,255,0.18);box-shadow:0 6px 18px rgba(0,0,0,0.34);" +
        "}" +
        "#bb-demo-x-badge[data-theme='dark']:hover{" +
        "transform:translateY(-1px);background:rgba(14,16,22,0.92);color:#FFE135;" +
        "border-color:rgba(255,225,53,0.72);box-shadow:0 8px 22px rgba(0,0,0,0.48);" +
        "}" +
        "#bb-demo-x-badge[data-theme='light']{" +
        "background:rgba(250,248,241,0.84);color:#111214;" +
        "border:1px solid rgba(17,18,20,0.2);box-shadow:0 6px 18px rgba(17,18,20,0.12);" +
        "}" +
        "#bb-demo-x-badge[data-theme='light']:hover{" +
        "transform:translateY(-1px);background:#111214;color:#FFE135;" +
        "border-color:#111214;box-shadow:0 8px 22px rgba(17,18,20,0.22);" +
        "}" +
        "#bb-demo-x-badge svg{display:block;width:12px;height:12px;flex-shrink:0;}" +
        "#bb-demo-x-badge .bb-x-arr{font-size:10.5px;opacity:0.65;}" +
        "#bb-demo-x-badge:hover .bb-x-arr{opacity:1;}" +
        "@media (max-width:520px){" +
        "#bb-demo-x-badge{right:10px;bottom:10px;height:26px;padding:0 8px;gap:5px;font-size:10.5px;}" +
        "#bb-demo-x-badge .bb-x-arr{display:none;}" +
        "}";
      document.head.appendChild(style);
    }

    if (isLantern) {
      const hint = document.querySelector(".hint-badge");
      if (hint) hint.style.bottom = "56px";
    }

    const link = document.createElement("a");
    link.id = "bb-demo-x-badge";
    link.href = "https://x.com/Fancyfreer";
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.setAttribute("data-theme", isLight ? "light" : "dark");
    link.setAttribute("aria-label", "Creator @Fancyfreer on X · 作者 X 主页");
    link.title = "@Fancyfreer on X";
    if (isPapercraft) {
      link.style.bottom = "116px";
      link.style.right = "18px";
    }
    link.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" fill="currentColor"/></svg>' +
      '<span>@Fancyfreer</span>' +
      '<span class="bb-x-arr" aria-hidden="true">↗</span>';

    ["pointerdown", "pointerup", "mousedown", "touchstart", "touchend", "wheel", "click"].forEach((ev) => {
      link.addEventListener(ev, (e) => e.stopPropagation());
    });

    document.body.appendChild(link);
  }

  function boot() {
    if (document.body) {
      applyTree(document.body);
      mountStandaloneDropdown();
      mountDemoXBadge();
    }
    observer.observe(document.documentElement, {
      childList: true,
      characterData: true,
      subtree: true,
      attributes: true,
      attributeFilter: ATTRS
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }

  window.addEventListener("message", (e) => {
    if (e.data && e.data.type === "bb:lang" && e.data.lang) {
      setLang(e.data.lang);
    }
    if (e.data && e.data.type === "bb:teardown") {
      silenceAllDemoAudio();
    }
  });

  window.addEventListener("storage", (e) => {
    if (e.key === STORAGE_KEY && e.newValue) {
      const next = normalizeLang(e.newValue);
      if (next && next !== currentLang) {
        setLang(next, { skipPersist: true });
      }
    }
  });

  window.BBDemoI18n = {
    getLang: () => currentLang,
    getLanguages: () => LANG_OPTIONS,
    setLang,
    translateStr,
    dict: rawEntry
  };
})();
