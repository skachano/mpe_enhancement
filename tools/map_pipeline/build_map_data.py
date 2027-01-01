"""Build static JSON + map raster assets in web/public/data/ for the local map viewer.

Pure Python 3 stdlib — parses:
- MPE 1.21.2 map_data/definition.csv + map_data/default.map
- MPE 1.21.2 common/landed_titles/*.txt (all 9 files)
- MPE 1.21.2 localization/english/**/*.yml (title names + cultural names)
- MPE 1.21.2 history/provinces/*.txt (867 holding types)
- data/provenance/**/*.json (when present, authoritative for shifted_titles & prov_shifted_chain)
- ~/code/personal/tarraconian_hre/ (barony_audit_*.json + audit_discrepancy_register.md)

Also copies provinces.png into web/public/data/provinces.png for self-contained Docker serving
and optionally writes data/provenance/region_manifest.json when --write-region-manifest is passed.
"""

from __future__ import annotations

import argparse
import colorsys
import datetime
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from tools.config import DE_JURE_TRUE_HEGEMONIES, MACRO_REGIONS, TRUE_HEGEMONIES, get_paths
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

LOC_LINE_RE = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"([^"]*)"')
TITLE_PREFIXES = ("h_", "e_", "k_", "d_", "c_", "b_")

# Canonical 38 de jure landed root -> macro-region partition (SPEC.md §2.1)
EMPIRE_TO_MACRO_REGION: dict[str, str] = {
    # Western Europe (3)
    "e_britannia": "western_europe",
    "e_france": "western_europe",
    "e_spain": "western_europe",
    # Central & Northern Europe (4)
    "e_germany": "central_northern_europe",
    "e_scandinavia": "central_northern_europe",
    "e_wendish_empire": "central_northern_europe",
    "e_west_slavia": "central_northern_europe",
    # Mediterranean & MENA (5)
    "e_arabia": "mediterranean_mena",
    "e_byzantium": "mediterranean_mena",
    "e_italy": "mediterranean_mena",
    "e_maghreb": "mediterranean_mena",
    "e_persia": "mediterranean_mena",
    # Eastern Europe & Steppe (8)
    "e_carpathia": "eastern_europe_steppe",
    "e_caspian-pontic_steppe": "eastern_europe_steppe",
    "e_mongolia": "eastern_europe_steppe",
    "e_russia": "eastern_europe_steppe",
    "e_siberia": "eastern_europe_steppe",
    "e_tartaria": "eastern_europe_steppe",
    "e_turan": "eastern_europe_steppe",
    "e_volga-ural": "eastern_europe_steppe",
    # East & SE Asia (10)
    "h_china": "east_se_asia",
    "e_amur": "east_se_asia",
    "e_andong": "east_se_asia",
    "e_goryeo": "east_se_asia",
    "e_japan": "east_se_asia",
    "e_kambuja": "east_se_asia",
    "e_nusantara": "east_se_asia",
    "e_srivijaya": "east_se_asia",
    "e_suvarnabhumi": "east_se_asia",
    "e_tibet": "east_se_asia",
    # India (3)
    "e_bengal": "india",
    "e_deccan": "india",
    "e_rajastan": "india",
    # Africa (5)
    "e_abyssinia": "africa",
    "e_azania": "africa",
    "e_guinea": "africa",
    "e_kanem_bornu": "africa",
    "e_mali": "africa",
}


def _pretty_name(key: str) -> str:
    stem = key.split("_", 1)[1] if "_" in key else key
    return stem.replace("_", " ").title()


def _parse_color(block: Block) -> list[int]:
    """Extract [r, g, b] ints (0..255) from a Paradox color block (RGB or HSV)."""
    color_val = block.get("color")
    if not isinstance(color_val, Block):
        return [140, 140, 140]
    nums: list[float] = []
    for v in color_val.values():
        if isinstance(v, str):
            try:
                nums.append(float(v))
            except ValueError:
                pass
    if len(nums) < 3:
        return [140, 140, 140]
    if color_val.tag == "hsv":
        r, g, b = colorsys.hsv_to_rgb(
            nums[0] % 1.0,
            max(0.0, min(1.0, nums[1])),
            max(0.0, min(1.0, nums[2])),
        )
        return [int(round(r * 255)), int(round(g * 255)), int(round(b * 255))]
    if max(nums[:3]) <= 1.0:
        return [int(round(c * 255)) for c in nums[:3]]
    return [max(0, min(255, int(round(c)))) for c in nums[:3]]


