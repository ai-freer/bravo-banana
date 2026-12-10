# Bravo Banana

**简体中文** · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md)

15 个可直接在浏览器运行的互动 Demo。两个托管平台共用 `dist/` 静态产物。

## 在线体验

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=zh)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=zh)

## 本地预览

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

打开 [本地站点](http://127.0.0.1:8000/)。修改 Demo 的 manifest 后，运行 `node scripts/sync-demos.mjs` 更新索引，再重新打包。

## GitHub Pages

仓库的 **Settings → Pages → Source** 选择 **GitHub Actions**。将 `main` push 到 GitHub 后，在 **Actions → Deploy GitHub Pages** 手动运行 workflow。

## Firebase Hosting

`.firebaserc` 将这个仓库绑定到 `bravo-banana` 项目。正式发布时运行以下命令。

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
