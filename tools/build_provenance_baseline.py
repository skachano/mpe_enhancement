"""Deterministic full-map baseline provenance generator (schema_version 1.0).

Generates 100%-coverage shifted provenance JSON files across all 7 macro-regions under
`data/provenance/` from:
1. MPE 1.21.2 (`existing_mods/3726274827/`) landed titles, holdings, and English localization.
2. `~/code/personal/tarraconian_hre/` (`barony_audit_*.json` + `audit_discrepancy_register.md`)
   via `tools/validator/tarraconian_join.py` 3-tier precedence.

Skips all empty nested titular shells (~161 inside the 38 de jure roots + 9 landless Chinese
ministries + extra/ecclesiastical shells), flattens `h_china` (25 `e_` circuits directly under
`h_china` + 5 former `e_` macro-circuits emitted as titular `h_` division titles), emits the 6
titular super-`h_` hegemonies, resolves all shifted capitals deterministically in-subtree, and
writes a clean 38-root `data/provenance/region_manifest.json`.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Any

from tools.config import (
    DE_JURE_TRUE_HEGEMONIES,
    MACRO_REGIONS,
    START_DATE,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    get_paths,
)
from tools.map_pipeline.build_map_data import (
    EMPIRE_TO_MACRO_REGION,
    _holding_to_historical_type,
    _load_867_holdings,
    _load_english_loc_map,
    _parse_color,
    _pretty_name,
    _shift_prefix,
)
from tools.paradox_parser import (
    Block,
    load_definition_csv,
    load_non_landable_provinces,
    parse_file,
)
from tools.validator.tarraconian_join import (
    load_tarraconian_barony_audits,
    load_tarraconian_discrepancy_register,
    resolve_mpe_barony_historicity,
)

TITLE_PREFIXES = ("h_", "e_", "k_", "d_", "c_", "b_")

SUPER_HEGEMONY_REGION: dict[str, str] = {
    "h_carolingian": "western_europe",
    "h_roman_empire": "mediterranean_mena",
    "h_roman_republic": "mediterranean_mena",
    "h_eastern_roman_empire": "mediterranean_mena",
    "h_dar_al_islam": "mediterranean_mena",
    "h_india": "india",
}

CHINA_DIVISION_E_KEYS: tuple[str, ...] = (
    "e_zhongyuan",
    "e_yongliang",
    "e_jingyang",
    "e_liangyi",
    "e_lingnan",
)


def _extract_cultural_names(block: Block) -> dict[str, str]:
    cn_dict: dict[str, str] = {}
    cn_block = block.get("cultural_names")
    if isinstance(cn_block, Block):
        for nl, cn_key in cn_block.items():
            if isinstance(cn_key, str) and not cn_key.startswith(("cn_tarr_", "x_script_")):
                cn_dict[nl] = cn_key
    return cn_dict


def _make_titular_h_entry(
    hkey: str,
    mpe_source_key: str,
    mpe_block: Block | None,
    loc_map: dict[str, str],
    is_true_heg: bool,
    source_file: str,
    notes: str,
) -> dict[str, Any]:
    color = _parse_color(mpe_block) if mpe_block is not None else [180, 140, 60]
    cn = _extract_cultural_names(mpe_block) if mpe_block is not None else {}
    english_name = loc_map.get(mpe_source_key, _pretty_name(hkey))
    return {
        "tier": "h",
        "parent": None,
        "capital": None,
        "color": color,
        "is_titular": True,
        "is_true_hegemony": is_true_heg,
        "english_name": english_name,
        "cultural_names": cn,
        "based_on": {
            "mpe_titles": [mpe_source_key],
            "historical_entity": english_name,
            "historical_type": "hegemony" if is_true_heg else "empire",
            "sources": [f"existing_mods/3726274827/common/landed_titles/{source_file}"],
            "notes": notes,
        },
        "historicity_867": None,
        "children": [],
    }


def _resolve_shifted_capitals(titles: dict[str, dict[str, Any]], mpe_raw_caps: dict[str, str | None]) -> None:
    """Resolve `capital` deterministically in-subtree for all non-titular titles in `titles`."""
    first_c_cache: dict[str, str | None] = {}

    def first_c(k: str) -> str | None:
        if k in first_c_cache:
            return first_c_cache[k]
        obj = titles.get(k)
        if obj is None:
            return None
        if obj["tier"] == "c":
            first_c_cache[k] = k
            return k
        for ch in obj.get("children") or []:
            res = first_c(ch)
            if res is not None:
                first_c_cache[k] = res
                return res
        first_c_cache[k] = None
        return None

    def is_descendant(cand_c: str, ancestor: str) -> bool:
        cur: str | None = cand_c
        seen: set[str] = set()
        while cur and cur not in seen:
            if cur == ancestor:
                return True
            seen.add(cur)
            cur = titles.get(cur, {}).get("parent")
        return False

    for tier in ("c", "d", "k", "e", "h"):
        for tkey, obj in titles.items():
            if obj["tier"] != tier or obj.get("is_titular"):
                continue
            if tier == "c":
                obj["capital"] = tkey
            elif tier == "d":
                obj["capital"] = first_c(tkey)
            else:
                mpe_cap = mpe_raw_caps.get(tkey)
                chosen: str | None = None
                if isinstance(mpe_cap, str) and mpe_cap.startswith("c_"):
                    sd_key = _shift_prefix(mpe_cap, "d")
                    sd_cap = titles.get(sd_key, {}).get("capital")
                    if isinstance(sd_cap, str) and is_descendant(sd_cap, tkey):
                        chosen = sd_cap
                if chosen is None:
                    chosen = first_c(tkey)
                obj["capital"] = chosen


def build_provenance_baseline(
    provenance_dir: Path | None = None,
    clean: bool = True,
) -> dict[str, Any]:
    """Generate full 24,709-province baseline provenance JSON files + region_manifest.json."""
    paths = get_paths()
    out_dir = provenance_dir or paths.provenance_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    definitions = load_definition_csv(paths.mpe_definition_csv)
    non_landable = load_non_landable_provinces(paths.mpe_default_map)
    landable_pids = set(definitions.keys()) - non_landable

    loc_map = _load_english_loc_map(paths.mpe_base_dir / "localization" / "english")
    holdings_867 = _load_867_holdings(paths.mpe_base_dir / "history" / "provinces")
    barony_audits = load_tarraconian_barony_audits(
        paths.tarraconian_anachronicity_dir, paths.tarraconian_replacements_dir
    )
    discrepancy_register = load_tarraconian_discrepancy_register(
        paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    )

    # Collect raw MPE blocks for the 6 titular super-h_ titles & 5 Chinese division e_ titles
    special_blocks: dict[str, tuple[Block, str]] = {}

    # Walk MPE landed titles keeping ONLY subtrees with >= 1 landable province
    # Record per-root title trees grouped by (macro_region, root_mpe_key)
    root_trees: dict[str, dict[str, Any]] = {}
    root_mpe_caps: dict[str, dict[str, str | None]] = {}
    landed_roots: set[str] = set()

    def walk_landed(
        block: Block,
        source_file: str,
        root_key: str | None,
        ancestors: dict[str, str | None],
    ) -> list[dict[str, Any]]:
        nodes: list[dict[str, Any]] = []
        for entry in block.entries:
            if entry.key is None or not isinstance(entry.value, Block):
                continue
            tkey = entry.key
            if not tkey.startswith(TITLE_PREFIXES):
                continue
            sub = entry.value
            tier = tkey[0]

            if tkey in TITULAR_SUPER_HEGEMONIES or tkey in CHINA_DIVISION_E_KEYS:
                special_blocks[tkey] = (sub, source_file)

            rk = root_key if root_key is not None else tkey
            if tier == "b":
                raw_p = sub.get("province")
                if not isinstance(raw_p, str):
                    continue
                try:
                    pid = int(raw_p)
                except ValueError:
                    continue
                if pid not in landable_pids:
                    continue
                landed_roots.add(rk)
                nodes.append(
                    {
                        "mpe_key": tkey,
                        "tier": "b",
                        "pid": pid,
                        "block": sub,
                        "source_file": source_file,
                        "mpe_c": ancestors.get("c"),
                        "children": [],
                    }
                )
            else:
                next_anc = dict(ancestors)
                next_anc[tier] = tkey
                sub_nodes = walk_landed(sub, source_file, rk, next_anc)
                if sub_nodes:
                    nodes.append(
                        {
                            "mpe_key": tkey,
                            "tier": tier,
                            "pid": None,
                            "block": sub,
                            "source_file": source_file,
                            "mpe_c": None,
                            "children": sub_nodes,
                        }
                    )
        return nodes

    top_nodes: list[dict[str, Any]] = []
    for txt in sorted(paths.mpe_landed_titles_dir.glob("*.txt")):
        top_nodes.extend(
            walk_landed(
                parse_file(txt),
                txt.name,
                None,
                {"h": None, "e": None, "k": None, "d": None, "c": None, "b": None},
            )
        )

    # Convert each of the 38 landed MPE root trees into shifted schema_version 1.0 titles
    mpe_c_capitals: dict[str, str | None] = {}

    def _index_c_capitals(node: dict[str, Any]) -> None:
        if node["tier"] == "c":
            cap = node["block"].get("capital")
            b_keys = [ch["mpe_key"] for ch in node["children"] if ch["mpe_key"].startswith("b_")]
            if isinstance(cap, str) and (not b_keys or cap in b_keys):
                mpe_c_capitals[node["mpe_key"]] = cap
            else:
                mpe_c_capitals[node["mpe_key"]] = b_keys[0] if b_keys else None
        for ch in node["children"]:
            _index_c_capitals(ch)

    for rn in top_nodes:
        _index_c_capitals(rn)

    def _emit_shifted_subtree(
        node: dict[str, Any],
        parent_shifted_key: str | None,
        is_china_root: bool,
        titles_out: dict[str, dict[str, Any]],
        raw_caps_out: dict[str, str | None],
        flattened_from_e: str | None = None,
    ) -> list[str]:
        mkey = node["mpe_key"]
        tier = node["tier"]
        blk: Block = node["block"]
        src_file = node["source_file"]

        # Flatten intermediate e_ layer under h_china
        if is_china_root and tier == "e":
            circuit_keys: list[str] = []
            for ch in node["children"]:
                circuit_keys.extend(
                    _emit_shifted_subtree(
                        ch,
                        parent_shifted_key="h_china",
                        is_china_root=True,
                        titles_out=titles_out,
                        raw_caps_out=raw_caps_out,
                        flattened_from_e=mkey,
                    )
                )
            return circuit_keys

        if tier == "b":
            skey = _shift_prefix(mkey, "c")
            stier = "c"
        elif tier == "c":
            skey = _shift_prefix(mkey, "d")
            stier = "d"
        elif tier == "d":
            skey = _shift_prefix(mkey, "k")
            stier = "k"
        elif tier == "k":
            skey = _shift_prefix(mkey, "e")
            if is_china_root and skey in CHINA_DIVISION_E_KEYS:
                skey = f"{skey}_circuit"
            stier = "e"
        elif tier == "e":
            skey = _shift_prefix(mkey, "h")
            stier = "h"
        else:  # h_china
            skey = mkey
            stier = "h"

        child_shifted_keys: list[str] = []
        for ch in node["children"]:
            child_shifted_keys.extend(
                _emit_shifted_subtree(
                    ch,
                    parent_shifted_key=skey,
                    is_china_root=is_china_root,
                    titles_out=titles_out,
                    raw_caps_out=raw_caps_out,
                    flattened_from_e=None,
                )
            )

        eng_name = loc_map.get(mkey, _pretty_name(mkey))
        color = _parse_color(blk)
        cn = _extract_cultural_names(blk)
        sources = [f"existing_mods/3726274827/common/landed_titles/{src_file}"]

        if stier == "c":
            pid = node["pid"]
            hld = holdings_867.get(pid, "unsettled_holding")
            mpe_c = node["mpe_c"]
            mpe_c_cap = mpe_c_capitals.get(mpe_c or "")
            hist_867 = resolve_mpe_barony_historicity(
                mkey, mpe_c, mpe_c_cap, barony_audits, discrepancy_register
            )
            if hist_867["tarraconian_audit_match"] is not None:
                if hist_867["tarraconian_audit_match"].startswith("b_"):
                    sources.append("tarraconian_hre/data/anachronicity_audit/barony_audit_e_west_slavia.json")
                else:
                    sources.append("tarraconian_hre/audit_discrepancy_register.md")
            titles_out[skey] = {
                "tier": "c",
                "parent": parent_shifted_key,
                "capital": skey,
                "province_id": pid,
                "barony_key": mkey,
                "holding_867": hld,
                "color": color,
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": eng_name,
                "cultural_names": cn,
                "based_on": {
                    "mpe_titles": [mkey],
                    "historical_entity": eng_name,
                    "historical_type": _holding_to_historical_type(hld),
                    "sources": sources,
                    "notes": f"Promoted from MPE barony {mkey} (province {pid}) to 1-barony county {skey}.",
                },
                "historicity_867": hist_867,
                "children": [],
            }
            raw_caps_out[skey] = skey
        else:
            is_true_heg = skey in TRUE_HEGEMONIES
            if stier == "d":
                htype = "county"
            elif stier == "k":
                htype = "realm"
            elif stier == "e":
                htype = "kingdom"
            else:
                htype = "hegemony" if is_true_heg else "empire"

            if flattened_from_e:
                note = (
                    f"Shifted from MPE {mkey} directly under h_china "
                    f"(flattened intermediate {flattened_from_e} to titular h_{flattened_from_e[2:]})."
                )
            elif skey == "h_china":
                note = "De jure h_china hegemony with flattened circuit e_ children."
            else:
                note = f"Baseline tier shift from MPE {mkey} to {skey}."

            mpe_cap = blk.get("capital")
            raw_caps_out[skey] = mpe_cap if isinstance(mpe_cap, str) else None

            titles_out[skey] = {
                "tier": stier,
                "parent": parent_shifted_key,
                "capital": None,
                "color": color,
                "is_titular": False,
                "is_true_hegemony": is_true_heg,
                "english_name": eng_name,
                "cultural_names": cn,
                "based_on": {
                    "mpe_titles": [mkey],
                    "historical_entity": eng_name,
                    "historical_type": htype,
                    "sources": sources,
                    "notes": note,
                },
                "historicity_867": None,
                "children": child_shifted_keys,
            }
        return [skey]

    for rn in top_nodes:
        mpe_root = rn["mpe_key"]
        if mpe_root not in landed_roots:
            continue
        titles_map: dict[str, dict[str, Any]] = {}
        raw_caps: dict[str, str | None] = {}
        _emit_shifted_subtree(
            rn,
            parent_shifted_key=None,
            is_china_root=(mpe_root in DE_JURE_TRUE_HEGEMONIES),
            titles_out=titles_map,
            raw_caps_out=raw_caps,
        )
        _resolve_shifted_capitals(titles_map, raw_caps)
        root_trees[mpe_root] = titles_map

    # Clean existing region JSONs if requested
    if clean:
        for mr in MACRO_REGIONS:
            mr_dir = out_dir / mr
            if mr_dir.is_dir():
                for old_json in mr_dir.glob("*.json"):
                    old_json.unlink()

    today_iso = datetime.date.today().isoformat()
    files_written: list[str] = []
    region_roots: dict[str, list[str]] = {mr: [] for mr in MACRO_REGIONS}
    total_titles = 0
    total_provinces = 0

    for mpe_root in sorted(root_trees.keys()):
        if mpe_root not in EMPIRE_TO_MACRO_REGION:
            raise KeyError(f"Unmapped landed de jure root: {mpe_root!r}")
        mr = EMPIRE_TO_MACRO_REGION[mpe_root]
        region_roots[mr].append(mpe_root)
        shifted_root = mpe_root if mpe_root in DE_JURE_TRUE_HEGEMONIES else _shift_prefix(mpe_root, "h")

        doc = {
            "schema_version": "1.0",
            "macro_region": mr,
            "file_id": shifted_root,
            "start_date": START_DATE,
            "status": "draft",
            "revision": 1,
            "last_updated": today_iso,
            "titles": root_trees[mpe_root],
        }
        dest = out_dir / mr / f"{shifted_root}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        files_written.append(str(dest.relative_to(out_dir)))
        total_titles += len(root_trees[mpe_root])
        total_provinces += sum(1 for v in root_trees[mpe_root].values() if v["tier"] == "c")

    # Emit titular hegemony shards (6 super-h_ + 5 Chinese division h_)
    titular_by_region: dict[str, dict[str, dict[str, Any]]] = {}
    for super_h in sorted(TITULAR_SUPER_HEGEMONIES):
        mr = SUPER_HEGEMONY_REGION[super_h]
        blk, src_file = special_blocks.get(super_h, (None, "00_landed_titles.txt"))
        titular_by_region.setdefault(mr, {})[super_h] = _make_titular_h_entry(
            hkey=super_h,
            mpe_source_key=super_h,
            mpe_block=blk,
            loc_map=loc_map,
            is_true_heg=True,
            source_file=src_file,
            notes=f"Decision-formed titular super-hegemony {super_h} (0 de jure provinces in 867).",
        )

    for old_e in CHINA_DIVISION_E_KEYS:
        div_h = _shift_prefix(old_e, "h")
        blk, src_file = special_blocks.get(old_e, (None, "02_china.txt"))
        titular_by_region.setdefault("east_se_asia", {})[div_h] = _make_titular_h_entry(
            hkey=div_h,
            mpe_source_key=old_e,
            mpe_block=blk,
            loc_map=loc_map,
            is_true_heg=False,
            source_file=src_file,
            notes=f"Former intermediate Chinese circuit {old_e} converted to titular regional h_ title.",
        )

    for mr, tmap in sorted(titular_by_region.items()):
        doc = {
            "schema_version": "1.0",
            "macro_region": mr,
            "file_id": "titular_hegemonies",
            "start_date": START_DATE,
            "status": "draft",
            "revision": 1,
            "last_updated": today_iso,
            "titles": tmap,
        }
        dest = out_dir / mr / "titular_hegemonies.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        files_written.append(str(dest.relative_to(out_dir)))
        total_titles += len(tmap)

    # Write clean 38-root region_manifest.json
    manifest_obj = {
        "schema_version": "1.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "landable_provinces_total": len(landable_pids),
        "macro_regions": {
            mr: {
                "priority": idx + 1,
                "baseline_mpe_roots": sorted(region_roots[mr]),
                "status": "pending",
            }
            for idx, mr in enumerate(MACRO_REGIONS)
        },
    }
    (out_dir / "region_manifest.json").write_text(
        json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8"
    )

    return {
        "provenance_dir": str(out_dir),
        "files_written": len(files_written),
        "total_titles": total_titles,
        "total_provinces": total_provinces,
        "landable_provinces_total": len(landable_pids),
        "roots_count": sum(len(v) for v in region_roots.values()),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build deterministic 100%-coverage baseline provenance under data/provenance/."
    )
    parser.add_argument("--provenance-dir", type=Path, default=None)
    parser.add_argument("--no-clean", action="store_true", help="Do not delete old region JSONs before writing.")
    args = parser.parse_args(argv)

    summary = build_provenance_baseline(
        provenance_dir=args.provenance_dir,
        clean=not args.no_clean,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