def _load_english_loc_map(loc_dir: Path) -> dict[str, str]:
    """Load English localization key -> string from localization/english/**/*.yml."""
    loc: dict[str, str] = {}
    if not loc_dir.is_dir():
        return loc
    files = sorted(loc_dir.rglob("*.yml"), key=lambda p: ("replace" in p.parts, str(p)))
    for yml in files:
        try:
            text = yml.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            m = LOC_LINE_RE.match(line)
            if m:
                loc[m.group(1)] = m.group(2)
    return loc


def _load_867_holdings(history_provinces_dir: Path) -> dict[int, str]:
    """Parse MPE history/provinces/*.txt to determine each province's 867 holding type."""
    holdings: dict[int, str] = {}
    if not history_provinces_dir.is_dir():
        return holdings
    for txt in sorted(history_provinces_dir.glob("*.txt")):
        try:
            root = parse_file(txt)
        except Exception:
            continue
        for entry in root.entries:
            if entry.key is None or not isinstance(entry.value, Block):
                continue
            try:
                pid = int(entry.key)
            except ValueError:
                continue
            h = entry.value.get("holding")
            holding_str = h if isinstance(h, str) else "unsettled_holding"
            for sub_key, sub_val in entry.value.items():
                if isinstance(sub_val, Block) and "." in sub_key:
                    parts = sub_key.split(".")
                    try:
                        yr = int(parts[0])
                    except ValueError:
                        continue
                    if yr <= 867:
                        dated_h = sub_val.get("holding")
                        if isinstance(dated_h, str):
                            holding_str = dated_h
            if holding_str == "none":
                holding_str = "unsettled_holding"
            holdings[pid] = holding_str
    return holdings


def _shift_prefix(key: str, target_tier: str) -> str:
    stem = key.split("_", 1)[1] if "_" in key else key
    return f"{target_tier}_{stem}"


def _holding_to_historical_type(holding: str) -> str:
    if holding == "unsettled_holding":
        return "unsettled_slot"
    if holding == "city_holding":
        return "city"
    if holding in ("church_holding", "temple_citadel_holding"):
        return "monastery"
    if holding == "castle_holding":
        return "fortress_seat"
    return "settlement"


def _resolve_baseline_shifted_capitals(shifted_titles: dict[str, dict[str, Any]]) -> None:
    """Resolve shifted supra-county capitals deterministically inside each title's subtree."""
    children_map: dict[str, list[str]] = {}
    for k, obj in shifted_titles.items():
        p = obj.get("parent")
        if isinstance(p, str):
            children_map.setdefault(p, []).append(k)
    for k, obj in shifted_titles.items():
        if not obj.get("children"):
            obj["children"] = children_map.get(k, [])

    first_c_cache: dict[str, str | None] = {}

    def first_c(k: str) -> str | None:
        if k in first_c_cache:
            return first_c_cache[k]
        obj = shifted_titles.get(k)
        if obj is None:
            return None
        if obj.get("tier") == "c":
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
            cur = shifted_titles.get(cur, {}).get("parent")
        return False

    for tier in ("c", "d", "k", "e", "h"):
        for k, obj in shifted_titles.items():
            if obj.get("tier") != tier or obj.get("isTitular"):
                continue
            if tier == "c":
                obj["capital"] = k
            elif tier == "d":
                obj["capital"] = first_c(k)
            else:
                raw_cap = obj.get("capital")
                chosen: str | None = None
                if isinstance(raw_cap, str) and raw_cap.startswith("c_"):
                    sd_cap_key = _shift_prefix(raw_cap, "d")
                    sd_cap = shifted_titles.get(sd_cap_key, {}).get("capital")
                    if isinstance(sd_cap, str) and is_descendant(sd_cap, k):
                        chosen = sd_cap
                if chosen is None:
                    chosen = first_c(k)
                obj["capital"] = chosen


