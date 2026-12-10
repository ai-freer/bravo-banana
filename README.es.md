# Bravo Banana

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Français](README.fr.md)

Prueba 15 demos interactivas directamente en el navegador. Ambas plataformas de alojamiento sirven los mismos archivos estáticos de `dist/`.

## Probar en línea

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=es)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=es)

## Vista previa local

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Abre el [sitio local](http://127.0.0.1:8000/). Si modificas el manifiesto de una demo, ejecuta `node scripts/sync-demos.mjs` para actualizar el índice y vuelve a compilar el sitio.

## GitHub Pages

Selecciona **GitHub Actions** en **Settings → Pages → Source**. Después de subir la rama `main` a GitHub, ejecuta manualmente el flujo de trabajo desde **Actions → Deploy GitHub Pages**.

## Firebase Hosting

`.firebaserc` vincula este repositorio con el proyecto `bravo-banana`. Para publicar el sitio, ejecuta los siguientes comandos.

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
