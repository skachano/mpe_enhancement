"""Non-destructive migration script from legacy k_audits/*_pagi_*.json drafts
to standardized schema_version 1.0 provenance JSON files under data/provenance/.

Maps:
- legacy k_<x> -> shifted e_<x>
- legacy d_<x> -> shifted k_<x>
- legacy c_<x> -> shifted d_<x>
- legacy b_<x> -> shifted c_<x> (wrapping b_<x>)
and enriches every c_ entry with province_id from MPE 1.21.2 and historicity_867
from ~/code/personal/tarraconian_hre (when available).
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.paradox_parser import Block, parse_file
from tools.validator.tarraconian_join import BaronyHistoricity, load_tarraconian_barony_audits


def _index_mpe_baronies(landed_titles_dir: Path) -> dict[str, int]:
    """Build {barony_key: province_id} from MPE common/landed_titles/*.txt."""
    barony_to_prov: dict[str, int] = {}

    def walk(block: Block) -> None:
        for entry in block.entries:
            if entry.key is None or not isinstance(entry.value, Block):
                continue
            if entry.key.startswith("b_"):
                raw_prov = entry.value.get("province")
                if isinstance(raw_prov, str):
                    try:
                        barony_to_prov[entry.key] = int(raw_prov)
                    except ValueError:
                        pass
            elif entry.key.startswith(("h_", "e_", "k_", "d_", "c_")):
                walk(entry.value)

    for txt in sorted(landed_titles_dir.glob("*.txt")):
        walk(parse_file(txt))
    return barony_to_prov


def _shift_key(key: str, new_prefix: str) -> str:
    stem = key.split("_", 1)[1] if "_" in key else key
    return f"{new_prefix}_{stem}"


def _pretty_name(key: str) -> str:
    stem = key.split("_", 1)[1] if "_" in key else key
    return stem.replace("_", " ").title()


def _make_historicity(bkey: str, audit: BaronyHistoricity | None) -> dict[str, Any]:
    if audit is None:
        return {
            "tarraconian_audit_match": None,
            "anachronism_type": "unmatched_mpe_province",
            "is_historical_at_867": None,
            "first_mention_year": None,
            "pre_867_historical_names": [],
            "replacement_applied": None,
            "source_url": None,
        }
    return {
        "tarraconian_audit_match": audit.barony_key,
        "anachronism_type": audit.anachronism_type,
        "is_historical_at_867": audit.is_historical_at_867,
        "first_mention_year": audit.first_mention_year,
        "pre_867_historical_names": list(audit.pre_867_historical_names),
        "replacement_applied": None,
        "source_url": audit.source_url,
    }


def migrate_pagi_file(
    pagi_path: Path,
    macro_region: str,
    barony_to_prov: dict[str, int],
    tarraconian_audits: dict[str, BaronyHistoricity],
    parent_hegemony: str | None = None,
) -> dict[str, Any]:
    """Convert a single legacy *_pagi_*.json file into a schema_version 1.0 provenance dict."""
    raw = json.loads(pagi_path.read_text(encoding="utf-8"))
    legacy_k = raw.get("target_kingdom") or f"k_{pagi_path.stem.split('_')[0]}"
    shifted_e = _shift_key(legacy_k, "e")
    desc = str(raw.get("description") or "")

    titles: dict[str, dict[str, Any]] = {}
    duchies = raw.get("duchies") or {}

    e_children: list[str] = []
    e_capital: str | None = None

    for legacy_d, d_obj in duchies.items():
        shifted_k = _shift_key(legacy_d, "k")
        e_children.append(shifted_k)
        d_color = d_obj.get("color") or [128, 128, 128]
        counties = d_obj.get("counties") or {}

        k_children: list[str] = []
        k_capital: str | None = None

        for legacy_c, c_obj in counties.items():
            shifted_d = _shift_key(legacy_c, "d")
            k_children.append(shifted_d)
            c_color = c_obj.get("color") or d_color
            baronies = c_obj.get("baronies") or []

            d_children: list[str] = []
            d_capital: str | None = None

            for bkey in baronies:
                if not isinstance(bkey, str) or not bkey.startswith("b_"):
                    continue
                shifted_c = _shift_key(bkey, "c")
                if shifted_c in titles:
                    # Deterministic disambiguation if two baronies collide
                    shifted_c = f"{shifted_c}_{barony_to_prov.get(bkey, 'dup')}"
                d_children.append(shifted_c)
                if d_capital is None:
                    d_capital = shifted_c

                pid = barony_to_prov.get(bkey, -1)
                titles[shifted_c] = {
                    "tier": "c",
                    "parent": shifted_d,
                    "capital": shifted_c,
                    "province_id": pid,
                    "barony_key": bkey,
                    "holding_867": "castle_holding",
                    "color": list(c_color),
                    "is_titular": False,
                    "is_true_hegemony": False,
                    "english_name": _pretty_name(bkey),
                    "cultural_names": {},
                    "based_on": {
                        "mpe_titles": [bkey],
                        "historical_entity": f"{_pretty_name(bkey)} (migrated from {pagi_path.name})",
                        "historical_type": "settlement",
                        "sources": [f"k_audits/{pagi_path.name}"],
                        "notes": "Auto-migrated draft; verify 867 holding_867 and historical entity.",
                    },
                    "historicity_867": _make_historicity(bkey, tarraconian_audits.get(bkey)),
                    "children": [],
                }

            if k_capital is None:
                k_capital = d_capital

            titles[shifted_d] = {
                "tier": "d",
                "parent": shifted_k,
                "capital": d_capital,
                "color": list(c_color),
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": _pretty_name(legacy_c),
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": [legacy_c],
                    "historical_entity": f"{_pretty_name(legacy_c)} (867 pagus/county draft)",
                    "historical_type": "pagus",
                    "sources": [f"k_audits/{pagi_path.name}"],
                    "notes": "Auto-migrated from legacy k_audits county draft; needs regional 867 review.",
                },
                "historicity_867": None,
                "children": d_children,
            }

        if e_capital is None:
            e_capital = k_capital

        titles[shifted_k] = {
            "tier": "k",
            "parent": shifted_e,
            "capital": k_capital,
            "color": list(d_color),
            "is_titular": False,
            "is_true_hegemony": False,
            "english_name": _pretty_name(legacy_d),
            "cultural_names": {},
            "based_on": {
                "mpe_titles": [legacy_d],
                "historical_entity": f"{_pretty_name(legacy_d)} (867 duchy draft)",
                "historical_type": "stem_duchy",
                "sources": [f"k_audits/{pagi_path.name}"],
                "notes": desc or "Auto-migrated from legacy k_audits duchy draft.",
            },
            "historicity_867": None,
            "children": k_children,
        }

    titles[shifted_e] = {
        "tier": "e",
        "parent": parent_hegemony,
        "capital": e_capital,
        "color": [160, 120, 80],
        "is_titular": False,
        "is_true_hegemony": False,
        "english_name": _pretty_name(legacy_k),
        "cultural_names": {},
        "based_on": {
            "mpe_titles": [legacy_k],
            "historical_entity": f"{_pretty_name(legacy_k)} (867 kingdom draft)",
            "historical_type": "kingdom",
            "sources": [f"k_audits/{pagi_path.name}"],
            "notes": desc or "Auto-migrated from legacy k_audits draft.",
        },
        "historicity_867": None,
        "children": e_children,
    }

    return {
        "schema_version": "1.0",
        "macro_region": macro_region,
        "file_id": shifted_e,
        "start_date": "867-01-01",
        "status": "draft",
        "revision": 1,
        "last_updated": datetime.date.today().isoformat(),
        "titles": titles,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Migrate legacy k_audits pagi JSON to provenance v1.0.")
    parser.add_argument("input_json", type=Path, help="Path to a legacy k_audits/*_pagi_*.json file")
    parser.add_argument("--macro-region", required=True, help="Target macro-region ID")
    parser.add_argument("--parent-hegemony", default=None, help="Parent h_ key (optional)")
    parser.add_argument("--output", type=Path, required=True, help="Destination JSON path")
    args = parser.parse_args(argv)

    paths = get_paths()
    barony_to_prov = _index_mpe_baronies(paths.mpe_landed_titles_dir)
    tarraconian_audits = load_tarraconian_barony_audits(
        paths.tarraconian_anachronicity_dir, paths.tarraconian_replacements_dir
    )
    migrated = migrate_pagi_file(
        pagi_path=args.input_json,
        macro_region=args.macro_region,
        barony_to_prov=barony_to_prov,
        tarraconian_audits=tarraconian_audits,
        parent_hegemony=args.parent_hegemony,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(migrated, indent=2), encoding="utf-8")
    print(f"Migrated {args.input_json.name} -> {args.output} ({len(migrated['titles'])} titles)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
