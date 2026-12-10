# Bravo Banana

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · **Français**

Découvrez 15 démos interactives à essayer directement dans le navigateur. Les deux plateformes d’hébergement servent les mêmes fichiers statiques depuis `dist/`.

## Essayer en ligne

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=fr)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=fr)

## Aperçu local

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Ouvrez le [site local](http://127.0.0.1:8000/). Après avoir modifié le manifeste d’une démo, exécutez `node scripts/sync-demos.mjs` pour mettre à jour l’index, puis regénérez le site.

## GitHub Pages

Sélectionnez **GitHub Actions** dans **Settings → Pages → Source**. Après avoir envoyé la branche `main` sur GitHub, lancez manuellement le workflow depuis **Actions → Deploy GitHub Pages**.

## Firebase Hosting

`.firebaserc` associe ce dépôt au projet `bravo-banana`. Pour déployer le site, exécutez les commandes suivantes.

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
