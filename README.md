# D3N // AFTERHOURS

A self-contained personal creative station: Minecraft Chaos Engine, Signal Run reflex mini-game, PC Lab checklist, eight downloadable SVG wallpapers, a memory timeline and a small command console.

## Run locally

Open `index.html` in a browser. For PWA installation and offline caching, serve the folder through localhost or HTTPS:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000/afterhours/` from the repository root.

## Features
- Responsive dark interface with optional light theme.
- 24 randomized Minecraft challenges and category filters.
- Signal Run: a 20-second reaction challenge with a locally stored record.
- PC Lab upgrade checklist with local progress saving.
- Eight original SVG wallpapers (four desktop, four phone).
- Memory timeline and local command console.
- PWA manifest and service worker cache.

## Checks

From repository root:

```bash
python afterhours/tests/smoke_test.py
```

GitHub Actions runs the same structural, SVG, manifest and inline-JavaScript checks on pushes and pull requests.

## Privacy

There is no application backend. Theme, best score and checklist progress use browser `localStorage`. The app does not send these values to a server.

## Media note

The cinema section is a set of themed story cards, not a video player. The MP4 and MP3 files from the earlier separate creative pack were not available in the current working environment and are not claimed as part of this repository version.

## Publishing

See [GitHub Pages deployment](./docs/pages-deployment.md). The deployment workflow is manual and publishing is not enabled automatically.