def build_map_data(output_dir: Path, write_region_manifest: bool = False) -> dict[str, Any]:
    paths = get_paths()
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load definition.csv and default.map
    definitions = load_definition_csv(paths.mpe_definition_csv)
    non_landable = load_non_landable_provinces(paths.mpe_default_map)
    landable_pids = set(definitions.keys()) - non_landable

    # 2. Load English localization & 867 holdings
    loc_map = _load_english_loc_map(paths.mpe_base_dir / "localization" / "english")
    holdings_867 = _load_867_holdings(paths.mpe_base_dir / "history" / "provinces")

    # 3. Load optional tarraconian_hre 867 barony audits + Section 4 discrepancy register
    tarraconian_audits = load_tarraconian_barony_audits(
        paths.tarraconian_anachronicity_dir, paths.tarraconian_replacements_dir
    )
    discrepancy_register = load_tarraconian_discrepancy_register(
        paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    )

    # 4. Walk all 9 MPE landed_titles files
    mpe_titles: dict[str, dict[str, Any]] = {}
    prov_to_chain: dict[int, dict[str, str | None]] = {}
    landed_roots: set[str] = set()

    def walk(
        block: Block,
        ancestors: dict[str, str | None],
        root_key: str | None,
        source_file: str,
    ) -> list[str]:
        children: list[str] = []
        for entry in block.entries:
            if entry.key is None or not isinstance(entry.value, Block):
                continue
            if not entry.key.startswith(TITLE_PREFIXES):
                continue
            tkey = entry.key
            tier = tkey[0]
            sub = entry.value
            children.append(tkey)

            rk = root_key if root_key is not None else tkey

            cn_dict: dict[str, str] = {}
            cn_block = sub.get("cultural_names")
            if isinstance(cn_block, Block):
                for nl, cn_key in cn_block.items():
                    if isinstance(cn_key, str):
                        cn_dict[nl] = loc_map.get(cn_key, _pretty_name(cn_key))

            next_anc = dict(ancestors)
            next_anc[tier] = tkey

            sub_children = walk(sub, next_anc, rk, source_file)

            prov_id: int | None = None
            if tier == "b":
                raw_p = sub.get("province")
                if isinstance(raw_p, str):
                    try:
                        prov_id = int(raw_p)
                    except ValueError:
                        prov_id = None
                if prov_id is not None:
                    prov_to_chain[prov_id] = dict(next_anc)
                    if prov_id in landable_pids:
                        landed_roots.add(rk)

            parent_key = None
            for pt in ("c", "d", "k", "e", "h"):
                if pt != tier and ancestors.get(pt) is not None:
                    parent_key = ancestors[pt]
                    break

            raw_cap = sub.get("capital")
            if tier == "c":
                b_children = [ch for ch in sub_children if ch.startswith("b_")]
                resolved_cap = (
                    raw_cap
                    if isinstance(raw_cap, str) and (not b_children or raw_cap in b_children)
                    else (b_children[0] if b_children else None)
                )
            else:
                resolved_cap = raw_cap if isinstance(raw_cap, str) else None

            mpe_titles[tkey] = {
                "key": tkey,
                "tier": tier,
                "name": loc_map.get(tkey, _pretty_name(tkey)),
                "color": _parse_color(sub),
                "parent": parent_key,
                "capital": resolved_cap,
                "children": sub_children,
                "cn": cn_dict,
                "provinceId": prov_id,
                "sourceFile": source_file,
                "isTrueHeg": tkey in TRUE_HEGEMONIES,
            }
        return children

    for txt in sorted(paths.mpe_landed_titles_dir.glob("*.txt")):
        walk(
            parse_file(txt),
            {"h": None, "e": None, "k": None, "d": None, "c": None, "b": None},
            None,
            txt.name,
        )

    # 5. Load data/provenance/**/*.json FIRST as authoritative source for shifted_titles
    shifted_titles: dict[str, dict[str, Any]] = {}
    prov_shifted_chain: dict[int, dict[str, str | None]] = {}
    provenance_files_loaded = 0

    if paths.provenance_dir.is_dir():
        for pjson in sorted(paths.provenance_dir.rglob("*.json")):
            if pjson.name == "region_manifest.json":
                continue
            try:
                pdata = json.loads(pjson.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            provenance_files_loaded += 1
            file_status = str(pdata.get("status") or "draft")
            for tkey, tobj in (pdata.get("titles") or {}).items():
                if not isinstance(tobj, dict):
                    continue
                bo = tobj.get("based_on") or {}
                h867 = tobj.get("historicity_867")
                tier = str(tobj.get("tier") or tkey[0])
                entry_dict: dict[str, Any] = {
                    "key": tkey,
                    "tier": tier,
                    "name": tobj.get("english_name", _pretty_name(tkey)),
                    "color": tobj.get("color", [140, 140, 140]),
                    "parent": tobj.get("parent"),
                    "capital": tobj.get("capital"),
                    "children": list(tobj.get("children") or []),
                    "isTitular": bool(tobj.get("is_titular", False)),
                    "cn": {
                        nl: (
                            loc_map.get(cn_k, _pretty_name(cn_k))
                            if isinstance(cn_k, str) and cn_k.startswith("cn_")
                            else str(cn_k)
                        )
                        for nl, cn_k in (tobj.get("cultural_names") or {}).items()
                    },
                    "isTrueHeg": bool(tobj.get("is_true_hegemony", False)),
                    "basedOn": {
                        "mpeTitles": bo.get("mpe_titles", []),
                        "historicalEntity": bo.get("historical_entity", ""),
                        "historicalType": bo.get("historical_type", ""),
                        "sources": bo.get("sources", []),
                        "notes": bo.get("notes", ""),
                    },
                    "historicity867": (
                        {
                            "match": h867.get("tarraconian_audit_match"),
                            "anachronismType": h867.get("anachronism_type"),
                            "isHistorical867": h867.get("is_historical_at_867"),
                            "firstMentionYear": h867.get("first_mention_year"),
                            "pre867Names": list(h867.get("pre_867_historical_names") or []),
                            "replacementApplied": h867.get("replacement_applied"),
                            "exceptionReason": h867.get("exception_reason"),
                            "sourceUrl": h867.get("source_url"),
                        }
                        if isinstance(h867, dict)
                        else None
                    ),
                    "auditStatus": file_status,
                }
                if tier == "c":
                    entry_dict["provinceId"] = tobj.get("province_id")
                    entry_dict["baronyKey"] = tobj.get("barony_key")
                    entry_dict["holding867"] = tobj.get("holding_867")
                shifted_titles[tkey] = entry_dict

    # Rebuild prov_shifted_chain by walking parent pointers from every provenance c_ up to h_
    if provenance_files_loaded > 0:
        for tkey, tobj in shifted_titles.items():
            if tobj.get("tier") != "c":
                continue
            pid = tobj.get("provinceId")
            if not isinstance(pid, int) or isinstance(pid, bool):
                continue
            chain: dict[str, str | None] = {
                "b": tobj.get("baronyKey"),
                "c": tkey,
                "d": None,
                "k": None,
                "e": None,
                "h": None,
            }
            cur = tobj.get("parent")
            visited: set[str] = {tkey}
            while isinstance(cur, str) and cur in shifted_titles and cur not in visited:
                visited.add(cur)
                pobj = shifted_titles[cur]
                ptier = pobj.get("tier")
                if ptier in ("d", "k", "e", "h"):
                    chain[ptier] = cur
                cur = pobj.get("parent")
            prov_shifted_chain[pid] = chain

    # Synthesize MPE baseline shifted titles ONLY for landable provinces not covered by provenance
    fallback_synthesized: dict[str, dict[str, Any]] = {}
    for pid, chain in prov_to_chain.items():
        if pid not in landable_pids or pid in prov_shifted_chain:
            continue
        bkey = chain.get("b")
        ckey = chain.get("c")
        dkey = chain.get("d")
        kkey = chain.get("k")
        ekey = chain.get("e")
        hkey = chain.get("h")

        sc = _shift_prefix(bkey, "c") if bkey else None
        sd = _shift_prefix(ckey, "d") if ckey else None
        sk = _shift_prefix(dkey, "k") if dkey else None
        se = _shift_prefix(kkey, "e") if kkey else None
        if hkey in DE_JURE_TRUE_HEGEMONIES:
            sh = hkey
            if se in ("e_zhongyuan", "e_yongliang", "e_jingyang", "e_liangyi", "e_lingnan"):
                se = f"{se}_circuit"
        elif ekey:
            sh = _shift_prefix(ekey, "h")
        else:
            sh = hkey

        prov_shifted_chain[pid] = {"b": bkey, "c": sc, "d": sd, "k": sk, "e": se, "h": sh}

        mpe_c_entry = mpe_titles.get(ckey or "", {})
        mpe_c_cap = mpe_c_entry.get("capital")
        if not isinstance(mpe_c_cap, str):
            b_ch = [ch for ch in (mpe_c_entry.get("children") or []) if ch.startswith("b_")]
            mpe_c_cap = b_ch[0] if b_ch else None
        h_meta = (
            resolve_mpe_barony_historicity(
                bkey, ckey, mpe_c_cap, tarraconian_audits, discrepancy_register
            )
            if bkey
            else None
        )
        hld = holdings_867.get(pid, "unsettled_holding")

        pairs = [
            (sc, "c", bkey, sd),
            (sd, "d", ckey, sk),
            (sk, "k", dkey, se),
            (se, "e", kkey, sh),
            (sh, "h", hkey if hkey in DE_JURE_TRUE_HEGEMONIES else ekey, None),
        ]
        for shifted_k, tier, src_k, parent_k in pairs:
            if not shifted_k or shifted_k in shifted_titles:
                continue
            src = mpe_titles.get(src_k or "", {})
            if tier == "c":
                htype = _holding_to_historical_type(hld)
            elif tier == "d":
                htype = "county"
            elif tier == "k":
                htype = "realm"
            elif tier == "e":
                htype = "kingdom"
            else:
                htype = "hegemony" if shifted_k in TRUE_HEGEMONIES else "empire"

            entry_fb: dict[str, Any] = {
                "key": shifted_k,
                "tier": tier,
                "name": src.get("name", _pretty_name(shifted_k)),
                "color": src.get("color", [140, 140, 140]),
                "parent": parent_k,
                "capital": src.get("capital"),
                "children": [],
                "isTitular": False,
                "cn": src.get("cn", {}),
                "isTrueHeg": shifted_k in TRUE_HEGEMONIES,
                "basedOn": {
                    "mpeTitles": [src_k] if src_k else [],
                    "historicalEntity": src.get("name", _pretty_name(shifted_k)),
                    "historicalType": htype,
                    "sources": [
                        f"existing_mods/3726274827/common/landed_titles/{src.get('sourceFile', '00_landed_titles.txt')}"
                    ],
                    "notes": "Day-1 baseline tier shift from MPE 1.21.2 (awaiting regional 867 audit pass).",
                },
                "historicity867": (
                    {
                        "match": h_meta["tarraconian_audit_match"],
                        "anachronismType": h_meta["anachronism_type"],
                        "isHistorical867": h_meta["is_historical_at_867"],
                        "firstMentionYear": h_meta["first_mention_year"],
                        "pre867Names": h_meta["pre_867_historical_names"],
                        "replacementApplied": h_meta["replacement_applied"],
                        "exceptionReason": h_meta["exception_reason"],
                        "sourceUrl": h_meta["source_url"],
                    }
                    if tier == "c" and h_meta is not None
                    else None
                ),
                "auditStatus": "draft",
            }
            if tier == "c":
                entry_fb["provinceId"] = pid
                entry_fb["baronyKey"] = bkey
                entry_fb["holding867"] = hld
            shifted_titles[shifted_k] = entry_fb
            fallback_synthesized[shifted_k] = entry_fb

    if fallback_synthesized:
        _resolve_baseline_shifted_capitals(fallback_synthesized)

    # 6. Build compact provinces.json payload
    rgb_to_id: list[list[int]] = []
    provinces_payload: dict[str, dict[str, Any]] = {}
    tarraconian_matched = 0

    for pid, (r, g, b, def_name) in sorted(definitions.items()):
        rgb_to_id.append([r, g, b, pid])
        is_landable = pid in landable_pids
        mpe_c = prov_to_chain.get(pid, {})
        sh_c = prov_shifted_chain.get(pid, {})
        bkey = mpe_c.get("b")
        sc_key = sh_c.get("c")
        sc_entry = shifted_titles.get(sc_key) if sc_key else None
        h867 = sc_entry.get("historicity867") if isinstance(sc_entry, dict) else None

        if is_landable:
            hld_val = (
                (sc_entry.get("holding867") if isinstance(sc_entry, dict) else None)
                or holdings_867.get(pid, "unsettled_holding")
            )
            hist_type = (
                (h867.get("anachronismType") if isinstance(h867, dict) else None)
                or "unmatched_mpe_province"
            )
            audit_status = (
                (sc_entry.get("auditStatus") if isinstance(sc_entry, dict) else None)
                or "draft"
            )
            if isinstance(h867, dict) and h867.get("match"):
                tarraconian_matched += 1
        else:
            hld_val = "water_or_impassable"
            hist_type = "non_landable"
            audit_status = "non_landable"

        provinces_payload[str(pid)] = {
            "n": def_name,
            "l": 1 if is_landable else 0,
            "b": bkey,
            "c": sc_key,
            "d": sh_c.get("d"),
            "k": sh_c.get("k"),
            "e": sh_c.get("e"),
            "h": sh_c.get("h"),
            "mpeC": mpe_c.get("c"),
            "mpeD": mpe_c.get("d"),
            "mpeK": mpe_c.get("k"),
            "mpeE": mpe_c.get("e"),
            "mpeH": mpe_c.get("h"),
            "hld": hld_val,
            "hist": hist_type,
            "aud": audit_status,
        }

    # 7. Optionally write region_manifest.json (strictly restricted to 38 landed de jure roots)
    if write_region_manifest:
        region_empires: dict[str, list[str]] = {mr: [] for mr in MACRO_REGIONS}
        for emp in sorted(landed_roots):
            if emp not in EMPIRE_TO_MACRO_REGION:
                raise KeyError(f"Unmapped landed de jure root empire: {emp!r}")
            mr = EMPIRE_TO_MACRO_REGION[emp]
            if emp not in region_empires[mr]:
                region_empires[mr].append(emp)
        paths.provenance_dir.mkdir(parents=True, exist_ok=True)
        manifest_path = paths.provenance_dir / "region_manifest.json"
        manifest_obj = {
            "schema_version": "1.0",
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "landable_provinces_total": len(landable_pids),
            "macro_regions": {
                mr: {
                    "priority": idx + 1,
                    "baseline_mpe_roots": region_empires[mr],
                    "status": "pending",
                }
                for idx, mr in enumerate(MACRO_REGIONS)
            },
        }
        manifest_path.write_text(json.dumps(manifest_obj, indent=2), encoding="utf-8")

    # 8. Copy provinces.png & emit JSON bundles
    shutil.copy2(paths.mpe_provinces_png, output_dir / "provinces.png")

    manifest = {
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "mapWidth": 9216,
        "mapHeight": 4608,
        "totalProvinces": len(definitions),
        "landableProvinces": sum(1 for p in provinces_payload.values() if p["l"] == 1),
        "mpeTitleCount": len(mpe_titles),
        "shiftedTitleCount": len(shifted_titles),
        "provenanceFilesLoaded": provenance_files_loaded,
        "tarraconianAuditsLoaded": len(tarraconian_audits) + len(discrepancy_register),
        "tarraconianBaronyAuditsLoaded": len(tarraconian_audits),
        "tarraconianRegisterLoaded": len(discrepancy_register),
        "tarraconianMatchedProvinces": tarraconian_matched,
    }

    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (output_dir / "provinces.json").write_text(
        json.dumps({"rgbToId": rgb_to_id, "provinces": provinces_payload}, separators=(",", ":")),
        encoding="utf-8",
    )
    (output_dir / "titles.json").write_text(
        json.dumps({"shifted": shifted_titles, "baseline": mpe_titles}, separators=(",", ":")),
        encoding="utf-8",
    )

    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build map data bundles for web/public/data/.")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument(
        "--write-region-manifest",
        action="store_true",
        default=False,
        help="Regenerate data/provenance/region_manifest.json from the 38 landed MPE roots.",
    )
    args = parser.parse_args(argv)

    paths = get_paths()
    out_dir = args.output_dir or (paths.web_dir / "public" / "data")
    manifest = build_map_data(out_dir, write_region_manifest=args.write_region_manifest)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
