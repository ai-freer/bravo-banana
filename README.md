# Bravo Banana

15 个可直接在浏览器运行的互动 Demo。两个托管平台共用 `dist/` 静态产物。

## 本地预览

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

打开 [本地站点](http://127.0.0.1:8000/)。修改 Demo 的 manifest 后，运行 `node scripts/sync-demos.mjs` 更新索引，再重新打包。

## GitHub Pages

仓库的 **Settings → Pages → Source** 选择 **GitHub Actions**。将 `main` push 到 GitHub 后，在 **Actions → Deploy GitHub Pages** 手动运行 workflow。

## Firebase Hosting

选定要发布的 Firebase 项目后，用项目 ID 显式指定目标。

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project PROJECT_ID
```

首次部署会发布到默认 Hosting 地址 `https://PROJECT_ID.web.app`。
