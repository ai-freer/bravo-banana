# Bravo Banana

[简体中文](README.zh.md) · [English](README.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md)

ブラウザーで遊べる15種類のインタラクティブデモを収録しています。どちらのホスティングサービスも、`dist/` 内の同じ静的ファイルを配信します。

## オンラインで試す

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=ja)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=ja)

## ローカルでプレビュー

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

[ローカルサイト](http://127.0.0.1:8000/)を開きます。デモのマニフェストを変更した場合は、`node scripts/sync-demos.mjs` でインデックスを更新してから、サイトを再ビルドしてください。

## GitHub Pages

**Settings → Pages → Source** で **GitHub Actions** を選択します。`main` を GitHub に push したら、**Actions → Deploy GitHub Pages** でワークフローを手動で実行します。

## Firebase Hosting

`.firebaserc` でこのリポジトリを `bravo-banana` プロジェクトに関連付けています。デプロイするには、次のコマンドを実行します。

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
