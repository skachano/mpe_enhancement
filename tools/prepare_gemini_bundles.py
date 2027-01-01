"""Generate 38 self-contained drag-and-drop run folders under tmp_gemini_runs/
organized into wave1..wave4, each containing:
- <h_name>.json          (copy of data/provenance/<macro_region>/<h_name>.json)
- <h_name>_spatial.json  (copy of patches/spatial/<h_name>_spatial.json)
- PROVENANCE_SCHEMA.md   (copy of docs/PROVENANCE_SCHEMA.md)
- SPEC.md                (copy of SPEC.md)
- INSTRUCTIONS.md        (pre-filled bottom-up audit prompt for this exact shard)
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from tools.config import MACRO_REGIONS, get_paths

INSTRUCTIONS_TEMPLATE = """# Bottom-Up 867 CE Structural, Border, Capital & Toponym Audit — `{h_key}` ({h_name})

You are performing a bottom-up **1 January 867 CE** structural, border, capital, and toponym audit for a Crusader Kings III 1.21.1 mod (**"MPE 867: Baronies as Counties"**).

## Attached Files
1. `{h_filename}` — current provenance JSON (`target_file`: `{target_file}`, `schema_version: 1.0`, `e_={ce}`, `k_={ck}`, `d_={cd}`, `c_={cc}`)
2. `{spatial_filename}` — exact `provinces.png` + `adjacencies.csv` spatial graph (normalized `x`/`y` coordinates, `area_px`, `coastal`, touching `neighbors`, `straits`, and `external_neighbors` across `h_` boundaries). **Use this to guarantee every `d_` and `k_` is 100% geographically contiguous.**
3. `PROVENANCE_SCHEMA.md` — schema & controlled `historical_type` vocabulary.
4. `SPEC.md` — tier shift, `unsettled_holding`, and §5.3 Confederate Partition Continuity Rule.

## Current `e_` Kingdoms in `{target_file}`
{e_list}

## Tier Shift (+1 from vanilla CK3)
- `c_` = individual barony/holding (`province_id` is immutable; **NEVER** drop, rename keys of, or invent `c_` titles)
- `d_` = shifted county (local 867 territorial cell: `pagus`, `gau`, `shire`, `opole`, `zupa`, `tuath`, `cantref`, `fylki`, `kihelkond`, river-pasture corridor, `qabila`, `dirah`, `kafu`, etc.)
- `k_` = shifted duchy (named 867 tribe, petty kingdom, march, theme, `jiedushi`, or vassal duchy)
- `e_` = shifted kingdom (867 kingdom, supra-tribal sphere, or peer-kingdom continuity subdivision for Confederate Partition)
- `h_` = shifted empire / hegemony

## Audit Procedure (Bottom-Up from `c_` Upward)
1. **`c_` (Baronies / Holdings):**
   - Audit `english_name`, `cultural_names`, and `holding_867`.
   - Replace post-867/modern/early-modern names (including MPE-only `unmatched_mpe_province` entries) with pre-867 settlements, local tributaries, directional river reaches, or landforms.
   - Clear stale post-867 `cultural_names` whenever `english_name` changes. Never duplicate `english_name` among sibling `c_` titles inside the same `d_`.
   - Set sparse/post-867 slots to `unsettled_holding` (or `herder_holding` on the steppe), removing anachronistic pagan-era `church_holding`s.
2. **`c_` -> `d_` (County Borders, Divisions & Capitals):**
   - Do **not** blindly keep MPE's county borders. Using `{spatial_filename}`, reassign misplaced `c_` baronies to geographically contiguous 867 `d_` counties, split oversized/multi-watershed `d_` counties, and merge accidental 1-barony fragments (unless authentic islands/city-states).
   - Ensure **every `d_`** has a valid settled `capital` (`holding_867 != "unsettled_holding"`) that is one of its own `c_` children, and align `d_`'s `english_name` with its 867 entity/capital.
3. **`d_` -> `k_` (Duchy Borders & Groupings):**
   - Group contiguous `d_` counties into authentic 867 `k_` units (tribes, stem-duchy subdivisions, themes, marches, `jiedushi`, confederations). Retire any emptied late-medieval `k_` titles.
4. **`k_` -> `e_` (Kingdom Belonging & `SPEC.md` §5.3 Continuity Rule):**
   - Verify every `k_` belongs to the right 867 `e_` kingdom.
   - Per `SPEC.md` §5.3, peer-kingdom post-867 continuity subdivisions (that should split via Confederate Partition) sit at `e_` under `h_` with `based_on.continuity_parent`; subordinate vassal duchies sit at `k_`.
   - Do **not** modify `is_true_hegemony` rules or touch titles outside `{target_file}`. If a title belongs in a neighboring `h_*.json` (visible in `external_neighbors`), list it under `cross_file_requests` instead of `reparent`.

## Required Output Format
**DO NOT output the full JSON file.** Return **ONLY** a single valid JSON patch object (to be saved as `patches/pending/{h_key}_patch.json`) using this exact schema:

