# MPE 867: Baronies as Counties (`mpe867_`)

A full-map tier-shift mod and interactive vector map viewer for **Crusader Kings III 1.21.1** (*All Under Heaven* + *Silk & Silver*), historically adapted to the **1 January 867** start date.

This repository combines:
1. **The Mod (`mod/mpe867/`)** — shifts the MPE map so every barony becomes a county (`c_`), paired with a custom `unsettled_holding` system, hegemony architecture (6 titular super-hegemonies + flattened de jure `h_china`), tier-shifted CBs/defines/flavorization, and structured provenance tracking (`based_on`).
2. **The Provenance & Mod Generation Pipeline (`tools/`, `data/`, `patches/`, `tests/`)** — deterministic Python parsers, validators, spatial adjacency builders, and mod generators.
3. **The Interactive Web Map Viewer (`web/`)** — Vite + TypeScript + React + MapLibre GL/PMTiles viewer for inspecting all tiers (`c_`/`d_`/`k_`/`e_`/`h_`), holding types, 867 historicity flags, cultural names, and provenance metadata.

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| `GOALS.md`, `SPEC.md`, `docs/` | Project goals, technical specification, provenance schema, and East Asia mechanics docs |
| `data/` | Verified regional provenance JSON graph (`data/provenance/`) and `province_adjacency.json` |
| `patches/`, `k_audits/` | Historical audit drafts, applied provenance patches, and macro/spatial skeletons |
| `reports/` | Generated validation and global 867 audit reports |
| `tools/` | Python pipeline, Paradox script parser, validators, map data pipeline, and mod generator |
| `tests/` | `pytest` verification suite |
| `mod/mpe867/`, `mod/mpe867.mod` | Compiled CK3 mod ready for local loading |
| `web/` | Interactive MapLibre GL + PMTiles web map application and prebuilt map data (`web/public/data/`) |
| `.github/workflows/deploy-pages.yml` | GitHub Actions workflow to build and deploy `web/` to GitHub Pages |

> **External dependencies (not committed):** To regenerate provenance data or recompile the mod from scratch, place the following third-party Steam Workshop mods under `existing_mods/` (which is `.gitignore`d):
> - `existing_mods/3726274827` — *MPE for AUH -beta*
> - `existing_mods/3011704665` — *MPE - All Baronies Are Counties Add-On*

---

## Running the Web Map Viewer

### With Docker Compose
```bash
docker compose up --build
# Open http://localhost:5173
```

### With Node.js
```bash
cd web
npm ci
npm run dev
```

### GitHub Pages Deployment
Deployment is configured via `.github/workflows/deploy-pages.yml`:
- Triggers on pushes to `main` and manual `workflow_dispatch` runs.
- Builds `web/dist` (with `base: './'` and `import.meta.env.BASE_URL` asset resolution) using the committed `web/public/data/` bundle.
- Deploys via `actions/deploy-pages`.

To enable it on GitHub, go to **Settings → Pages → Source: GitHub Actions**.

---

## Running Validators & Tests

```bash
pytest -v
```

---

## Legal & Fan-Content Notice

* **Game IP:** Crusader Kings III is a registered trademark of Paradox Interactive AB.
* **Disclaimer:** This project is an unofficial, non-commercial fan-made mod and cartographic viewer. It is neither affiliated with nor endorsed by Paradox Interactive AB.
* **Third-Party Mods:** This project builds upon and references the following Crusader Kings III Steam Workshop mods: *MPE for AUH -beta* (`3726274827`) and *MPE - All Baronies Are Counties Add-On* (`3011704665`). Those original mods are **not** redistributed in this repository; please subscribe to and support their respective authors on the Steam Workshop.
* **Derived Assets:** The compiled mod (`mod/mpe867/`) and web map assets (`web/public/data/`) are provided strictly for non-commercial fan use and reference.
* **License:** Original code and documentation in this repository are distributed under the [MIT License](LICENSE).
