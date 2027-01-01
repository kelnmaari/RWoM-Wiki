# RWoM: Aetheric Wiki

Official documentation & knowledge base for **A RimWorld of Magic: Aetheric** (`1.7.2.143`), covering `Core` (`1.7.2.9`), `Integrations` (`1.7.2.56`, 35 compat modules), and all **15 modular addons** (including **RWoM: Aether Storage** and **RWoM: Aetheric Bestiary**).

- **Live site (GitHub Pages):** https://kelnmaari.github.io/RWoM-Wiki/
- **Main mod repo:** https://github.com/kelnmaari/RWoM
- **Discord:** https://discord.gg/H2KPpBn4w6

## Structure
- `wiki/` — 501 source Wiki pages (MediaWiki/Markdown) + 1,143+ PNG icons & diagrams.
- `data/` — Auto-extracted authoritative JSON (`ecosystem.json`, `bestiary.json`) synced directly from `v1.7/Defs` & `About.xml`.
- `public/` — Addon preview banners and 150 directional Bestiary sprites (`E/N/S`).
- `assets/` — Zero-dependency SPA frontend (dark/light theme, instant `Ctrl+K` search, 9-language UI & Bestiary, Aether calculator).
- `scripts/extract_data.py` — Re-extracts live metadata & XML data from `D:\golang\RWoM\RWoM`.
- `scripts/build_site.py` — Compiles `dist/` for GitHub Pages in ~4 seconds (zero external Python packages).

## Local build
```bash
python scripts/extract_data.py   # optional, when RWoM repo changes
python scripts/build_site.py
python -m http.server 8765 --directory dist
```

## Supported Languages (9)
English · Русский · 简体中文 · 日本語 · Português · Português (BR) · Español · Türkçe · Українська.