```json
{{
  "target_file": "{target_file}",
  "summary": "Concise summary of bottom-up 867 changes for {h_key}",
  "create_titles": {{
    "d_example": {{
      "tier": "d",
      "parent": "k_example",
      "capital": "c_example",
      "english_name": "Example",
      "cultural_names": {{}},
      "based_on": {{
        "mpe_titles": ["c_source"],
        "historical_entity": "Authentic 867 entity",
        "historical_type": "opole",
        "continuity_parent": null,
        "sources": ["Historical source"],
        "notes": "Why created for 867"
      }}
    }}
  }},
  "reparent": {{
    "c_barony": "d_new_county",
    "d_county": "k_new_duchy",
    "k_duchy": "e_target_kingdom"
  }},
  "set_capital": {{
    "d_county": "c_settled_capital"
  }},
  "update_titles": {{
    "c_barony": {{
      "english_name": "Pre-867 Name",
      "cultural_names": {{}},
      "holding_867": "unsettled_holding",
      "based_on": {{
        "historical_entity": "Pre-867 Entity",
        "historical_type": "hydronym",
        "notes": "Rationale"
      }}
    }}
  }},
  "retire_titles": ["d_empty_old_county"],
  "cross_file_requests": [
    {{
      "title_key": "d_border_case",
      "target_file": "other_region/h_other.json",
      "target_parent": "k_other",
      "rationale": "Why this belongs across the h_ boundary"
    }}
  ]
}}
```

## Hard Invariants
- Every `c_` key in `{h_filename}` must remain assigned to a valid `d_` (`0` dropped or invented provinces).
- Only include a key in `retire_titles` after all of its children are moved in `reparent`.
- Use only `historical_type` values from `PROVENANCE_SCHEMA.md`.
- Every `d_` and `k_` must be geographically contiguous according to `{spatial_filename}` (`neighbors` + `straits`) and have a settled `c_` capital.
"""


def wave_for_index(idx: int) -> str:
    if idx <= 7:
        return "wave1_europe"
    if idx <= 17:
        return "wave2_mena_steppe"
    if idx <= 28:
        return "wave3_asia_north"
    return "wave4_india_africa"


def prepare_bundles() -> int:
    paths = get_paths()
    out_root = paths.workspace_root / "tmp_gemini_runs"
    if out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True)

    schema_src = paths.workspace_root / "docs" / "PROVENANCE_SCHEMA.md"
    spec_src = paths.workspace_root / "SPEC.md"
    spatial_dir = paths.workspace_root / "patches" / "spatial"

    rows = []
    for p in sorted(paths.provenance_dir.rglob("*.json")):
        if p.name in ("region_manifest.json", "titular_hegemonies.json"):
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        mr = doc["macro_region"]
        rel = str(p.relative_to(paths.provenance_dir))
        t = doc["titles"]
        hk = [k for k, v in t.items() if v["tier"] == "h"][0]
        rows.append((MACRO_REGIONS.index(mr), mr, rel, p, hk, t))

    rows.sort(key=lambda r: (r[0], r[2]))

    for idx, (_, mr, rel, src_path, hk, t) in enumerate(rows, 1):
        wave = wave_for_index(idx)
        run_dir = out_root / wave / f"{idx:02d}_{hk}"
        run_dir.mkdir(parents=True, exist_ok=True)

        spatial_src = spatial_dir / f"{hk}_spatial.json"
        if not spatial_src.is_file():
            raise FileNotFoundError(f"Missing spatial file: {spatial_src}")

        shutil.copy2(src_path, run_dir / src_path.name)
        shutil.copy2(spatial_src, run_dir / spatial_src.name)
        shutil.copy2(schema_src, run_dir / "PROVENANCE_SCHEMA.md")
        shutil.copy2(spec_src, run_dir / "SPEC.md")

        e_keys = sorted([k for k, v in t.items() if v["tier"] == "e"])
        e_list = "\n".join(
            f"- `{ek}` — {t[ek]['english_name']} (`{len(t[ek].get('children') or [])}` `k_`)"
            for ek in e_keys
        )
        ce = len(e_keys)
        ck = sum(1 for v in t.values() if v["tier"] == "k")
        cd = sum(1 for v in t.values() if v["tier"] == "d")
        cc = sum(1 for v in t.values() if v["tier"] == "c")

        instructions = INSTRUCTIONS_TEMPLATE.format(
            h_key=hk,
            h_name=t[hk]["english_name"],
            h_filename=src_path.name,
            spatial_filename=spatial_src.name,
            target_file=rel,
            ce=ce,
            ck=ck,
            cd=cd,
            cc=cc,
            e_list=e_list,
        )
        (run_dir / "INSTRUCTIONS.md").write_text(instructions, encoding="utf-8")

    # Ensure patches/pending exists for saving results
    (paths.workspace_root / "patches" / "pending").mkdir(parents=True, exist_ok=True)
    print(f"Prepared {len(rows)} run bundles under {out_root}")
    return 0


if __name__ == "__main__":
    sys.exit(prepare_bundles())
