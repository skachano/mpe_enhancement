"""Build data/province_adjacency.json and all 38 per-h_ patches/spatial/<h_name>_spatial.json files.

Combines:
- web/public/data/_raw_png_adjacency.json (exact 4-neighbor pixel adjacency + centroids + coastal from provinces.png)
- existing_mods/3726274827/map_data/adjacencies.csv (sea-strait and large-river crossings)
- data/provenance/**/*.json (maps province_id <-> c_ key and target h_ file)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from tools.config import get_paths


def load_strait_adjacencies(adjacencies_csv: Path) -> list[tuple[int, int, str]]:
    crossings: list[tuple[int, int, str]] = []
    if not adjacencies_csv.is_file():
        return crossings
    for raw in adjacencies_csv.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("From;"):
            continue
        parts = line.split(";")
        if len(parts) < 3:
            continue
        try:
            a, b = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        ctype = parts[2].strip()
        if a > 0 and b > 0 and ctype in ("sea", "river_large"):
            crossings.append((a, b, ctype))
    return crossings


def export_spatial_packs() -> dict[str, Any]:
    paths = get_paths()
    raw_path = paths.web_dir / "public" / "data" / "_raw_png_adjacency.json"
    if not raw_path.is_file():
        raise FileNotFoundError(
            f"Missing {raw_path}. Run: docker exec mpe_enhancement-web-1 node /app/scripts/extract_png_adjacency.mjs"
        )

    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    raw_provs: dict[str, dict[str, Any]] = raw["provinces"]

    # Merge sea/river_large crossings from adjacencies.csv
    strait_map: dict[int, set[int]] = {}
    adjacencies_csv = paths.mpe_map_data_dir / "adjacencies.csv"
    crossings = load_strait_adjacencies(adjacencies_csv)
    for a, b, _ in crossings:
        if str(a) in raw_provs and str(b) in raw_provs:
            strait_map.setdefault(a, set()).add(b)
            strait_map.setdefault(b, set()).add(a)

    # Index all c_ titles by province_id across all 38 landed h_ files
    pid_to_c: dict[int, tuple[str, str]] = {}  # pid -> (c_key, rel_file)
    file_c_keys: dict[str, list[tuple[str, int]]] = {}

    for json_path in sorted(paths.provenance_dir.rglob("*.json")):
        if json_path.name in ("region_manifest.json", "titular_hegemonies.json"):
            continue
        rel = str(json_path.relative_to(paths.provenance_dir))
        doc = json.loads(json_path.read_text(encoding="utf-8"))
        entries: list[tuple[str, int]] = []
        for tkey, tobj in (doc.get("titles") or {}).items():
            if tobj.get("tier") == "c":
                pid = int(tobj["province_id"])
                pid_to_c[pid] = (tkey, rel)
                entries.append((tkey, pid))
        file_c_keys[rel] = sorted(entries)

    # Save global cached data/province_adjacency.json
    global_adj: dict[str, Any] = {
        "map_width": raw["width"],
        "map_height": raw["height"],
        "landable_provinces": len(raw_provs),
        "strait_crossings_merged": len(crossings),
        "provinces": {},
    }
    for pid_str, info in raw_provs.items():
        pid = int(pid_str)
        straits = sorted(strait_map.get(pid, set()))
        global_adj["provinces"][pid_str] = {
            "x": info["x"],
            "y": info["y"],
            "area_px": info["area_px"],
            "coastal": info["coastal"],
            "neighbors": info["neighbors"],
            "straits": straits,
        }

    global_out = paths.workspace_root / "data" / "province_adjacency.json"
    global_out.parent.mkdir(parents=True, exist_ok=True)
    global_out.write_text(json.dumps(global_adj, separators=(",", ":")), encoding="utf-8")

    # Export all 38 per-h_ spatial packs into patches/spatial/
    spatial_dir = paths.workspace_root / "patches" / "spatial"
    spatial_dir.mkdir(parents=True, exist_ok=True)

    pack_count = 0
    for rel, c_entries in sorted(file_c_keys.items()):
        stem = Path(rel).stem  # e.g. h_russia
        pack_baronies: dict[str, Any] = {}
        for c_key, pid in c_entries:
            info = raw_provs.get(str(pid))
            if not info:
                pack_baronies[c_key] = {
                    "pid": pid,
                    "x": None,
                    "y": None,
                    "area_px": 0,
                    "coastal": False,
                    "neighbors": [],
                    "straits": [],
                    "external_neighbors": {},
                }
                continue

            in_neighbors: list[str] = []
            ext_neighbors: dict[str, str] = {}
            for npid in info["neighbors"]:
                target = pid_to_c.get(npid)
                if not target:
                    continue
                nc_key, n_rel = target
                if n_rel == rel:
                    in_neighbors.append(nc_key)
                else:
                    ext_neighbors[nc_key] = n_rel

            strait_keys: list[str] = []
            for spid in sorted(strait_map.get(pid, set())):
                target = pid_to_c.get(spid)
                if not target:
                    continue
                sc_key, s_rel = target
                if s_rel == rel:
                    strait_keys.append(sc_key)
                else:
                    ext_neighbors[sc_key] = s_rel

            pack_baronies[c_key] = {
                "pid": pid,
                "x": info["x"],
                "y": info["y"],
                "area_px": info["area_px"],
                "coastal": info["coastal"],
                "neighbors": sorted(in_neighbors),
                "straits": sorted(strait_keys),
                "external_neighbors": dict(sorted(ext_neighbors.items())),
            }

        pack_obj = {
            "target_file": rel,
            "coordinate_system": "Normalized [0..1] on 9216x4608 map (x: 0=West..1=East, y: 0=North..1=South)",
            "barony_count": len(pack_baronies),
            "baronies": pack_baronies,
        }
        (spatial_dir / f"{stem}_spatial.json").write_text(
            json.dumps(pack_obj, separators=(",", ":"), ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        pack_count += 1

    # Remove temp raw file so web/public/data stays clean
    raw_path.unlink(missing_ok=True)

    return {
        "global_adjacency_file": str(global_out.relative_to(paths.workspace_root)),
        "spatial_packs_written": pack_count,
        "landable_provinces_indexed": len(raw_provs),
        "strait_crossings_loaded": len(crossings),
    }


def main() -> int:
    summary = export_spatial_packs()
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
