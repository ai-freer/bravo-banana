/**
 * Bravo Banana — 6-Language (zh / en / ja / ko / es / fr) Store & Vector Flag Registry
 */
(function () {
  const STORAGE_KEY = "bb_lang";

  const LANG_OPTIONS = [
    {
      code: "zh",
      htmlLang: "zh-CN",
      label: "简体中文",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#DE2910"/>' +
        '<polygon points="4.2,2.1 4.8,3.9 6.7,3.9 5.2,5 5.8,6.8 4.2,5.7 2.6,6.8 3.2,5 1.7,3.9 3.6,3.9" fill="#FFDE00"/>' +
        '<circle cx="8.2" cy="2.3" r="0.65" fill="#FFDE00"/>' +
        '<circle cx="9.6" cy="3.6" r="0.65" fill="#FFDE00"/>' +
        '<circle cx="9.6" cy="5.5" r="0.65" fill="#FFDE00"/>' +
        '<circle cx="8.2" cy="6.8" r="0.65" fill="#FFDE00"/>' +
        "</svg>"
    },
    {
      code: "en",
      htmlLang: "en",
      label: "English",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFF"/>' +
        '<path d="M0 1h20M0 3h20M0 5h20M0 7h20M0 9h20M0 11h20M0 13h20" stroke="#B22234" stroke-width="1.15"/>' +
        '<rect width="9.5" height="7.6" fill="#3C3B6E"/>' +
        '<g fill="#FFF">' +
        '<circle cx="2" cy="1.8" r="0.55"/><circle cx="4.8" cy="1.8" r="0.55"/><circle cx="7.5" cy="1.8" r="0.55"/>' +
        '<circle cx="3.4" cy="3.8" r="0.55"/><circle cx="6.2" cy="3.8" r="0.55"/>' +
        '<circle cx="2" cy="5.8" r="0.55"/><circle cx="4.8" cy="5.8" r="0.55"/><circle cx="7.5" cy="5.8" r="0.55"/>' +
        "</g></svg>"
    },
    {
      code: "ja",
      htmlLang: "ja",
      label: "日本語",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFFFFF"/>' +
        '<circle cx="10" cy="7" r="4" fill="#BC002D"/>' +
        "</svg>"
    },
    {
      code: "ko",
      htmlLang: "ko",
      label: "한국어",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#FFFFFF"/>' +
        '<g transform="translate(10 7)">' +
        '<path d="M-3.3,0 A3.3,3.3 0 0,1 3.3,0 A1.65,1.65 0 0,1 0,0 A1.65,1.65 0 0,0 -3.3,0 Z" fill="#CD2E3A"/>' +
        '<path d="M3.3,0 A3.3,3.3 0 0,1 -3.3,0 A1.65,1.65 0 0,1 0,0 A1.65,1.65 0 0,0 3.3,0 Z" fill="#0047A0"/>' +
        "</g>" +
        '<g stroke="#111" stroke-width="0.85">' +
        '<path d="M3.1,4.3 L4.9,2.1 M4.1,5.1 L5.9,2.9 M5.1,5.9 L6.9,3.7"/>' +
        '<path d="M13.1,3.7 L14.9,5.9 M14.1,2.9 L15.9,5.1 M15.1,2.1 L16.9,4.3"/>' +
        '<path d="M3.1,9.7 L4.9,11.9 M4.1,8.9 L5.9,11.1 M5.1,8.1 L6.9,10.3"/>' +
        '<path d="M13.1,10.3 L14.9,8.1 M14.1,11.1 L15.9,8.9 M15.1,11.9 L16.9,9.7"/>' +
        "</g></svg>"
    },
    {
      code: "es",
      htmlLang: "es",
      label: "Español",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="20" height="14" rx="1.5" fill="#AA151B"/>' +
        '<rect y="3.5" width="20" height="7" fill="#F1BF00"/>' +
        '<rect x="4.2" y="5" width="2.4" height="3.6" rx="0.6" fill="#AA151B"/>' +
        '<circle cx="5.4" cy="4.6" r="0.8" fill="#AA151B"/>' +
        "</svg>"
    },
    {
      code: "fr",
      htmlLang: "fr",
      label: "Français",
      flagSvg:
        '<svg viewBox="0 0 20 14" width="18" height="13" aria-hidden="true">' +
        '<rect width="6.7" height="14" fill="#002395"/>' +
        '<rect x="6.7" width="6.6" height="14" fill="#FFFFFF"/>' +
        '<rect x="13.3" width="6.7" height="14" fill="#ED2939"/>' +
        "</svg>"
    }
  ];

  const VALID_LANGS = new Set(LANG_OPTIONS.map((l) => l.code));

  const ROADMAP_SLOTS = {
    zh: [
      { num: "#06", family: "I · 空间与光影", title: "3D 立体折纸绘本", desc: "围绕折痕轴的铰链动力学，翻页瞬间多层镂空插画立体弹起。" },
      { num: "#07", family: "I · 空间与光影", title: "单图提灯夜游重打光", desc: "Depth + Normal 实时点光源追光，微角度视差浮雕画廊。" },
      { num: "#08", family: "I · 空间与光影", title: "白模相机投射 3D 舞台", desc: "极简 3D 白模锚定手绘贴图再投射回几何体，支持大幅环绕运镜。" },
      { num: "#09", family: "II · 拆层与叙事", title: "多幕 2.5D 滚动视差故事", desc: "6 层全画幅对齐透明前景+补底远景，随滚轮演绎多幕电影叙事。" },
      { num: "#10", family: "II · 拆层与叙事", title: "2.5D 皮影关节木偶舞台", desc: "头身臂衣摆分件补齐，正弦呼吸与风阻物理驱动 60fps 互动皮影。" },
      { num: "#11", family: "III · 触感与表面", title: "2D 物理微缩奇物玩具盒", desc: "批量透明 PNG 自动提取 Alpha 碰撞轮廓，喂给物理引擎拖拽把玩。" },
      { num: "#12", family: "III · 触感与表面", title: "昼夜四季无级滑块画卷", desc: "机位锁死的晨雾/烈日/晚霞/冬雪多态加亮遮罩渐变融合。" },
      { num: "#13", family: "IV · 语义与建造", title: "锈湖风局部手术刀密室", desc: "硬蒙版定向改图与热区 JSON 同步生成，零走样点选解谜。" },
      { num: "#14", family: "IV · 语义与建造", title: "等轴测微缩沙盘造景器", desc: "14 图锁定 30° 机位批量生成模块化地块，网页实时拼搭江南水院。" },
      { num: "#15", family: "V · 矢量与尺度", title: "一笔生长活体矢量海报", desc: "svg_layering 分层可编辑 SVG，支持笔顺描线生长、改字与音频律动。" }
    ],
    en: [
      { num: "#06", family: "I · Space & Light", title: "3D Pop-Up Book", desc: "Crease-hinge kinematics that unfurl multi-tier cut-paper illustrations as pages open." },
      { num: "#07", family: "I · Space & Light", title: "Night Lantern Relighting", desc: "Depth + Normal real-time point-light tracking with subtle parallax relief." },
      { num: "#08", family: "I · Space & Light", title: "White-Model Camera Projection", desc: "Minimal 3D proxy geometry anchored with hand-painted textures for wide orbit shots." },
      { num: "#09", family: "II · Layers & Narrative", title: "Five-Act 2.5D Parallax Handscroll", desc: "Six aligned foreground RGBA planes + inpainted vistas driven by scroll." },
      { num: "#10", family: "II · Layers & Narrative", title: "2.5D Articulated Shadow Puppet", desc: "Modular head, torso, and limb cutouts with sine breathing and wind physics at 60fps." },
      { num: "#11", family: "III · Surface & Tactility", title: "2D Physics Curio Sandbox", desc: "Auto-extracted Alpha collision hulls for draggable rigid-body desktop curios." },
      { num: "#12", family: "III · Surface & Tactility", title: "Four Seasons Continuum Slider", desc: "Camera-locked dawn, noon, dusk, and snow states blended via physical light masks." },
      { num: "#13", family: "IV · Semantics & Structure", title: "Zero-Drift Forensic Anomaly Study", desc: "Surgical hard masks and aligned region JSON for pixel-locked anomaly hunting." },
      { num: "#14", family: "IV · Semantics & Structure", title: "Isometric Diorama Builder", desc: "Camera-locked 30° modular tiles assembled live into a waterside courtyard." },
      { num: "#15", family: "V · Vector & Scale", title: "Self-Drawing Vector Poster", desc: "Layered editable SVG with path-draw growth, live typography, and audio reactivity." }
    ],
    ja: [
      { num: "#06", family: "I · 空間と光影", title: "3D 飛び出す仕掛け絵本", desc: "折り目ヒンジの連動機構で、ページを開く瞬間に多層切り絵が立体的に立ち上がる。" },
      { num: "#07", family: "I · 空間と光影", title: "提灯夜行・一枚絵リライティング", desc: "Depth + Normal によるリアルタイム点光源追従と微視差レリーフ。" },
      { num: "#08", family: "I · 空間と光影", title: "白模型カメラプロジェクション", desc: "簡易3Dプロキシに手描きテクスチャを投影し、ダイナミックな回り込みを実現。" },
      { num: "#09", family: "II · レイヤーと物語", title: "五幕 2.5D パララックス絵巻", desc: "全画面整合の6層透過レイヤーがスクロールに応じて奥行きある物語を紡ぐ。" },
      { num: "#10", family: "II · レイヤーと物語", title: "2.5D 関節可動・影絵芝居", desc: "頭部・胴体・袖の分割パーツを正弦波呼吸と風揺れ物理で60fps駆動。" },
      { num: "#11", family: "III · 質感と触覚", title: "2D 物理ミニチュア骨董机", desc: "透過PNGからAlpha輪郭を自動抽出し、剛体物理で掴んで遊べるトイボックス。" },
      { num: "#12", family: "III · 質感と触覚", title: "四季・昼夜シームレス窓", desc: "カメラ固定の朝霧・夏雨・紅葉・雪夜を物理マスクで無段階ブレンド。" },
      { num: "#13", family: "IV · 意味論と構造", title: "ゼロドリフト局所改変・鑑定室", desc: "ハードマスクによる局所描き換えと領域JSONでピクセル単位の異変を検証。" },
      { num: "#14", family: "IV · 意味論と構造", title: "アイソメトリック水郷箱庭", desc: "30°カメラ固定のタイル群をリアルタイムに組み上げる江南水郷ジオラマ。" },
      { num: "#15", family: "V · ベクターと尺度", title: "一筆成長ライブSVGポスター", desc: "編集可能な階層SVGでストローク描画・リアルタイム改字・音連動を実現。" }
    ],
    ko: [
      { num: "#06", family: "I · 공간과 빛", title: "3D 팝업 종이공예 책", desc: "접힘 힌지 운동학으로 책장을 펼치면 다층 절지 일러스트가 입체로 솟아오릅니다." },
      { num: "#07", family: "I · 공간과 빛", title: "등불 야행 단일 이미지 재조명", desc: "Depth + Normal 실시간 점광원 추적과 미세 시차 부조 갤러리." },
      { num: "#08", family: "I · 공간과 빛", title: "백색 모델 카메라 투영 무대", desc: "간단한 3D 프록시에 손그림 텍스처를 투영해 자유로운 궤도 카메라 이동 구현." },
      { num: "#09", family: "II · 레이어와 서사", title: "5막 2.5D 패럴랙스 두루마리", desc: "정밀 정렬된 6층 RGBA 전경이 스크롤에 맞춰 입체적인 산수 서사를 펼칩니다." },
      { num: "#10", family: "II · 레이어와 서사", title: "2.5D 관절 그림자 인형극", desc: "분리된 신체 파츠와 사인 호흡·풍압 물리가 60fps 그림자극을 구동합니다." },
      { num: "#11", family: "III · 질감과 촉각", title: "2D 물리 미니어처 소품함", desc: "투명 PNG의 Alpha 충돌 윤곽을 자동 추출해 드래그·투척 가능한 물리 토이박스." },
      { num: "#12", family: "III · 질감과 촉각", title: "사계절 주야 연속 슬라이더", desc: "고정 구도의 춘·하·추·동 장면을 물리 광원 마스크로 매끄럽게 블렌딩." },
      { num: "#13", family: "IV · 의미와 구조", title: "제로 드리프트 정밀 감식실", desc: "하드 마스크 국부 변형과 정렬 JSON으로 오차 없는 이상 징후 탐색." },
      { num: "#14", family: "IV · 의미와 구조", title: "아이소메트릭 수향 정원 빌더", desc: "30° 고정 모듈 타일을 6×6 보드 위에서 실시간으로 조립하는 강남 수향 디오라마." },
      { num: "#15", family: "V · 벡터와 스케일", title: "실시간 드로잉 SVG 포스터", desc: "레이어별 편집 가능한 SVG로 획 성장, 라이브 타이포, 오디오 공명을 구현." }
    ],
    es: [
      { num: "#06", family: "I · Espacio y Luz", title: "Libro Pop-Up 3D", desc: "Cinemática de bisagras en pliegue que despliega capas troqueladas al abrir el libro." },
      { num: "#07", family: "I · Espacio y Luz", title: "Reiluminación Nocturna con Farol", desc: "Seguimiento puntual en tiempo real con Depth + Normal y relieve por paralaje." },
      { num: "#08", family: "I · Espacio y Luz", title: "Proyección de Cámara sobre Maqueta", desc: "Geometría 3D mínima anclada con texturas pintadas a mano para órbitas amplias." },
      { num: "#09", family: "II · Capas y Narrativa", title: "Rollo Paisajístico 2.5D en 5 Actos", desc: "Seis planos RGBA alineados que cobran vida y profundidad al desplazarse." },
      { num: "#10", family: "II · Capas y Narrativa", title: "Teatro de Sombras Articulado 2.5D", desc: "Piezas de cuero calado con respiración sinusoidal y física de viento a 60 fps." },
      { num: "#11", family: "III · Superficie y Tacto", title: "Mesa Física 2D de Curiosidades", desc: "Contornos alfa extraídos automáticamente para lanzar y girar objetos rígidos." },
      { num: "#12", family: "III · Superficie y Tacto", title: "Deslizador Continuo de Cuatro Estaciones", desc: "Estados estacionales bloqueados a cámara fundidos mediante máscaras físicas." },
      { num: "#13", family: "IV · Semántica y Estructura", title: "Estudio Forense Cero-Deriva", desc: "Máscaras quirúrgicas rígidas y JSON de regiones para detectar anomalías exactas." },
      { num: "#14", family: "IV · Semántica y Estructura", title: "Constructor Isométrico de Patio", desc: "Losetas modulares a 30° ensambladas en vivo sobre una cuadrícula fluvial." },
      { num: "#15", family: "V · Vector y Escala", title: "Póster Vectorial SVG Vivo", desc: "SVG por capas editable con dibujo progresivo de trazos, texto vivo y audio FFT." }
    ],
    fr: [
      { num: "#06", family: "I · Espace & Lumière", title: "Livre Pop-Up 3D", desc: "Cinématique à charnières plissées qui déploie les découpes papier à l'ouverture." },
      { num: "#07", family: "I · Espace & Lumière", title: "Rééclairage Nocturne à la Lanterne", desc: "Source ponctuelle temps réel sur cartes Depth + Normal avec léger parallaxe." },
      { num: "#08", family: "I · Espace & Lumière", title: "Projection Caméra sur Maquette", desc: "Géométrie 3D minimaliste habillée de textures peintes pour des travellings fluides." },
      { num: "#09", family: "II · Couches & Récit", title: "Rouleau Parallaxe 2.5D en 5 Actes", desc: "Six plans RGBA alignés qui s'animent en profondeur au fil du défilement." },
      { num: "#10", family: "II · Couches & Récit", title: "Théâtre d'Ombres Articulé 2.5D", desc: "Segments de cuir ajouré animés par respiration sinusoïdale et physique du vent à 60 fps." },
      { num: "#11", family: "III · Surface & Tactilité", title: "Bureau Physique 2D & Curiosités", desc: "Contours alpha extraits automatiquement pour saisir et lancer des objets rigides." },
      { num: "#12", family: "III · Surface & Tactilité", title: "Fenêtre Continuum Quatre Saisons", desc: "Saisons à cadrage verrouillé fondues en temps réel par masques de lumière." },
      { num: "#13", family: "IV · Sémantique & Structure", title: "Cabinet Forensique Zéro-Dérive", desc: "Masques chirurgicaux stricts et JSON aligné pour traquer des anomalies au pixel près." },
      { num: "#14", family: "IV · Sémantique & Structure", title: "Diorama Isométrique Fluvial", desc: "Tuiles modulaires à 30° assemblées en direct sur une grille de cour d'eau." },
      { num: "#15", family: "V · Vecteur & Échelle", title: "Affiche Vectorielle SVG Vivante", desc: "SVG multicouche éditable avec tracé progressif, typographie live et réactivité audio." }
    ]
  };

  const UI_STRINGS = {
    zh: {
      docTitle: "Bravo Banana // Interactive Banana 3 Lab",
      tagline: "Banana 3 结构化视觉能力 · 可把玩交互卡带聚合站",
      specStamp: (count) => `${count} 款在线卡带 · 15 种交互范式 · 0 视频`,
      peelPreviewTitle: "在画廊卡片上直接预览 Banana 3 底牌资产",
      peelPreviewOn: "🍌 底牌预览 · 开",
      peelPreviewOff: "🍌 底牌预览 · 关",
      langSwitchAria: "选择语言 / Select Language",
      filterAria: "Banana 3 能力象限筛选",
      families: {
        all: "全部",
        spatial: "I · 空间与光影",
        layers: "II · 拆层与叙事",
        tactile: "III · 触感与表面",
        semantic: "IV · 语义与建造",
        vector: "V · 矢量与尺度"
      },
      labChip: "外潮玩画廊 × 内自适应剧场",
      labNote: "点开卡带进入沉浸舞台，舞台底色随作品光学气质自动切换（暗房 / 工作室 / 宣纸）",
      gridAria: "首批首发镇馆作品卡带",
      cardOpenAria: (title) => `打开 ${title}`,
      peelModeLayers: "分层堆栈",
      peelModeChannels: "多通道底牌",
      cardAssetsCount: (n) => `${n} 项素材`,
      playBtn: "进入剧场 ▶",
      peelSmBtn: "🍌 看底牌",
      loadError: (msg) => `加载卡带索引失败：${msg}`,
      roadmapAria: "其余 10 种 Banana 3 玩法预留卡槽",
      roadmapKicker: "卡带扩展槽位 · #06 – #15",
      roadmapTitle: "其余 10 个待插卡槽蓝图（随时按 DEMO_SPEC.md 扩展上架）",
      roadmapCollapse: "收起蓝图",
      roadmapExpand: "展开蓝图",
      roadmapBadge: "待插蓝图",
      footerBrand: "BRAVO BANANA LAB // 零框架原生交互卡带实验站",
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
      peelKicker: "🍌 底牌解剖台 // 素材拆解",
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
      tagline: "Structured Visuals from Banana 3 · A Playable Cartridge Lab",
      specStamp: (count) => `${count} LIVE CARTRIDGES · 15 PATTERNS · 0 VIDEO`,
      peelPreviewTitle: "Preview Banana 3 raw structural assets directly on gallery cards",
      peelPreviewOn: "🍌 PEEL PREVIEW · ON",
      peelPreviewOff: "🍌 PEEL PREVIEW · OFF",
      langSwitchAria: "Select Language",
      filterAria: "Filter by Banana 3 capability family",
      families: {
        all: "ALL",
        spatial: "I · Space & Light",
        layers: "II · Layers & Narrative",
        tactile: "III · Surface & Tactility",
        semantic: "IV · Semantics & Structure",
        vector: "V · Vector & Scale"
      },
      labChip: "POP GALLERY × ADAPTIVE STAGE",
      labNote: "Insert any cartridge to enter the stage — lighting and backdrop adapt to each piece's optical character (Darkroom · Atelier · Xuan Paper)",
      gridAria: "Interactive Cartridge Gallery",
      cardOpenAria: (title) => `Open ${title}`,
      peelModeLayers: "LAYER STACK",
      peelModeChannels: "CHANNEL ASSETS",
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
      footerBrand: "BRAVO BANANA LAB // ZERO-FRAMEWORK CARTRIDGE SHELL",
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
    },
    ja: {
      docTitle: "Bravo Banana // インタラクティブ Banana 3 ラボ",
      tagline: "Banana 3 構造化ビジュアル · 触って遊べるカセット展示ラボ",
      specStamp: (count) => `稼働カセット ${count} · 15 パターン · 動画 0`,
      peelPreviewTitle: "ギャラリーカード上で Banana 3 の構造素材を直接プレビュー",
      peelPreviewOn: "🍌 素材プレビュー · ON",
      peelPreviewOff: "🍌 素材プレビュー · OFF",
      langSwitchAria: "言語を選択",
      filterAria: "Banana 3 機能ファミリーで絞り込む",
      families: {
        all: "すべて",
        spatial: "I · 空間と光影",
        layers: "II · レイヤーと物語",
        tactile: "III · 質感と触覚",
        semantic: "IV · 意味論と構造",
        vector: "V · ベクターと尺度"
      },
      labChip: "トイギャラリー × 適応ステージ",
      labNote: "カセットを開くと作品の光学特性に合わせて舞台背景が切り替わります（暗室 · アトリエ · 和紙）",
      gridAria: "インタラクティブ・カセットギャラリー",
      cardOpenAria: (title) => `${title} を開く`,
      peelModeLayers: "レイヤースタック",
      peelModeChannels: "チャンネル素材",
      cardAssetsCount: (n) => `素材 ${n} 点`,
      playBtn: "ステージへ ▶",
      peelSmBtn: "🍌 素材解剖",
      loadError: (msg) => `カセット目録の読み込みに失敗しました: ${msg}`,
      roadmapAria: "拡張カセットスロット設計図",
      roadmapKicker: "拡張カセットスロット · #06 – #15",
      roadmapTitle: "拡張カセット・ブループリント（DEMO_SPEC.md で追加可能）",
      roadmapCollapse: "設計図を閉じる",
      roadmapExpand: "設計図を開く",
      roadmapBadge: "設計図",
      footerBrand: "BRAVO BANANA LAB // ゼロフレームワーク・カセットシェル",
      footerShortcutsHtml: '<kbd>P</kbd> で素材を分解表示 · <kbd>Esc</kbd> でギャラリーへ戻る',
      backBtnHtml: '← ギャラリー <kbd>Esc</kbd>',
      backBtnTitle: "ギャラリーへ戻る (Esc)",
      defaultAmbience: "適応ステージ",
      ambienceGroupAria: "ステージ背景プレビュー",
      ampAuto: "推奨",
      ampAutoTitle: "作品推奨のステージ背景",
      ampDark: "暗室",
      ampDarkTitle: "純黒暗室背景で比較",
      ampLight: "明紙",
      ampLightTitle: "明るい和紙・スタジオ背景で比較",
      peelBtnClosedHtml: '🍌 Peel 素材を見る <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> 素材を閉じる ✓ <kbd>P</kbd>',
      peelBtnTitle: "Banana 3 の構造素材を解剖表示 (P)",
      standaloneBtn: "↗ 別タブで開く",
      standaloneBtnTitle: "この作品を新しいタブで単独起動",
      stageFrameTitle: "インタラクティブ作品ステージ",
      peelDrawerAria: "🍌 Peel 素材アナトミー",
      peelKicker: "🍌 素材アナトミー // 構造分解",
      peelDefaultHeadline: "素材構成",
      peelCloseAria: "アナトミードロワーを閉じる",
      dockPrev: "← 前へ",
      dockNext: "次へ →",
      dockStripAria: "カセット高速切替",
      layerSpreadLabel: "3D レイヤー展開間隔",
      layerSpreadAria: "3D レイヤー展開間隔を調整",
      leftChannelAria: "左側の比較チャンネル",
      rightChannelAria: "右側の比較チャンネル",
      stageFitPrefix: "舞台背景フィット",
      tabChannels: "⇄ スプリット比較",
      tabLayers: "🥞 3D 分解スタック"
    },
    ko: {
      docTitle: "Bravo Banana // 인터랙티브 Banana 3 랩",
      tagline: "Banana 3 구조화 비주얼 · 만지고 노는 인터랙티브 카트리지 랩",
      specStamp: (count) => `라이브 카트리지 ${count} · 15 패턴 · 영상 0`,
      peelPreviewTitle: "갤러리 카드에서 Banana 3 원본 구조 에셋 바로 미리보기",
      peelPreviewOn: "🍌 소재 미리보기 · ON",
      peelPreviewOff: "🍌 소재 미리보기 · OFF",
      langSwitchAria: "언어 선택",
      filterAria: "Banana 3 역량 패밀리 필터",
      families: {
        all: "전체",
        spatial: "I · 공간과 빛",
        layers: "II · 레이어와 서사",
        tactile: "III · 질감과 촉각",
        semantic: "IV · 의미와 구조",
        vector: "V · 벡터와 스케일"
      },
      labChip: "아트토이 갤러리 × 적응형 시어터",
      labNote: "카트리지를 열면 작품의 광학적 특성에 맞춰 무대 배경이 자동 전환됩니다 (암실 · 아틀리에 · 한지)",
      gridAria: "인터랙티브 카트리지 갤러리",
      cardOpenAria: (title) => `${title} 열기`,
      peelModeLayers: "레이어 스택",
      peelModeChannels: "채널 에셋",
      cardAssetsCount: (n) => `에셋 ${n}종`,
      playBtn: "무대 입장 ▶",
      peelSmBtn: "🍌 소재 분해",
      loadError: (msg) => `카트리지 레지스트리 로드 실패: ${msg}`,
      roadmapAria: "확장 예정 카트리지 슬롯",
      roadmapKicker: "확장 카트리지 슬롯 · #06 – #15",
      roadmapTitle: "확장 카트리지 블루프린트 (DEMO_SPEC.md로 언제든 추가)",
      roadmapCollapse: "블루프린트 접기",
      roadmapExpand: "블루프린트 펼치기",
      roadmapBadge: "블루프린트",
      footerBrand: "BRAVO BANANA LAB // 제로 프레임워크 카트리지 셸",
      footerShortcutsHtml: '<kbd>P</kbd> 키로 원본 소재 분해 · <kbd>Esc</kbd> 키로 갤러리 복귀',
      backBtnHtml: '← 갤러리 <kbd>Esc</kbd>',
      backBtnTitle: "갤러리로 돌아가기 (Esc)",
      defaultAmbience: "적응형 무대",
      ambienceGroupAria: "무대 배경 미리보기",
      ampAuto: "추천",
      ampAutoTitle: "작품 권장 무대 배경",
      ampDark: "암실",
      ampDarkTitle: "순수 암실 블랙과 비교",
      ampLight: "밝음",
      ampLightTitle: "밝은 한지/스튜디오 배경과 비교",
      peelBtnClosedHtml: '🍌 Peel 소재 분해 <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> 분해 닫기 ✓ <kbd>P</kbd>',
      peelBtnTitle: "Banana 3 원본 구조 에셋 해부 (P)",
      standaloneBtn: "↗ 새 탭으로 열기",
      standaloneBtnTitle: "새 탭에서 이 작품 단독 실행",
      stageFrameTitle: "인터랙티브 작품 무대",
      peelDrawerAria: "🍌 Peel 에셋 해부실",
      peelKicker: "🍌 소재 해부실 // 구조 에셋 분해",
      peelDefaultHeadline: "에셋 구조",
      peelCloseAria: "해부 서랍 닫기",
      dockPrev: "← 이전",
      dockNext: "다음 →",
      dockStripAria: "빠른 카트리지 전환",
      layerSpreadLabel: "3D 레이어 분해 간격",
      layerSpreadAria: "3D 레이어 분해 간격 조절",
      leftChannelAria: "왼쪽 비교 채널",
      rightChannelAria: "오른쪽 비교 채널",
      stageFitPrefix: "무대 배경 최적화",
      tabChannels: "⇄ 커튼 분할 비교",
      tabLayers: "🥞 3D 레이어 스택"
    },
    es: {
      docTitle: "Bravo Banana // Laboratorio Interactivo Banana 3",
      tagline: "Visuales Estructurados de Banana 3 · Laboratorio de Cartuchos Jugables",
      specStamp: (count) => `${count} CARTUCHOS EN VIVO · 15 PATRONES · 0 VÍDEO`,
      peelPreviewTitle: "Previsualiza los activos estructurales de Banana 3 directamente en las tarjetas",
      peelPreviewOn: "🍌 VISTA PEEL · ON",
      peelPreviewOff: "🍌 VISTA PEEL · OFF",
      langSwitchAria: "Seleccionar idioma",
      filterAria: "Filtrar por familia de capacidades Banana 3",
      families: {
        all: "TODOS",
        spatial: "I · Espacio y Luz",
        layers: "II · Capas y Narrativa",
        tactile: "III · Superficie y Tacto",
        semantic: "IV · Semántica y Estructura",
        vector: "V · Vector y Escala"
      },
      labChip: "GALERÍA POP × ESCENARIO ADAPTATIVO",
      labNote: "Abre cualquier cartucho para entrar al escenario: la luz y el fondo se adaptan al carácter óptico de cada obra (Cuarto Oscuro · Atelier · Papel Xuan)",
      gridAria: "Galería de Cartuchos Interactivos",
      cardOpenAria: (title) => `Abrir ${title}`,
      peelModeLayers: "PILA DE CAPAS",
      peelModeChannels: "CANALES BASE",
      cardAssetsCount: (n) => `${n} ACTIVOS`,
      playBtn: "Abrir Escena ▶",
      peelSmBtn: "🍌 Ver Peel",
      loadError: (msg) => `Error al cargar el registro de cartuchos: ${msg}`,
      roadmapAria: "Ranuras reservadas para futuros cartuchos",
      roadmapKicker: "RANURAS DE EXPANSIÓN · #06 – #15",
      roadmapTitle: "Planos de Cartuchos Reservados (Ampliable vía DEMO_SPEC.md)",
      roadmapCollapse: "Ocultar Planos",
      roadmapExpand: "Mostrar Planos",
      roadmapBadge: "PLANO",
      footerBrand: "BRAVO BANANA LAB // SHELL DE CARTUCHOS SIN FRAMEWORKS",
      footerShortcutsHtml: 'Pulsa <kbd>P</kbd> para abrir Peel · Pulsa <kbd>Esc</kbd> para volver a la Galería',
      backBtnHtml: '← Galería <kbd>Esc</kbd>',
      backBtnTitle: "Volver a la Galería (Esc)",
      defaultAmbience: "Escenario Adaptativo",
      ambienceGroupAria: "Vista previa del fondo escénico",
      ampAuto: "Auto",
      ampAutoTitle: "Fondo escénico recomendado",
      ampDark: "Oscuro",
      ampDarkTitle: "Comparar con cuarto oscuro puro",
      ampLight: "Claro",
      ampLightTitle: "Comparar con fondo claro de papel/atelier",
      peelBtnClosedHtml: '🍌 Peel Activos <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> Ocultar Peel ✓ <kbd>P</kbd>',
      peelBtnTitle: "Inspeccionar activos estructurales de Banana 3 (P)",
      standaloneBtn: "↗ Independiente",
      standaloneBtnTitle: "Abrir este cartucho en una nueva pestaña",
      stageFrameTitle: "Escenario Interactivo del Cartucho",
      peelDrawerAria: "🍌 Anatomía de Activos Peel",
      peelKicker: "🍌 ANATOMÍA PEEL // ACTIVOS BASE",
      peelDefaultHeadline: "Desglose de Activos",
      peelCloseAria: "Cerrar cajón Peel",
      dockPrev: "← Anterior",
      dockNext: "Siguiente →",
      dockStripAria: "Selector rápido de cartuchos",
      layerSpreadLabel: "Separación 3D de Capas",
      layerSpreadAria: "Ajustar separación 3D de capas",
      leftChannelAria: "Canal de comparación izquierdo",
      rightChannelAria: "Canal de comparación derecho",
      stageFitPrefix: "Ajuste Escénico",
      tabChannels: "⇄ Cortina Dividida",
      tabLayers: "🥞 Pila 3D de Capas"
    },
    fr: {
      docTitle: "Bravo Banana // Laboratoire Interactif Banana 3",
      tagline: "Visuels Structurés Banana 3 · Laboratoire de Cartouches Jouables",
      specStamp: (count) => `${count} CARTOUCHES ACTIVES · 15 MODÈLES · 0 VIDÉO`,
      peelPreviewTitle: "Prévisualiser les couches et canaux Banana 3 directement sur les cartes",
      peelPreviewOn: "🍌 APERÇU PEEL · ON",
      peelPreviewOff: "🍌 APERÇU PEEL · OFF",
      langSwitchAria: "Choisir la langue",
      filterAria: "Filtrer par famille de capacités Banana 3",
      families: {
        all: "TOUT",
        spatial: "I · Espace & Lumière",
        layers: "II · Couches & Récit",
        tactile: "III · Surface & Tactilité",
        semantic: "IV · Sémantique & Structure",
        vector: "V · Vecteur & Échelle"
      },
      labChip: "GALERIE POP × SCÈNE ADAPTATIVE",
      labNote: "Ouvrez une cartouche pour entrer en scène : l'éclairage et le fond s'adaptent au caractère optique de chaque œuvre (Chambre Noire · Atelier · Papier Xuan)",
      gridAria: "Galerie de Cartouches Interactives",
      cardOpenAria: (title) => `Ouvrir ${title}`,
      peelModeLayers: "PILE DE COUCHES",
      peelModeChannels: "CANAUX BRUTS",
      cardAssetsCount: (n) => `${n} COUCHES`,
      playBtn: "Entrer en Scène ▶",
      peelSmBtn: "🍌 Voir Peel",
      loadError: (msg) => `Échec du chargement du registre : ${msg}`,
      roadmapAria: "Emplacements de cartouches réservés",
      roadmapKicker: "BAIE D'EXTENSION · #06 – #15",
      roadmapTitle: "Plans de Cartouches Réservés (Extensible via DEMO_SPEC.md)",
      roadmapCollapse: "Masquer les Plans",
      roadmapExpand: "Afficher les Plans",
      roadmapBadge: "PLAN",
      footerBrand: "BRAVO BANANA LAB // SHELL DE CARTOUCHES SANS FRAMEWORK",
      footerShortcutsHtml: 'Appuyez sur <kbd>P</kbd> pour Peel · Appuyez sur <kbd>Esc</kbd> pour la Galerie',
      backBtnHtml: '← Galerie <kbd>Esc</kbd>',
      backBtnTitle: "Retour à la Galerie (Esc)",
      defaultAmbience: "Scène Adaptative",
      ambienceGroupAria: "Aperçu du fond scénique",
      ampAuto: "Auto",
      ampAutoTitle: "Fond scénique recommandé",
      ampDark: "Sombre",
      ampDarkTitle: "Comparer avec un noir chambre noire",
      ampLight: "Clair",
      ampLightTitle: "Comparer avec un fond papier / atelier clair",
      peelBtnClosedHtml: '🍌 Peel Couches <kbd>P</kbd>',
      peelBtnOpenHtml: '<span class="bb-peel-dot" aria-hidden="true"></span> Masquer Peel ✓ <kbd>P</kbd>',
      peelBtnTitle: "Inspecter les couches brutes Banana 3 (P)",
      standaloneBtn: "↗ Pleine Page",
      standaloneBtnTitle: "Ouvrir cette cartouche dans un nouvel onglet",
      stageFrameTitle: "Scène Interactive de la Cartouche",
      peelDrawerAria: "🍌 Anatomie des Couches Peel",
      peelKicker: "🍌 ANATOMIE PEEL // COUCHES BRUTES",
      peelDefaultHeadline: "Décomposition des Couches",
      peelCloseAria: "Fermer le tiroir Peel",
      dockPrev: "← Précédent",
      dockNext: "Suivant →",
      dockStripAria: "Sélecteur rapide de cartouches",
      layerSpreadLabel: "Écartement 3D des Couches",
      layerSpreadAria: "Régler l'écartement 3D des couches",
      leftChannelAria: "Canal de comparaison gauche",
      rightChannelAria: "Canal de comparaison droit",
      stageFitPrefix: "Accord Scénique",
      tabChannels: "⇄ Rideau Comparatif",
      tabLayers: "🥞 Pile 3D Éclatée"
    }
  };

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
    const normalized = normalizeLang(code) || currentLang;
    return LANG_OPTIONS.find((l) => l.code === normalized) || LANG_OPTIONS[0];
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
    const meta = getLangMeta(lang);
    document.documentElement.lang = meta.htmlLang;
    document.title = (UI_STRINGS[lang] || UI_STRINGS.zh).docTitle;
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
    const idx = LANG_OPTIONS.findIndex((l) => l.code === currentLang);
    const next = LANG_OPTIONS[(idx + 1) % LANG_OPTIONS.length];
    return setLang(next.code);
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
    if (lang === "zh") {
      const stageSrc = demo.stage || {};
      if (typeof stageSrc.ambienceLabel === "string" && stageSrc.ambienceLabel.includes("·")) {
        return {
          ...demo,
          stage: {
            ...stageSrc,
            ambienceLabel: stageSrc.ambienceLabel.split("·")[0].trim()
          }
        };
      }
      return demo;
    }

    const loc = demo[lang] || demo.en || {};
    const fb = demo.en || {};
    const stageSrc = demo.stage || {};
    const locStage = loc.stage || fb.stage || {};
    const peelSrc = demo.peel || {};
    const locPeel = loc.peel || fb.peel || {};
    const uiDict = UI_STRINGS[lang] || UI_STRINGS.en;

    let ambienceLabel = locStage.ambienceLabel || fb.stage?.ambienceLabel;
    if (!ambienceLabel && typeof stageSrc.ambienceLabel === "string") {
      const parts = stageSrc.ambienceLabel.split("·");
      ambienceLabel = parts.length > 1 ? parts[parts.length - 1].trim() : stageSrc.ambienceLabel;
    }

    const localizedItems = (peelSrc.items || []).map((item, idx) => ({
      ...item,
      label: (locPeel.items && locPeel.items[idx]) || (fb.peel?.items && fb.peel.items[idx]) || item.label
    }));

    return {
      ...demo,
      title: loc.title || fb.title || demo.title,
      subtitle: loc.subtitle || fb.subtitle || demo.subtitle,
      summary: loc.summary || fb.summary || demo.summary,
      familyLabel: loc.familyLabel || uiDict.families[demo.family] || fb.familyLabel || demo.familyLabel,
      capabilities:
        Array.isArray(loc.capabilities) && loc.capabilities.length
          ? loc.capabilities
          : Array.isArray(fb.capabilities) && fb.capabilities.length
            ? fb.capabilities
            : demo.capabilities,
      gesture: loc.gesture || fb.gesture || demo.gesture,
      stats: loc.stats || fb.stats || demo.stats,
      stage: {
        ...stageSrc,
        ambienceLabel: ambienceLabel || uiDict.defaultAmbience,
        note: locStage.note || fb.stage?.note || stageSrc.note
      },
      peel: {
        ...peelSrc,
        headline: locPeel.headline || fb.peel?.headline || peelSrc.headline,
        summary: locPeel.summary || fb.peel?.summary || peelSrc.summary,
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
    getLanguages: () => LANG_OPTIONS,
    getLangMeta,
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
