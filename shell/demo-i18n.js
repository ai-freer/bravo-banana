/**
 * Bravo Banana — Shared Bilingual (zh / en) Runtime for All 15 Standalone / Iframe Demos
 */
(function () {
  const STORAGE_KEY = "bb_lang";
  const VALID_LANGS = new Set(["zh", "en"]);
  const ATTRS = ["title", "aria-label", "placeholder", "alt"];

  function getDemoId() {
    const m = window.location.pathname.match(/\/demos\/([^/]+)\//);
    return m ? m[1] : "";
  }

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

  const DEMO_ID = getDemoId();
  let currentLang = detectInitialLang();

  const DEMO_DICT = {
    "01-dragon-holo-card": {
      exact: {
        "山海鎏金 · 应龙 — 裸眼 3D 破框全息闪卡": "Gilded Shan-Hai · Yinglong — 3D Pop-Out Holo Card",
        "山海鎏金 · 应龙": "Gilded Shan-Hai · Yinglong",
        "破框应龙": "Pop-Out Yinglong",
        "全息闪卡模式控制": "Holographic Card Mode Controls",
        "🌈 彩虹薄膜干涉": "🌈 Rainbow Interference",
        "✨ 鎏金星芒": "✨ Gilded Starburst",
        "💎 棱镜碎钻": "💎 Prism Crackle",
        "● 自动巡游：开": "● Auto Orbit: ON",
        "○ 自动巡游：关": "○ Auto Orbit: OFF"
      }
    },
    "02-astrolabe-watch-xray": {
      exact: {
        "天工浑天怀表 — X 光透视镜 & 12 层 2.5D 机械爆炸图": "Celestial Astrolabe Watch — X-Ray Lens & 12-Layer Explode",
        "🔍 移动鼠标启动 X 光透视镜 · 向下滚动拆解 12 层精密机械": "🔍 Move pointer for X-Ray lens · Scroll down to explode 12 precision layers",
        "💥 12 层精密机械爆炸 · 滚轮控制深度 / 拖拽画面可 3D 环绕视角": "💥 12-Layer Mechanical Explode · Scroll depth / Drag to 3D orbit",
        "怀表机芯内部": "Astrolabe watch movement interior",
        "怀表景泰蓝表盖": "Cloisonné astrolabe watch cover",
        "12 层爆炸进度": "12-Layer Explode",
        "💥 一键爆炸拆解": "💥 Explode Layers",
        "🔧 复位合盖": "🔧 Reset & Close",
        "🔭 超距爆炸 (1.6×)": "🔭 Hyper Explode (1.6×)",
        "🏷️ 标注：开": "🏷️ Labels: ON",
        "🏷️ 标注：关": "🏷️ Labels: OFF",
        "L01 · 鎏金雕花底盖": "L01 · Engraved Caseback",
        "L02 · 蟠龙表冠与吊环": "L02 · Dragon Crown & Bow",
        "L03 · 镂空黑金主夹板": "L03 · Black-Gold Mainplate",
        "L04 · 九点发条传动轮系": "L04 · 9H Going Train",
        "L05 · 三点烤蓝星象轮": "L05 · 3H Blued Star Wheel",
        "L06 · 六点陀飞轮擒纵笼": "L06 · 6H Tourbillon Cage",
        "L07 · 十二点日月星轨盘": "L07 · 12H Sun-Moon Subdial",
        "L08 · 雕花鎏金过桥骨架": "L08 · Gilded Bridges",
        "L09 · 红宝石轴眼与螺钉": "L09 · Ruby Jewels & Screws",
        "L10 · 浑天周天刻度内圈": "L10 · Astrolabe Ring",
        "L11 · 双龙戏珠雕花外圈": "L11 · Twin-Dragon Bezel",
        "L12 · 景泰蓝星宿表盖": "L12 · Cloisonné Cover"
      }
    },
    "03-neon-frost-window": {
      exact: {
        "雨夜霓虹霜窗 — 凝霜涂抹与真实融水折射画布": "Neon Rain Frost Window — Frost Wiping & Meltwater Refraction",
        "🖌️ 在结霜车窗上滑动涂抹，融化冰晶并触发重力水珠折射": "🖌️ Drag across the frosted glass to melt ice crystals & spawn refractive droplets",
        "🌬️ 哈气重新结霜": "🌬️ Re-Frost Glass",
        "笔刷：精细": "Brush: Fine",
        "笔刷：中等": "Brush: Medium",
        "笔刷：宽掌": "Brush: Wide",
        "✨ 缓慢凝雾：开": "✨ Slow Refrost: ON",
        "✨ 缓慢凝雾：关": "✨ Slow Refrost: OFF",
        "💧 一键擦亮全窗": "💧 Clear Window"
      }
    },
    "04-retro-garage-reskin": {
      exact: {
        "复古未来改装间 — 密集实例分割实时无损换肤": "Retro-Future Garage — Dense Segmentation Lossless Reskin",
        "🎯 移动鼠标拾取车身 / 轮毂 / 座舱 / 灯牌 / 地坪": "🎯 Hover to pick Body / Wheels / Canopy / Neon / Floor",
        "车壳涂装": "Bodywork",
        "锻造轮毂": "Wheels",
        "座舱天幕": "Canopy",
        "工坊灯牌": "Neon Sign",
        "环氧地坪": "Floor",
        "🎲 随机潮改": "🎲 Randomize",
        "👁️ 透视分割 ID 图": "👁️ Seg ID Overlay",
        "👁️ 分割 ID 图：已开启": "👁️ Seg ID Overlay: ON",
        "背景墙体 (静态环境)": "Background Wall (Static)",
        "车壳涂装 Bodywork": "Bodywork",
        "锻造轮毂 Forged Wheels": "Forged Wheels",
        "座舱天幕 Canopy Glass": "Canopy Glass",
        "工坊灯牌 Studio Neon": "Studio Neon",
        "环氧地坪 Atelier Floor": "Atelier Floor",
        "原厂银灰": "OEM Silver",
        "法拉利红": "Corsa Red",
        "香蕉电黄": "Banana Volt",
        "海湾粉蓝": "Gulf Blue",
        "英国赛车绿": "Racing Green",
        "锻造碳纤维": "Forged Carbon",
        "原厂暗枪灰": "OEM Gunmetal",
        "冠军香槟金": "Champagne Gold",
        "亮白拉力": "Rally White",
        "熔岩橙": "Lava Orange",
        "原厂深青玻": "OEM Teal Tint",
        "琥珀金镀膜": "Amber Visor",
        "电光紫幻彩": "Violet Iridescent",
        "深邃黑武士": "Stealth Black",
        "原厂暖橘灯": "OEM Warm Amber",
        "赛博冰青": "Cyber Cyan",
        "香蕉亮黄": "Banana Bright",
        "洋红霓虹": "Magenta Neon",
        "原厂陶土岩": "OEM Terracotta",
        "冷冽水泥": "Raw Concrete",
        "深空展台黑": "Obsidian Plinth",
        "浅暖米岩": "Warm Limestone"
      },
      patterns: [
        [/^🎯 语义命中 \[(.+?)\] · 点击选中并切换下方材质$/, "🎯 Hit [$1] · Click to select & swap material below"]
      ]
    },
    "05-teapot-infinite-zoom": {
      exact: {
        "镜廊回响 · Bravo Banana #05": "Infinite Echo Gallery · Bravo Banana #05",
        "白昼 ⇄ 暮蓝同构回廊": "Day ⇄ Twilight Isomorphic Corridor",
        "正在加载 2400×1350 镂空 RGBA 建筑门廊…": "Loading 2400×1350 hollow RGBA architectural portals…",
        "镜廊回响控制栏": "Infinite Echo Controls",
        "🌗 昼夜同构穿越": "🌗 Day/Twilight Loop",
        "☀️ 纯白昼单图": "☀️ Daylight Only",
        "🌙 纯暮蓝单图": "🌙 Twilight Only",
        "⏸ 自动巡航": "⏸ Auto Cruise",
        "▶ 自动巡航": "▶ Auto Cruise",
        "⟲ 反向穿越": "⟲ Reverse",
        "⟲ 正在后退": "⟲ Reversing",
        "速度": "Speed",
        "调节穿越速度": "Adjust cruise speed",
        "暮蓝夜展厅 → 白昼天光厅": "Twilight Hall → Daylight Atrium",
        "白昼天光厅 → 暮蓝夜展厅": "Daylight Atrium → Twilight Hall",
        "纯白昼单图自相似回廊": "Daylight Self-Similar Corridor",
        "纯暮蓝单图自相似回廊": "Twilight Self-Similar Corridor"
      },
      patterns: [
        [/^第\s*(\d+)\s*层$/, "Layer $1"]
      ]
    },
    "06-pop-up-origami-book": {
      exact: {
        "江南折桂 · 立体绘本 — 折痕铰链 3D 立体折纸书": "Jiangnan Pop-Up Book — Crease-Hinge 3D Origami",
        "江南折桂 · 立体绘本": "Jiangnan Pop-Up Book",
        "折": "06",
        "宣纸手工立体绘本 · 陆": "Handmade Washi Pop-Up Book · #06",
        "开合": "OPEN",
        "江南折桂": "Jiangnan",
        "· 竖起": "· POP-UP",
        "合拢 0°": "Closed 0°",
        "半启 95°": "Half 95°",
        "全展 180°": "Open 180°",
        "书页开合角度": "Page fold angle",
        "音效": "Audio",
        "切换折纸音效": "Toggle paper fold sound",
        "纸影": "Shadow",
        "切换纸雕投影": "Toggle cast paper shadow",
        "左右拖拽书页 · 滚轮翻折开合 · 悬停轻晃视角": "Drag pages left/right · Scroll to fold · Hover to tilt view",
        "远山左翼": "Mountains Left Wing",
        "远山右翼": "Mountains Right Wing",
        "拱桥左翼": "Arch Bridge Left Wing",
        "拱桥右翼": "Arch Bridge Right Wing",
        "红亭左翼": "Pavilion Left Wing",
        "红亭右翼": "Pavilion Right Wing",
        "仙鹤左翼": "Cranes Left Wing",
        "仙鹤右翼": "Cranes Right Wing"
      }
    },
    "07-living-svg-jazz-poster": {
      exact: {
        "午夜蓝调 · 活体矢量海报 — Bravo Banana #07": "Midnight Blues · Living SVG Poster — Bravo Banana #07",
        "展开或收起工坊编排面板": "Toggle print workshop drawer",
        "工坊面板": "Workshop",
        "海报工坊控制面板": "Poster Workshop Controls",
        "丝网套色与活字编排": "Screenprint & Live Typography",
        "收起": "Hide",
        "收起面板": "Collapse panel",
        "五层分色胶片 · Click to Toggle": "5 Color Plates · Click to Toggle",
        "01 · 瑞士套准网格": "01 · Swiss Registration Grid",
        "02 · 黑胶唱片与谐波": "02 · Vinyl & Soundwaves",
        "03 · 黄铜萨克斯与小号": "03 · Brass Sax & Trumpet",
        "04 · 原子星芒与琴键": "04 · Starburst & Keys",
        "05 · Reid Miles 活字": "05 · Reid Miles Typography",
        "丝网套色方案 · Colorways": "Screenprint Colorways",
        "Blue Note 钴蓝": "Blue Note Cobalt",
        "Swiss 朱红": "Swiss Vermilion",
        "Bauhaus 琥珀": "Bauhaus Amber",
        "实时活字篡改 · Live SVG Text": "Live Editable SVG Type",
        "主标题 Line 1": "Headline Line 1",
        "主标题 Line 2": "Headline Line 2",
        "城市与场馆": "City & Venue",
        "演出时间": "Showtime",
        "落墨时间轴与音频控制": "Ink Timeline & Audio Controls",
        "落墨生长": "Ink Draw",
        "SVG 落墨生长进度": "SVG ink-draw progress",
        "重绘落墨": "Replay Ink",
        "重新播放全矢量描线落墨动画": "Replay full vector stroke-draw animation",
        "演奏爵士律动": "Play Jazz Groove",
        "暂停爵士律动": "Pause Jazz Groove",
        "开启或暂停 WebAudio 爵士四重奏": "Play or pause WebAudio jazz quartet"
      }
    },
    "08-lantern-night-relight": {
      exact: {
        "提灯夜游 · 青石巷 | Night Lantern Relighting": "Lantern Walk · Slate Alley | Night Relighting",
        "正在加载青石巷通道贴图 · DEPTH + NORMAL": "Loading alley channel maps · DEPTH + NORMAL",
        "当前浏览器不支持 WebGL2": "WebGL2 is not supported in this browser",
        "贴图加载失败，请检查 assets 目录": "Failed to load textures; check assets directory",
        "提灯夜游": "Lantern Walk",
        "光影预设与通道检视": "Lighting Presets & Channel Inspector",
        "完整打光": "Full Relit",
        "暖纸灯 2400K": "Warm 2400K",
        "冷月光 6500K": "Moon 6500K",
        "双灯巡游": "Dual Patrol",
        "深度通道": "Depth Z",
        "法线通道": "Normal XYZ",
        "滚轮或拖动调节提灯前后景深 Z": "Scroll or drag to adjust lantern Z depth",
        "移动提灯": "Move Lantern",
        "调景深": "Z-Depth",
        "滚轮": "Scroll",
        "切光效": "Cycle Light",
        "· 景深": "· DEPTH"
      },
      patterns: [
        [/^近景\s+([0-9.]+)$/, "Near $1"],
        [/^穿拱门\s+([0-9.]+)$/, "Arch $1"],
        [/^深巷\s+([0-9.]+)$/, "Deep $1"]
      ]
    },
    "09-vinyl-curio-physics-desk": {
      exact: {
        "午夜黑胶奇物桌 · Walnut Vinyl & Curio Desk": "Midnight Vinyl & Curio Desk",
        "午夜黑胶奇物桌": "Walnut Vinyl & Curio Desk",
        "抓抛碰撞 · 放盘听曲 · 搓盘划碟": "Toss & Collide · Spin LP · Live Scratch",
        "点击桌面激活黑胶音轨": "Click desk to unlock turntable audio",
        "切换 33⅓ / 45 RPM": "Toggle 33⅓ / 45 RPM",
        "抬起或落下黄铜唱臂": "Lift or drop brass tonearm",
        "唱臂 · 落针": "Tonearm · Down",
        "唱臂 · 抬起": "Tonearm · Up",
        "整理桌面": "Tidy Desk",
        "随机抛洒": "Scatter",
        "🔊 声音": "🔊 Sound",
        "🔇 静音": "🔇 Muted",
        "黄铜航海罗盘": "Brass Compass",
        "烟熏琥珀磁带": "Amber Cassette",
        "黑陶浓缩咖啡": "Espresso Cup",
        "转盘空置 ·": "Platter empty ·",
        "拖入黑胶唱片开播": "Drop an LP onto the spindle",
        "抓抛黑胶与桌面奇物，拖上转盘自动落针发声": "Grab & toss vinyls or curios; drop an LP on the platter to spin"
      },
      patterns: [
        [/^已装入 (.+?) · 按住唱片左右摩擦可搓盘，拖出转盘可取下$/, "Loaded $1 · Scrub LP to scratch, drag off platter to remove"],
        [/^已架臂 · (.+?) 旋转待命$/, "Armed · $1 standing by"],
        [/^已架臂 ·$/, "Armed ·"],
        [/^旋转待命$/, "standing by"],
        [/^旋转中 (.+?) · 点击任意处解锁音频$/, "Spinning $1 · Click anywhere to unlock audio"],
        [/^旋转中$/, "Spinning"],
        [/^· 点击任意处解锁音频$/, "· Click anywhere to unlock audio"]
      ]
    },
    "10-watertown-isometric-builder": {
      exact: {
        "水院叠叠乐 · 30° 等轴测江南微缩沙盘": "Watertown Isometric Sandbox · 30° Diorama Builder",
        "水院": "WT",
        "水院叠叠乐": "Watertown Sandbox",
        "30° 锁机位等轴测 · 左键落子 / 右键拆移": "30° Locked Isometric · Left-Click Place / Right-Click Erase",
        "天光时段": "Atmosphere Mood",
        "晴昼": "Day",
        "晴昼天光 (Space)": "Daylight (Space)",
        "暮金": "Dusk",
        "暮金余晖 (Space)": "Golden Dusk (Space)",
        "烟雨": "Rain",
        "江南烟雨 (Space)": "Misty Rain (Space)",
        "瓷音开关": "Toggle ceramic chimes",
        "快捷键 1-6 选块 · R 转向 · E 拆移 · Space 换天光": "Keys 1–6 Pick · R Rotate · E Erase · Space Mood",
        "转向编辑": "Rotate 90°",
        "↻ 点击转 90°": "↻ Click Rotate 90°",
        "烟雨双桥": "Twin Bridges",
        "水巷宝塔": "Canal Pagoda",
        "随机造院": "Randomize",
        "清空沙盘": "Clear Grid",
        "江南造景构件": "Isometric Courtyard Tiles",
        "青石水巷": "Stone Canal",
        "石拱桥": "Arch Bridge",
        "乌篷码头": "Boat Dock",
        "临水茶亭": "Tea Pavilion",
        "竹石月门": "Bamboo Yard",
        "天青古塔": "Celadon Pagoda",
        "拆移橡皮": "Eraser"
      },
      patterns: [
        [/^(\d+)\s*\/\s*36\s*块$/, "$1 / 36 Tiles"]
      ]
    },
    "11-misty-tea-parallax-scroll": {
      exact: {
        "雾岭茶舍 · 5 幕 2.5D 景深视差叙事画卷": "Misty Tea Pavilion · 5-Act 2.5D Parallax Scroll",
        "茶": "T",
        "青绿长卷展卷中…": "Unrolling green-ink parallax scroll…",
        "雾": "M",
        "第一幕 · ACT I": "ACT I · DAWN",
        "初入云麓": "Entering Misty Peaks",
        "晨光破岫，千嶂入翠微": "Dawn breaks through jade ridges,",
        "山气日夕佳，云起青绿间": "clouds rise among emerald peaks.",
        "第二幕 · ACT II": "ACT II · CASCADE",
        "涧底听泉": "Listening to the Cascade",
        "素练悬崖落，空谷响清湍": "White cascades pour down sheer cliffs,",
        "飞瀑穿云过，松风洗耳尘": "echoing through pine-scented valleys.",
        "第三幕 · ACT III": "ACT III · PAVILION",
        "半山茶寮": "Mid-Mountain Tea House",
        "梯田叠翠色，石径绕云阶": "Terraced tea slopes wind up stone steps,",
        "竹炉初沸水，一盏待归人": "a bamboo kettle simmers for travelers.",
        "第四幕 · ACT IV": "ACT IV · PINE WIND",
        "松风煮茗": "Brewing Tea in Pine Wind",
        "苍松笼翠幄，清茗浮幽香": "Ancient pines canopy delicate tea steam,",
        "坐看云舒卷，尘心自此忘": "watching clouds drift, worldly care fades.",
        "第五幕 · ACT V": "ACT V · CLOUD SEA",
        "云海归鸿": "Sea of Clouds & Distant Cranes",
        "云海漫苍岭，孤鸿入杳冥": "Cloud seas blanket the boundless range,",
        "山中无甲子，长卷意未穷": "timeless peace lingers across the scroll.",
        "对焦层": "Focus",
        "推进": "Progress",
        "五幕章节导航": "5-Act Chapter Navigation",
        "一": "I",
        "二": "II",
        "三": "III",
        "四": "IV",
        "五": "V",
        "一 · 初入云麓": "I · Misty Peaks",
        "二 · 涧底听泉": "II · Cascade",
        "三 · 半山茶寮": "III · Tea House",
        "四 · 松风煮茗": "IV · Pine Wind",
        "五 · 云海归鸿": "V · Cloud Sea",
        "Z0 · 晨曦天光": "Z0 · Dawn Sky",
        "Z1 · 远黛叠嶂": "Z1 · Far Peaks",
        "Z2 · 崖壁飞瀑": "Z2 · Waterfall",
        "Z3 · 梯田茶垄": "Z3 · Tea Terraces",
        "Z4 · 半山茶寮": "Z4 · Tea Pavilion",
        "Z5 · 苍松迎客": "Z5 · Fore Pine",
        "Z0 · 云海归鸿": "Z0 · Cloud Sea",
        "滚轮 / 拖拽推进五幕画卷 · 移动指针晃动景深": "Scroll or drag through 5 acts · Move pointer for depth parallax",
        "自动巡游画卷": "Auto-cruise scroll",
        "自动巡游": "Auto Cruise",
        "点击跳转画卷进度": "Click to seek scroll progress",
        "切换动态景深散焦": "Cycle dynamic depth-of-field",
        "景深：全清": "DOF: Sharp",
        "景深：移轴": "DOF: Tilt-Shift",
        "景深：微距": "DOF: Macro",
        "切换山岚雾气浓度": "Cycle mountain mist density",
        "岚雾：轻岚": "Mist: Light",
        "岚雾：适中": "Mist: Medium",
        "岚雾：漫山": "Mist: Dense",
        "开启松风泉韵环境音": "Toggle pine wind & spring ambience",
        "松风泉韵": "Ambience",
        "回到第一幕起始视角": "Reset to Act I start",
        "归零": "Reset"
      }
    },
    "12-shadow-puppet-stage": {
      exact: {
        "华州灯影 · 牵线戏台": "Huazhou Shadow Puppet Stage",
        "拖拽三根牵引细线操演 · 或点选下方锣鼓身段": "Drag 3 subtle wires to puppet · or pick a percussion act",
        "正在演艺：锣鼓亮相（拖拽任意签位可随时接管）": "Performing: Entrance Pose (drag any wire to take over)",
        "正在演艺：云手趟马（展现双臂肘腕联动，拖拽可接管）": "Performing: Cloud Hands (2-bone IK limbs, drag to take over)",
        "正在演艺：紧打慢唱舞剑（拖拽任意签位可随时接管）": "Performing: Sword Dance (drag any wire to take over)",
        "正在演艺：飞身腾跃（离幕化虚影 · 贴幕显重彩）": "Performing: Aerial Leap (dynamic screen-gap blur)",
        "正在演艺：夜巡探海（矮身背剑远眺，拖拽可接管）": "Performing: Night Prowl (crouch & gaze, drag to take over)",
        "正在演艺：礼成谢幕（拖拽任意签位可随时接管）": "Performing: Finale Bow (drag any wire to take over)",
        "正在连演全本：六折连台 · 亮相→云手→舞剑→飞身→探海→谢幕": "Full Medley: 6-Act Shadow Opera Suite",
        "自由操演": "Free Play",
        "亮相": "Entrance",
        "云手": "Cloud Hands",
        "舞剑": "Sword",
        "飞身": "Aerial Leap",
        "探海": "Prowl",
        "谢幕": "Bow",
        "连演全本": "Full Show",
        "贴幕 / 离幕": "Screen Gap",
        "调节皮影贴紧桑皮幕布或离幕远近的景深虚影": "Adjust optical blur between screen contact and offset",
        "贴幕锐透": "Flush Sharp",
        "油灯微焰": "Oil Lamp",
        "油灯呼吸明暗": "Toggle warm oil-lamp flicker",
        "锣鼓声": "Percussion",
        "传统锣鼓点音效": "Toggle traditional percussion audio",
        "重定身段": "Reset Pose",
        "重置皮影身段": "Reset puppet pose",
        "主签": "MAIN",
        "手签": "HAND",
        "剑签": "SWORD"
      },
      patterns: [
        [/^离幕\s*(\d+mm)$/, "Gap $1"],
        [/^虚影\s*(\d+mm)$/, "Blur $1"],
        [/^连演全本：(.+)（拖拽任意签位可随时接管）$/, "Full Show: $1 (drag any wire to take over)"]
      ]
    },
    "13-alchemist-room-anomaly": {
      exact: {
        "炼金密室 · 时空勘验 — Bravo Banana #13": "Alchemist's Room · Chrono-Forensics — Bravo Banana #13",
        "炼金密室 · 时空勘验": "Alchemist's Room · Chrono-Forensics",
        "勘验完成 · ZERO-DRIFT": "ALL VERIFIED · ZERO-DRIFT",
        "关闭档案": "Close dossier",
        "蒙版外零漂移 · 100%": "Zero Drift Outside Masks · 100%",
        "勘验模式": "Forensic Inspection Modes",
        "裂隙镜": "Chrono-Lens",
        "拉帘对照": "Curtain Split",
        "闪切对比": "A/B Flicker",
        "硬蒙版": "Hard Masks",
        "差值热图": "Diff Heatmap",
        "查看差值取证热图": "Inspect amplified diff heatmap",
        "叠加 7 色硬蒙版真值": "Overlay 7-color ground-truth hard masks",
        "切换放大倍率": "Cycle lens magnification",
        "线索脉冲": "Hint Pulse",
        "发出下一处未发现异变的脉冲线索": "Pulse next undiscovered anomaly",
        "音效开": "Audio ON",
        "静音中": "Muted",
        "开启或静音仪式音效": "Toggle ritual chime audio",
        "重置": "Reset",
        "重置勘验钉选": "Reset discovered anomalies",
        "全部 7 处时空异变已勘验完毕！": "All 7 temporal anomalies verified!",
        "炼金座钟 · 逆时血盘": "Alchemist Clock · Reversed Dial",
        "象牙钟面浸染暗红血釉，双针逆转指向第十三瞬，表芯深处睁开一枚猩红窥视之瞳。": "Crimson glaze stains the ivory dial as reversed hands point to the 13th hour and a scarlet eye opens within.",
        "线索方向：左侧高大落地座钟的表盘中央。": "Clue: Center dial of the tall grandfather clock on the left.",
        "浑天仪 · 星轨倒转": "Armillary Sphere · Inverted Orbits",
        "黄铜星环化作幽银冷辉，天球腹腔内坍缩出漩涡星云与异界星图坐标。": "Brass rings turn cold silver around a collapsing vortex nebula inside the celestial sphere.",
        "线索方向：左前方木几上最大那座黄铜浑天仪。": "Clue: Large brass armillary sphere on the front-left table.",
        "哥特月窗 · 血月蚀": "Gothic Window · Blood Eclipse",
        "银白满月堕入深红日蚀般的血月黑影，幽蓝夜空与铅框玻璃映出暗影蝙蝠。": "The silver full moon plunges into a crimson eclipse while shadow bats cross the leaded glass.",
        "线索方向：正中拱形哥特尖窗右上格的满月。": "Clue: Upper-right pane of the central arched Gothic window.",
        "药剂木架 · 异变魔药": "Apothecary Rack · Mutated Elixirs",
        "陈列于胡桃木架上的琥珀与草药试剂同时发生活体异变，涌动霓虹紫与幽冥青冷光气泡。": "Amber and herbal vials on the walnut shelf ignite with luminescent violet and cyan bubbles.",
        "线索方向：右上墙面三层药剂木架上的玻璃瓶阵。": "Clue: Three-tier glass bottle rack on the upper-right wall.",
        "渡鸦肖像 · 幽瞳觉醒": "Raven Portrait · Crimson Eye",
        "金框画布褪为黑曜虚空，渡鸦脑后浮现秘仪星环，右眼燃起穿透画框的猩红灵光。": "The gilded canvas darkens into obsidian void; an arcane halo crowns the raven as its right eye blazes.",
        "线索方向：右侧墙面椭圆鎏金画框内的黑羽渡鸦。": "Clue: Oval gilded portrait of the raven on the right wall.",
        "羊皮魔典 · 灵能法阵": "Parchment Grimoire · Hexagram Glow",
        "米黄羊皮纸转为焦黑灵质底页，书页上原本沉默的墨线六芒星阵与手稿全数燃起荧光。": "Parchment chars to obsidian as dormant ink hexagrams and alchemical script blaze with spectral light.",
        "线索方向：桌面中央摊开的古旧炼金手稿。": "Clue: Open ancient manuscript at the center of the workbench.",
        "骸骨颅首 · 冥瞳符印": "Scholar Skull · Occult Sigil",
        "象牙颅骨额骨裂开秘仪三角天眼印记，空洞眼眶与鼻腔溢出幽青与紫罗兰冥火。": "A glowing third-eye sigil splits the ivory brow while cyan and violet spectral flames spill from the sockets.",
        "线索方向：工作台右侧烛台旁边的陈旧人骨颅首。": "Clue: Aged skull beside the candelabra on the right workbench."
      },
      patterns: [
        [/^([0-9.]+)×\s*倍率$/, "$1× Zoom"],
        [/^未勘验异常\s*#(\d+)$/, "Unverified Anomaly #$1"],
        [/^硬蒙版像素域:\s*(.+?)\s*px$/, "Hard-Mask Domain: $1 px"]
      ]
    },
    "14-four-seasons-window-slider": {
      exact: {
        "山窗四时令 · Four Seasons Chrono Window": "Four Seasons Chrono Window",
        "山窗四时令": "Four Seasons Window",
        "山窗四时令 · 载入光影底片": "Four Seasons Window · Loading Light Plates",
        "需要 WebGL2 支持": "WebGL2 Support Required",
        "春晓 · 清明樱落": "Spring Dawn · Falling Sakura",
        "夏霖 · 芒种听雨": "Summer Rain · Lush Canopy",
        "秋暝 · 霜降枫燃": "Autumn Dusk · Crimson Maples",
        "冬夜 · 大雪映灯": "Winter Night · Snow & Lanterns",
        "四时切面 · 并置对照": "Four-Season Quad Comparison",
        "左右拖拽窗景 · 切换四时 | 1-4 快速跳季 | Space 巡礼": "Drag Vista · Scrub Seasons | 1–4 Jump | Space Cycle",
        "四季时相滑块": "Four-season continuum slider",
        "樱落": "Sakura",
        "骤雨": "Rain",
        "枫燃": "Maple",
        "雪灯": "Snow",
        "时相控制台": "Season Continuum Controls",
        "春晓": "Spring",
        "春晓 (1)": "Spring Dawn (1)",
        "夏霖": "Summer",
        "夏霖 (2)": "Summer Rain (2)",
        "秋暝": "Autumn",
        "秋暝 (3)": "Autumn Dusk (3)",
        "冬夜": "Winter",
        "冬夜 (4)": "Winter Night (4)",
        "四时切面": "Quad Split",
        "四栏手风琴切面对比 (Tab)": "Four-panel season comparison (Tab)",
        "物候": "Particles",
        "物候粒子开关": "Toggle seasonal particles",
        "巡礼": "Cycle",
        "自动呼吸循环 (Space)": "Auto breathing cycle (Space)",
        "声景": "Sound",
        "环境声景开关": "Toggle ambient soundscape"
      }
    },
    "15-camera-projection-papercraft": {
      exact: {
        "潮玩纸模刀版台 · Bravo Banana #15": "Papercraft Die-Cut Bench · Bravo Banana #15",
        "潮玩纸模刀版台": "Papercraft Die-Cut Bench",
        "2D UV 平面贴花 ↔ 3D 实时折叠与相机投射": "2D UV Stamping ↔ Live 3D Fold & Camera Projection",
        "2D UV ↔ 3D 同步": "2D UV ↔ 3D Sync",
        "贴花": "Stamp",
        "🍌 香蕉徽章": "🍌 Banana",
        "★ 霓虹星": "★ Neon Star",
        "赛博拉面": "Cyber Ramen",
        "撤销": "Undo",
        "撤销上一次贴花": "Undo last sticker stamp",
        "配色": "Tint",
        "原色卡纸": "Raw Stock",
        "珊瑚橘滤镜": "Coral Tint",
        "薄荷青滤镜": "Mint Tint",
        "赛博夜靛": "Cyber Indigo",
        "重置": "Reset",
        "重置刀版原图": "Reset UV die-cut net",
        "2D UV 刀版图纸 · DIE-CUT NET": "2D UV DIE-CUT NET",
        "悬停面预览 · 点击贴花": "Hover face · Click to stamp",
        "WebGL2 实时折纸": "WebGL2 Live Origami",
        "正交机位": "Ortho View",
        "正立面": "Front",
        "街机侧": "Arcade L",
        "贩卖机": "Vending R",
        "后门": "Back",
        "俯视": "Top",
        "🎯 投射机位锁 Sweet-Spot": "🎯 Lock Sweet-Spot",
        "投射视线框 ON": "Projection Rays ON",
        "投射视线框 OFF": "Projection Rays OFF",
        "折叠进度 Fold": "Fold Progress",
        "展开 0%": "Flat 0%",
        "半折 55%": "Half 55%",
        "成盒 100%": "Folded 100%",
        "自动折叠动画": "Auto Fold",
        "01 · 正门拉面柜台 (FRONT)": "01 · Ramen Counter (FRONT)",
        "02 · 左侧街机墙面 (LEFT)": "02 · Arcade Wall (LEFT)",
        "03 · 右侧自动贩卖机 (RIGHT)": "03 · Vending Wall (RIGHT)",
        "04 · 后部维修门 (BACK)": "04 · Service Door (BACK)",
        "05 · 底部平面地台 (BASE)": "05 · Base Plinth (BASE)",
        "06 · 条纹遮阳雨棚 (AWNING)": "06 · Striped Awning (AWNING)",
        "07 · 后坡浪板屋顶 (ROOF BACK)": "07 · Rear Roof (ROOF BACK)",
        "08 · 前坡赤陶瓦顶 (ROOF FRONT)": "08 · Front Roof (ROOF FRONT)",
        "09 · 左山墙三角 (GABLE L)": "09 · Left Gable (GABLE L)",
        "10 · 右山墙三角 (GABLE R)": "10 · Right Gable (GABLE R)",
        "已恢复出厂 2D UV 刀版净图": "Restored clean 2D UV die-cut sheet",
        "已锁定相机投射 Sweet-Spot 机位": "Locked Sweet-Spot camera projection",
        "已锁定相机投射 Sweet-Spot 机位 (YAW -32° / FOLD 100%)": "Locked Sweet-Spot camera projection (YAW -32° / FOLD 100%)",
        "正立面相机 (+Z)": "Front Orthographic (+Z)",
        "街机左侧相机 (-X)": "Left Arcade Camera (-X)",
        "贩卖机右侧相机 (+X)": "Right Vending Camera (+X)",
        "后门维修相机 (-Z)": "Rear Service Camera (-Z)",
        "俯视正交投射 (+Y)": "Top Orthographic (+Y)"
      },
      patterns: [
        [/^贴花\s*(\d+)\s*枚\s*·\s*拖拽环绕\s*\/\s*滚轮缩放$/, "$1 Stamps · Drag to Orbit / Scroll to Zoom"],
        [/^切换至\s*(.+)$/, "Switched to $1"]
      ]
    }
  };

  // Build reverse index per demo for clean lookup + regex chaining (e.g., "切换至 正立面相机 (+Z)")
  const dictEntry = DEMO_DICT[DEMO_ID] || { exact: {}, patterns: [] };

  function translateExactOrPattern(trimmed) {
    if (!trimmed) return trimmed;
    if (dictEntry.exact && dictEntry.exact[trimmed] !== undefined) {
      return dictEntry.exact[trimmed];
    }
    if (dictEntry.patterns) {
      for (let i = 0; i < dictEntry.patterns.length; i++) {
        const [re, rep] = dictEntry.patterns[i];
        const m = trimmed.match(re);
        if (m) {
          let result = rep;
          for (let g = 1; g < m.length; g++) {
            const groupVal = translateExactOrPattern(m[g]);
            result = result.replace(`$${g}`, groupVal);
          }
          return result;
        }
      }
    }
    return trimmed;
  }

  function translateStr(raw) {
    if (typeof raw !== "string" || !/[\u4e00-\u9fff]/.test(raw)) return raw;
    const leading = raw.match(/^\s*/)[0];
    const trailing = raw.match(/\s*$/)[0];
    const trimmed = raw.slice(leading.length, raw.length - trailing.length);
    const translated = translateExactOrPattern(trimmed);
    return translated === trimmed ? raw : leading + translated + trailing;
  }

  // Reversible text/attribute storage
  const origZhText = new WeakMap();
  const appliedEnText = new WeakMap();
  const origZhAttr = new WeakMap();
  const appliedEnAttr = new WeakMap();
  let origDocTitle = document.title;
  let appliedEnDocTitle = null;
  let isApplying = false;

  function syncTextNode(node) {
    if (!node || node.nodeType !== 3) return;
    if (node.parentElement && (node.parentElement.tagName === "SCRIPT" || node.parentElement.tagName === "STYLE")) return;
    if (node.parentElement && node.parentElement.closest && node.parentElement.closest("#bb-demo-lang-pill")) return;

    const cur = node.nodeValue || "";
    if (currentLang === "en") {
      if (appliedEnText.get(node) === cur) return;
      origZhText.set(node, cur);
      const next = translateStr(cur);
      if (next !== cur) {
        appliedEnText.set(node, next);
        node.nodeValue = next;
      } else {
        appliedEnText.delete(node);
      }
    } else {
      if (appliedEnText.get(node) === cur && origZhText.has(node)) {
        const zh = origZhText.get(node);
        appliedEnText.delete(node);
        node.nodeValue = zh;
      } else {
        origZhText.set(node, cur);
        appliedEnText.delete(node);
      }
    }
  }

  function syncElementAttrs(el) {
    if (!el || el.nodeType !== 1) return;
    if (el.id === "bb-demo-lang-pill" || (el.closest && el.closest("#bb-demo-lang-pill"))) return;

    let zhMap = origZhAttr.get(el);
    let enMap = appliedEnAttr.get(el);

    for (let i = 0; i < ATTRS.length; i++) {
      const attr = ATTRS[i];
      if (!el.hasAttribute(attr)) continue;
      const cur = el.getAttribute(attr);
      if (currentLang === "en") {
        if (enMap && enMap.get(attr) === cur) continue;
        if (!zhMap) { zhMap = new Map(); origZhAttr.set(el, zhMap); }
        zhMap.set(attr, cur);
        const next = translateStr(cur);
        if (next !== cur) {
          if (!enMap) { enMap = new Map(); appliedEnAttr.set(el, enMap); }
          enMap.set(attr, next);
          el.setAttribute(attr, next);
        } else if (enMap) {
          enMap.delete(attr);
        }
      } else {
        if (enMap && enMap.get(attr) === cur && zhMap && zhMap.has(attr)) {
          const zh = zhMap.get(attr);
          enMap.delete(attr);
          el.setAttribute(attr, zh);
        } else {
          if (!zhMap) { zhMap = new Map(); origZhAttr.set(el, zhMap); }
          zhMap.set(attr, cur);
          if (enMap) enMap.delete(attr);
        }
      }
    }
  }

  function syncTitle() {
    const cur = document.title;
    if (currentLang === "en") {
      if (cur !== appliedEnDocTitle) {
        origDocTitle = cur;
        const next = translateStr(cur);
        if (next !== cur) {
          appliedEnDocTitle = next;
          document.title = next;
        }
      }
    } else if (cur === appliedEnDocTitle && origDocTitle) {
      appliedEnDocTitle = null;
      document.title = origDocTitle;
    } else {
      origDocTitle = cur;
    }
  }

  function applyTree(root) {
    if (!root || isApplying) return;
    isApplying = true;
    try {
      document.documentElement.lang = currentLang === "en" ? "en" : "zh-CN";
      syncTitle();

      if (root.nodeType === 3) {
        syncTextNode(root);
        return;
      }

      if (root.nodeType === 1) {
        syncElementAttrs(root);
      }

      const walker = document.createTreeWalker(
        root,
        NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
        null
      );
      let node = walker.nextNode();
      while (node) {
        if (node.nodeType === 3) {
          syncTextNode(node);
        } else if (node.nodeType === 1) {
          syncElementAttrs(node);
        }
        node = walker.nextNode();
      }
    } finally {
      isApplying = false;
    }
  }

  // Canvas 2D fillText hook for bamboo rod labels in 12-shadow-puppet-stage
  if (DEMO_ID === "12-shadow-puppet-stage" && typeof CanvasRenderingContext2D !== "undefined") {
    const origFillText = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (text, x, y, maxWidth) {
      let outText = text;
      if (currentLang === "en" && typeof text === "string") {
        outText = translateStr(text);
      }
      if (arguments.length >= 4) {
        return origFillText.call(this, outText, x, y, maxWidth);
      }
      return origFillText.call(this, outText, x, y);
    };
  }

  // Standalone floating pill (only rendered outside Theater iframe)
  let pillEl = null;
  function updateStandalonePill() {
    if (!pillEl) return;
    pillEl.querySelectorAll("[data-bb-lang]").forEach((el) => {
      const active = el.getAttribute("data-bb-lang") === currentLang;
      el.style.background = active ? "#FFE135" : "transparent";
      el.style.color = active ? "#111214" : "rgba(255,255,255,0.72)";
      el.style.fontWeight = active ? "800" : "600";
    });
  }

  function mountStandalonePill() {
    if (window.self !== window.top || pillEl || !document.body) return;
    const isBottomRight =
      DEMO_ID === "09-vinyl-curio-physics-desk" ||
      DEMO_ID === "14-four-seasons-window-slider";

    pillEl = document.createElement("button");
    pillEl.type = "button";
    pillEl.id = "bb-demo-lang-pill";
    pillEl.setAttribute("aria-label", "切换中英文 / Switch Language");
    Object.assign(pillEl.style, {
      position: "fixed",
      right: "14px",
      top: isBottomRight ? "auto" : "14px",
      bottom: isBottomRight ? "14px" : "auto",
      zIndex: "9999",
      display: "inline-flex",
      alignItems: "center",
      gap: "2px",
      padding: "4px 6px",
      borderRadius: "999px",
      border: "1px solid rgba(255,255,255,0.24)",
      background: "rgba(15, 17, 22, 0.82)",
      backdropFilter: "blur(10px)",
      WebkitBackdropFilter: "blur(10px)",
      color: "#F4F4F5",
      fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace",
      fontSize: "11px",
      cursor: "pointer",
      boxShadow: "0 6px 18px rgba(0,0,0,0.3)"
    });
    pillEl.innerHTML =
      '<span data-bb-lang="zh" style="padding:2px 6px;border-radius:999px;transition:all .14s ease;">中</span>' +
      '<span style="opacity:.4;font-size:10px;">/</span>' +
      '<span data-bb-lang="en" style="padding:2px 6px;border-radius:999px;transition:all .14s ease;">EN</span>';
    pillEl.addEventListener("click", (e) => {
      const opt = e.target.closest("[data-bb-lang]");
      const next = opt ? opt.getAttribute("data-bb-lang") : (currentLang === "zh" ? "en" : "zh");
      setLang(next, { updateUrl: true });
    });
    document.body.appendChild(pillEl);
    updateStandalonePill();
  }

  function setLang(next, opts = {}) {
    const normalized = normalizeLang(next) || "zh";
    if (normalized === currentLang && !opts.force) {
      updateStandalonePill();
      return currentLang;
    }
    currentLang = normalized;
    if (!opts.skipPersist) {
      try {
        localStorage.setItem(STORAGE_KEY, currentLang);
      } catch (_) {}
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
      document.documentElement.lang = currentLang === "en" ? "en" : "zh-CN";
    }
    updateStandalonePill();
    return currentLang;
  }

  // Observe dynamic DOM & attribute updates in real time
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

  function boot() {
    if (document.body) {
      applyTree(document.body);
      mountStandalonePill();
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
    setLang,
    translateStr,
    dict: dictEntry
  };
})();
