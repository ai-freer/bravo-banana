# Bravo Banana

[简体中文](README.zh.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md)

Explore 15 interactive demos in your browser. Both hosting platforms serve the same static build from `dist/`.

## Try it online

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=en)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=en)

## Preview locally

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open the [local site](http://127.0.0.1:8000/). After editing a demo manifest, run `node scripts/sync-demos.mjs` to update the index, then rebuild the site.

## GitHub Pages

Select **GitHub Actions** under **Settings → Pages → Source**. After pushing `main` to GitHub, go to **Actions → Deploy GitHub Pages** and run the workflow manually.

## Firebase Hosting

`.firebaserc` links this repository to the `bravo-banana` project. To deploy, run the following commands.

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
