# Multi-Agent Architecture & Workflow (`docs/AGENTS.md`)

## Core Principle: Strict Generator / Verifier Separation

No agent approves its own output. Every generated artifact—whether a revised 867 provenance JSON, a compiled CK3 mod file, a map data bundle, or a frontend UI component—must pass an independent **Verifier Agent** running deterministic checks before the **Coordinator** advances a milestone.

---

## System Topology

```mermaid
flowchart TD
    Coord["Coordinator Agent\n(Owns GOALS.md, SPEC.md, region_manifest.json)"]

    subgraph Foundation["Milestone 0: Shared Tooling"]
        ToolBuilder["Validator & Pipeline Engineer\n(Paradox parser, validator CLI, k_audits migrator)"]
    end

    subgraph ModTrack["Mod Track (Sharded by 7 Macro-Regions)"]
        Audit["Regional 867 Audit Agents\n(Revise k_audits + join tarraconian_hre -> data/provenance/)"]
        ModGen["Mod Compiler / Generator Agents\n(Emit mod/mpe867/ landed_titles, holdings, history, loc)"]
        ModVal["Independent Mod Verifier Agent\n(Runs V-SYNTAX, V-PROVINCE, V-TREE, V-HEGEMONY,\nV-HOLDING, V-HISTORY, V-LOC, V-867, V-VANILLA)"]
    end

    subgraph WebTrack["Web Map Tool Track"]
        WebBuild["Map Pipeline & Web Builder Agent\n(tools/map_pipeline/ + web/ Vite/React/Canvas/Leaflet)"]
        WebVal["Independent Web Verifier Agent\n(Runs pipeline checks, npm build, browser UI inspection)"]
    end

    Coord --> ToolBuilder
    ToolBuilder --> ModVal
    Coord --> Audit
    Audit --> ModVal
    ModVal -- "Pass -> Verified" --> ModGen
    ModVal -- "Error Report" --> Audit
    ModGen --> ModVal
    ModVal -- "All Gates Pass" --> Coord

    Coord --> WebBuild
    Audit -. "data/provenance/*.json" .-> WebBuild
    ModGen -. "mod/mpe867/" .-> WebBuild
    WebBuild --> WebVal
    WebVal -- "Defects" --> WebBuild
    WebVal -- "Pass" --> Coord
```

---

## Agent Role Definitions

### 1. Coordinator Agent
- **Owns:** `GOALS.md`, `SPEC.md`, `docs/PROVENANCE_SCHEMA.md`, `docs/AGENTS.md`, and `data/provenance/region_manifest.json`.
- **Responsibilities:**
  - Assigns non-overlapping macro-region shards to parallel Audit/Generator agents.
  - Resolves cross-region border disputes (updating `region_manifest.json` so no province belongs to two regions).
  - Tracks milestone completion and only marks a milestone done after receiving a `PASS` report from the relevant Verifier.

### 2. Validator & Pipeline Engineer (Milestone 0)
- **Owns:** `tools/config.py`, `tools/paradox_parser.py`, `tools/validator/validate_provenance.py`, `tools/validator/validate_mod.py`, `tools/migrate_k_audits.py`.
- **Responsibilities:**
  - Builds deterministic, fast Python tools with unit tests (`pytest`).
  - Implements all verification gates (`V-SYNTAX` through `V-VANILLA`) defined in `GOALS.md`.
  - Gracefully handles optional `/mnt/windows/...` CK3 1.21.1 paths when unmounted.

### 3. Regional 867 Audit & Provenance Agents (Sharded by Macro-Region)
- **Owns:** `data/provenance/<macro_region>/*.json` (strictly scoped to their assigned shard).
- **Responsibilities:**
  - Migrate/revise legacy `k_audits/` drafts (and baseline MPE regions) into `docs/PROVENANCE_SCHEMA.md` format.
  - Populate `based_on` (`mpe_titles`, `historical_entity`, `historical_type`, `sources`, `notes`) for every title.
  - Review `tarraconian_hre` `historicity_867` flags: resolve post-867 anachronisms to attested pre-867 names/hydronyms or mark as `unsettled_holding` where historically appropriate (without applying Tarraconian phonological rewrites).
  - Audit MPE-only provinces (`unmatched_mpe_province`).
  - Leave `status` as `"draft"` or `"reviewed"`—never `"verified"`.

