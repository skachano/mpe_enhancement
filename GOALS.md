# Project Goals & Verification Gates — MPE 867: Baronies as Counties (`mpe867_`)

## Vision

Build two tightly coupled deliverables for **Crusader Kings III 1.21.1** (*All Under Heaven* + *Silk & Silver*):

1. **The Mod (`MPE 867: Baronies as Counties`, internal prefix `mpe867_`):**
   - Full-map tier shift combining [MPE for AUH -beta (1.21.2)](existing_mods/3726274827/descriptor.mod) and the All Baronies Are Counties paradigm ([MPE - ABAC Add-On](existing_mods/3011704665/descriptor.mod)).
   - Historically adapted to the **1 January 867** start date with structured provenance tracking (`based_on`) for every title, cross-checked against [tarraconian_hre](/home/siarzhuk/code/personal/tarraconian_hre) and optional vanilla CK3 1.21.1 files.
   - Custom `unsettled_holding` system + `mpe867_found_holding_interaction` / decision to model empty baronies/cities/temples and founding holdings inside a shifted county (`d_`).
   - Clean hegemony architecture: 6 titular super-`h_` titles (`h_roman_empire`, `h_roman_republic`, `h_carolingian`, `h_eastern_roman_empire`, `h_dar_al_islam`, `h_india`) + de jure `h_china` with its intermediate vanilla `e_` layer flattened.

2. **The Local Web Map Application (`web/` + `tools/map_pipeline/`):**
   - Interactive local web app (**Python data pipeline + Vite/TypeScript/React + Canvas/Leaflet**) visualizing the full `9216 × 4608` MPE map (`~27,600` provinces).
   - Inspects every title across all tiers (`b_`/`c_`/`d_`/`k_`/`e_`/`h_`), displays cultural names, holding types, 867 historicity flags, and structured `based_on` provenance, and highlights audit/validation errors before and after mod compilation.

---

## Phased Milestones & Exit Criteria

### Milestone 0 — Specification, Provenance Schema & Validator Foundation
**Goal:** Lock down all rules, schemas, agent contracts, and deterministic validation tooling before generating content.

- **Deliverables:**
  - `GOALS.md`, `SPEC.md`, `docs/PROVENANCE_SCHEMA.md`, `docs/AGENTS.md`
  - `tools/config.py` (centralized path resolution for MPE base, ABAC reference, `k_audits`, `tarraconian_hre`, and optional `/mnt/windows/...` CK3 paths)
  - `tools/validator/validate_mod.py` and `tools/validator/validate_provenance.py` (Paradox brace/syntax parser, province coverage checker, provenance JSON schema validator, `tarraconian_hre` 867 joiner)
- **Exit Criteria:**
  - Validator parses all 9 `common/landed_titles/*.txt` files and `map_data/definition.csv` from `existing_mods/3726274827` with 0 parser crashes.
  - Provenance schema validator runs cleanly against schema test fixtures.

### Milestone 1 — Local Web Map Application (MVP)
**Goal:** Build the interactive map viewer early so humans and agents can visually inspect baseline MPE, `k_audits` provenance revisions, and validation overlays before full mod compilation.

- **Deliverables:**
  - `tools/map_pipeline/build_map_data.py` converting `provinces.png` (`9216 × 4608`) + `definition.csv` + MPE titles + `k_audits` provenance + `tarraconian_hre` historicity join into tiled/indexed assets and JSON lookup bundles.
  - `web/` (Vite + TypeScript + React + Canvas/Leaflet) supporting pan/zoom, instant province picking, tier map modes (`c_`/`d_`/`k_`/`e_`/`h_`), holding type mode, 867 historicity mode, audit status mode, search, and full Title Inspector sidebar.
- **Exit Criteria:**
  - Data pipeline exits `0` with 100% landable province coverage matching `definition.csv`.
  - `npm run build` and TypeScript checks exit `0`.
  - Browser verification confirms smooth rendering, accurate province picking, tier switching, and provenance/historicity display.

### Milestone 2 — Full-Map Baseline Tier Shift & Regional 867 Provenance Passes
**Goal:** Achieve a valid full-map tier-shifted provenance graph from day 1, then execute prioritized regional 867 historical revisions (revising and replacing incomplete `k_audits/` drafts).

- **Prioritized Macro-Regions (Non-Overlapping Shards):**
  1. `western_europe` (Britannia, Francia, Iberia, Lotharingia)
  2. `central_northern_europe` (Germania, West Slavia, Scandinavia, Baltic)
  3. `mediterranean_mena` (Italia, Byzantium/Balkans, Maghreb, Egypt, Arabia, Persia)
  4. `eastern_europe_steppe` (Carpathia, Rus, Pontic-Caspian Steppe, Turan, Siberia)
  5. `east_se_asia` (`h_china` flattened, Goryeo, Japan, Tibet, SE Asia, Philippines)
  6. `india` (Rajastan, Deccan, Bengal)
  7. `africa` (West, Central, East Africa)
