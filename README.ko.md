# Bravo Banana

[简体中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md)

브라우저에서 바로 실행할 수 있는 인터랙티브 데모 15개를 모았습니다. 두 호스팅 서비스는 `dist/`의 동일한 정적 빌드를 제공합니다.

## 온라인에서 체험하기

- [GitHub Pages](https://ai-freer.github.io/bravo-banana/?lang=ko)
- [Firebase Hosting](https://bravo-banana.web.app/?lang=ko)

## 로컬에서 미리 보기

```sh
node scripts/build-site.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

[로컬 사이트](http://127.0.0.1:8000/)를 엽니다. 데모 매니페스트를 수정한 뒤에는 `node scripts/sync-demos.mjs`를 실행해 목록을 갱신하고 사이트를 다시 빌드합니다.

## GitHub Pages

**Settings → Pages → Source**에서 **GitHub Actions**를 선택합니다. `main`을 GitHub에 push한 뒤 **Actions → Deploy GitHub Pages**에서 워크플로를 수동으로 실행합니다.

## Firebase Hosting

`.firebaserc`는 이 저장소를 `bravo-banana` 프로젝트에 연결합니다. 배포하려면 다음 명령을 실행합니다.

```sh
node scripts/build-site.mjs
npx firebase-tools deploy --only hosting --project bravo-banana
```