### 4. Mod Generator / Compiler Agents
- **Owns:** `tools/mod_compiler/` and compiled outputs under `mod/mpe867/`.
- **Responsibilities:**
  - Deterministically compile `data/provenance/` into `mod/mpe867/common/landed_titles/`, `history/provinces/`, `history/titles/`, and `localization/english/`.
  - Author hand-crafted CK3 1.21.1 gameplay systems per `SPEC.md`:
    - `common/holdings/mpe867_holdings.txt` (`unsettled_holding` + `unsettled_holding_district`)
    - `common/character_interactions/mpe867_found_holding.txt` & county decisions + AI weights
    - `common/scripted_triggers/mpe867_hegemony_triggers.txt` (`mpe867_is_true_hegemony_trigger`)
    - Updated hegemony formation decisions for the 6 titular super-`h_` titles and `h_china` flattening compatibility
    - Tier-shifted `common/flavorization/` files

### 5. Independent Mod Verifier Agent
- **Owns:** `reports/mod_validation_report.json` and `reports/provenance_validation_report.json`.
- **Read-Only on:** `data/provenance/` and `mod/mpe867/` (except updating `status: "verified"` only after all checks pass, or returning a pass token to Coordinator).
- **Responsibilities:**
  - Runs `validate_provenance.py` and `validate_mod.py` across all gates (`V-SYNTAX`, `V-PROVINCE`, `V-TREE`, `V-HEGEMONY`, `V-HOLDING`, `V-HISTORY`, `V-LOC`, `V-867`, `V-VANILLA`).
  - Returns structured failure reports listing exact file paths, title keys, province IDs, and failed gate IDs so Generator/Audit agents can fix all issues in a single batch.

### 6. Map Pipeline & Web Builder Agent
- **Owns:** `tools/map_pipeline/` and `web/`.
- **Responsibilities:**
  - Builds the Python asset pipeline (`provinces.png` + `definition.csv` + provenance/mod data → tiled/indexed raster & JSON bundles).
  - Builds the Vite + TypeScript + React + Canvas/Leaflet local web app with all 8 map modes, instant province picking, Title Inspector (with `based_on` provenance & `historicity_867`), search, and baseline-vs-867 diff toggle.

### 7. Independent Web Verifier Agent
- **Owns:** `reports/web_validation_report.json`.
- **Responsibilities:**
  - Runs the Python map pipeline end-to-end and checks province coverage against `definition.csv`.
  - Runs TypeScript typecheck, unit tests, and `npm run build` in `web/`.
  - Launches the local dev/preview server and uses the browser subagent to visually and interactively verify map rendering, zoom/pan, province picking, tier switching, search, and provenance display.

---

## Macro-Region Sharding Contract

To enable parallel execution without merge conflicts, `data/provenance/region_manifest.json` partitions the entire map into 7 disjoint macro-regions:

| Shard ID | Priority | Coverage (MPE Baseline Reference) |
| :--- | :---: | :--- |
| `western_europe` | 1 | Britannia, Francia, Iberia, Lotharingia |
| `central_northern_europe` | 2 | Germania, West Slavia, Scandinavia, Baltic |
| `mediterranean_mena` | 3 | Italia, Byzantium/Balkans, Maghreb, Egypt, Arabia, Persia |
| `eastern_europe_steppe` | 4 | Carpathia, Rus, Pontic-Caspian Steppe, Turan, Siberia |
| `east_se_asia` | 5 | `h_china` (flattened), Goryeo, Japan, Tibet, SE Asia, Philippines |
| `india` | 6 | Rajastan, Deccan, Bengal |
| `africa` | 7 | West, Central, and East Africa |

**Boundary Rule:** If an 867 historical revision moves a province or county across a macro-region boundary (for example, between `western_europe` and `central_northern_europe`), the Regional Audit Agent records the proposed transfer in a boundary request and the **Coordinator** updates `region_manifest.json` before both regions re-validate.

---

## Handoff Report Contract

Every Generator → Verifier handoff and Verifier → Coordinator report includes:
1. **Scope:** Exact files or macro-region shard touched.
2. **Command Output:** Exact validator/build commands executed and exit codes.
3. **Gate Summary:** Pass/fail/warn counts per Gate ID (`V-SYNTAX`, `V-PROVINCE`, etc.).
4. **Actionable Failures (if any):** File path, title key / province ID, expected vs. actual value.