- **Exit Criteria:**
  - Global cross-region boundary manifest (`data/provenance/region_manifest.json`) maps 100% of landable provinces to exactly one macro-region (0 overlaps, 0 orphans).
  - Every title in every region conforms to `docs/PROVENANCE_SCHEMA.md` with non-empty `based_on` metadata and `historicity_867` join results.
  - `validate_provenance.py` reports 0 critical errors across all regions.

### Milestone 3 — Mod Generation (`mod/mpe867/`)
**Goal:** Compile the verified provenance graph and mechanical systems into a playable CK3 1.21.1 mod.

- **Deliverables:**
  - `mod/mpe867/descriptor.mod` and `mod/mpe867.mod`
  - `common/landed_titles/` (full tier-shifted hierarchy including `h_china` flattening and 6 titular super-`h_` titles)
  - `common/holdings/` (`unsettled_holding` + `unsettled_holding_district` using 1.21 District/parameter syntax)
  - `common/character_interactions/` & `common/decisions/` (`mpe867_found_holding_interaction`, rescaled custom title founding decisions, hegemony formation decision updates, `mpe867_is_true_hegemony_trigger`)
  - `common/casus_belli_types/` & `common/legends/` (tier-shifted CBs per `SPEC.md` §4.6, including 2-year `c_` truces, `mpe867_hegemony_partition_war_cb`, `mpe867_imperial_conquest_cb`, and Mythical Legend CB reset hooks)
  - `common/defines/`, `common/modifiers/`, & `common/buildings/` (tier-shifted core defines, modifiers, 80-year de jure drift, Royal Court `empire` gate, and `k_`-capital gating for Duchy Capital Buildings per `SPEC.md` §4.7)
  - `history/provinces/` (867 holding assignments including `unsettled_holding`) and `history/titles/` (867 de facto holders, shifted vassalage)
  - `common/flavorization/` (tier-shifted ruler and realm rank names from Vanilla CK3 + MPE's 8 files + core overrides per `SPEC.md` §4.8)
  - `common/scripted_effects/` (tier-shifted 867 character claims bridge & Legend CB reset hooks)
  - `localization/english/` (all shifted titles, cultural names, holdings, interactions, decisions, modifiers)
- **Exit Criteria:**
  - All automated Mod Verification Gates below pass with 0 critical errors.

### Milestone 4 — End-to-End Verification & Optional Live CK3 Smoke Test
**Goal:** Independently verify both the compiled mod and the web map viewer displaying the compiled mod.

- **Deliverables:**
  - Full validator report (`reports/mod_validation_report.json`) with 0 critical errors.
  - Web map tool rebuilt against `mod/mpe867/` and verified in browser.
  - Optional CK3 1.21.1 launch & `logs/error.log` check when `/mnt/windows` is mounted and user deploys to `/mnt/windows/Users/siarg/Documents/Paradox Interactive/Crusader Kings III/mod/`.

---

## Hard Automated Verification Gates (Definition of Done)

Every generated artifact must pass these deterministic checks run by an independent Verifier agent:

| Gate ID | Scope | Requirement | Severity |
| :--- | :--- | :--- | :--- |
| `V-SYNTAX` | All `.txt` / `.yml` mod files | Balanced Paradox `{}` braces, valid UTF-8 with BOM for `.yml` localization, no malformed keys | Critical |
| `V-PROVINCE` | `definition.csv` vs. `landed_titles` | 100% of landable province IDs mapped to **exactly one** `b_` inside a 1-barony `c_` (0 orphans, 0 duplicates) | Critical |
| `V-TREE` | `common/landed_titles/` | Valid strict hierarchy (`h_ → e_ → k_ → d_ → c_ → b_`), valid `capital =` references, no missing colors | Critical |
| `V-HEGEMONY` | `h_` titles & decisions | Exactly 6 titular super-`h_` titles + de jure `h_china` (no intermediate Chinese `e_` tier); `mpe867_is_true_hegemony_trigger` matches all 7 | Critical |
| `V-HOLDING` | `common/holdings/` & `history/provinces/` | Every `c_` capital `b_` has a valid 867 holding type (`castle`/`city`/`church`/`tribal`/`nomad`/`herder`/`temple_citadel`/`unsettled_holding`) | Critical |
| `V-HISTORY` | `history/titles/` | Every `c_` has a valid 867 holder; every `unsettled_holding` `c_` is held by its parent `d_` holder (or capital `c_` holder) | Critical |
| `V-LOC` | `localization/english/` | 100% of generated titles, cultural name keys (`cn_*`), holdings, and interactions have English localization entries | Critical |
| `V-867` | `tarraconian_hre` cross-check | Matched post-867 eponyms / modern / early-modern foundations must have either a pre-867 name resolution, `unsettled_holding` status, or explicit documented exception | Warning → Critical on reviewed regions |
| `V-VANILLA` | Optional `/mnt/windows/...` CK3 install | When mounted, cross-check overridden vanilla decisions/triggers/districts for missing or renamed 1.21.1 references | Warning / Critical if mounted |
| `V-WEB` | `tools/map_pipeline/` & `web/` | Pipeline exits `0`; TypeScript + `npm run build` exits `0`; browser check verifies rendering, tier modes, picking, and provenance display | Critical |
