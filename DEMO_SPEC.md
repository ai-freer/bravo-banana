# Bravo Banana 卡带规范（Cartridge Specification）

> **一句话原则**：每个 Demo 是一个完全独立、可单独打开的文件夹（卡带），放进 `demos/` 目录后运行 `node scripts/sync-demos.mjs` 即可自动上架到 **Bravo Banana** 主站画廊。

---

## 1. 目录结构

```text
bravo banana/
├── index.html                  # 主站入口（潮玩卡带画廊 + 自适应沉浸剧场）
├── shell/
│   ├── styles.css              # 外 B 潮玩实验室 + 内自适应剧场双套 Chrome 样式
│   ├── peel-inspector.js       # 通用 🍌 Peel 底牌解剖器（3D 拆层堆栈 / 多通道对比）
│   └── app.js                  # 画廊渲染、筛选、剧场挂载与 Hash 路由
├── scripts/
│   └── sync-demos.mjs          # 扫描 demos/*/manifest.json 生成 demos/registry.json
├── DEMO_SPEC.md                # 本规范文件
└── demos/
    ├── registry.json           # 自动生成的聚合索引（不要手动编辑）
    └── <order>-<slug>/         # 单件独立卡带目录，如 01-dragon-holo-card
        ├── manifest.json       # 卡带元数据、舞台氛围配置与 Peel 底牌清单
        ├── index.html          # 独立可运行的原生 HTML/CSS/JS/WebGL 作品
        ├── cover.jpg           # 画廊卡片主封面（建议 4:3 或 16:10）
        ├── cover-fg.png        # [可选] 透明前景悬浮层（用于画廊 2.5D 悬停微视差）
        └── assets/             # Banana 3 生成的图片、通道图、分层 PNG 或 SVG
```

---

## 2. 剧场沉浸感规范：影院级沉浸 ≠ 强制暗黑

主站采用 **「外潮内沉浸」** 架构，但进入剧场后的沉浸底色**严禁一刀切写死纯黑**，必须根据作品自身的光学物理特性与美学气质，在 `manifest.json` 的 `stage` 字段中显式声明：

- **Darkroom Chrome (`"chrome": "dark"`)**：适合全息干涉闪卡、夜间重打光、夜雨霓虹窗、暗室 X 光透视等需要高动态暗部反差与发光高光的作品（如 `#07080C`、`#0B101B`、`#090B10`）。
- **Light Atelier / Paper Chrome (`"chrome": "light"`)**：适合工业设计白棚换肤（如汽车改色需要柔和漫射中性灰 `#EAE6DF`）、东方青花瓷/水墨宣纸画卷（`#F3EFE4`）、立体折纸书、白底矢量海报等明亮高调作品。

主站剧场会根据 `stage.backdrop` 平滑切换舞台背景色，并自动把顶部悬浮 HUD 与右侧 **`🍌 Peel` 解剖抽屉** 切换为匹配的深色磨砂或浅色宣纸玻璃质感（同时在 HUD 中提供快捷预览切换器，方便访客对比原配底色与暗/亮底色差异）。

---

## 3. `manifest.json` 完整 Schema

```json
{
  "id": "01-dragon-holo-card",
  "order": 1,
  "title": "山海鎏金 · 应龙",
  "subtitle": "裸眼 3D 破框全息闪卡",
  "summary": "单张原图叠加深度、法线与局部烫金遮罩，配合破框透明前景实现薄膜干涉衍射与裸眼 3D 悬浮。",
  "family": "spatial",
  "familyLabel": "01 空间与光影",
  "capabilities": ["Depth + Normal", "RGBA 破框透明层", "Foil Mask 薄膜干涉"],
  "gesture": "晃动倾转追光",
  "gestureIcon": "pointer",
  "stats": "4 张位图 · WebGL2 · 0 视频",
  "cover": "cover.jpg",
  "coverFg": "cover-fg.png",
  "entry": "index.html",
  "stage": {
    "mood": "obsidian-darkroom",
    "backdrop": "#07080C",
    "chrome": "dark",
    "accent": "#F5C518",
    "ambienceLabel": "漆黑暗房 · Obsidian Darkroom",
    "note": "全息薄膜干涉与鎏金高光需要低环境反光的深黑底色才能呈现最大动态范围"
  },
  "peel": {
    "mode": "channels",
    "headline": "单图深度 + 法线重打光 + 破框 Alpha 叠层",
    "summary": "底座由 WebGL2 实时解算深度视差、Blinn-Phong 高光与彩虹干涉；最上层龙首与利爪突破卡框以原生 RGBA 悬空。",
    "items": [
      { "label": "01 · 卡片底景 (Card BG)", "src": "assets/card_bg.jpg", "tag": "RGB BASE" },
      { "label": "02 · 破框应龙 (RGBA Pop-out)", "src": "assets/dragon_popout.png", "tag": "ALPHA CUTOUT" },
      { "label": "03 · 相对深度图 (Depth Z)", "src": "assets/dragon_depth.png", "tag": "MONO DEPTH" },
      { "label": "04 · 表面法线图 (Normal XYZ)", "src": "assets/dragon_normal.png", "tag": "TANGENT NORMAL" },
      { "label": "05 · 烫金镭射遮罩 (Foil Mask)", "src": "assets/foil_mask.png", "tag": "FOIL MASK" }
    ]
  }
}
```

### `family` 允许枚举值
1. `"spatial"` — `01 空间与光影`
2. `"layers"` — `02 拆层与叙事`
3. `"tactile"` — `03 触感与表面`
4. `"semantic"` — `04 语义与建造`
5. `"vector"` — `05 矢量与尺度`

### `peel.mode` 两种展示模式
- `"layers"`：主站自动以 **CSS 3D 45° 等轴测爆炸堆栈** 渲染所有 `items`（支持展开间距滑块与悬停独显某层），适合多图层透明拆件作品。
- `"channels"`：主站自动提供 **交互式双图拉帘对比器 + 多通道缩略图标本阵**，适合深度/法线/分割 ID/材质状态对照作品。

---

## 4. 子作品接入键盘与双语协议（可选但推荐）

当子作品运行在主站剧场 `<iframe>` 中时，转发快捷键可让用户在任意子页面里继续使用 `P` 键剥皮和 `Esc` 键退回画廊；同时引入 `../../shell/demo-i18n.js` 即可与主站 `中 / EN` 切换实时同步（主站通过 `postMessage({ type: "bb:lang", lang }, "*")` 及 `?lang=` 参数通知子页面）：

```html
<script src="../../shell/demo-i18n.js"></script>
```

```js
window.addEventListener("keydown", (e) => {
  if (e.code === "KeyP" || e.code === "Escape") {
    window.parent?.postMessage({ type: "bb:key", code: e.code }, "*");
  }
});
```

`manifest.json` 亦支持可选的多语言字段（`"en"` / `"ja"` / `"ko"` / `"es"` / `"fr"`，结构镜像 `title`、`subtitle`、`summary`、`familyLabel`、`capabilities`、`gesture`、`stats`、`stage.ambienceLabel`、`stage.note`、`peel.headline`、`peel.summary` 及 `peel.items` 译文标签数组），供主站画廊与 Peel 抽屉在对应语言模式下使用。

---

## 5. 上架新卡带步骤

1. 在 `demos/` 下新建目录，例如 `demos/06-pop-up-book/`。
2. 放入独立可运行的 `index.html`、`assets/`、`cover.jpg` 以及按上述规范编写的 `manifest.json`。
3. 在项目根目录执行：
   ```bash
   node scripts/sync-demos.mjs
   ```
4. 刷新浏览器即可看到新卡带自动出现在画廊对应象限中（且可直接点击 `#/play/06-pop-up-book` 分享）。
