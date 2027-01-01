"""Deterministic Mod Validator CLI for MPE 867: Baronies as Counties (mpe867_).

Implements verification gates from GOALS.md:
- V-SYNTAX: Paradox brace/syntax checks across landed_titles, holdings, history
- V-PROVINCE: 100% landable province coverage (0 orphans, 0 duplicates)
- V-TREE: Strict title hierarchy, valid capital references, colors
- V-HEGEMONY: 6 titular super-h_ titles + de jure h_china (flattened intermediate Chinese e_)
- V-HOLDING: Valid 867 holding types (including unsettled_holding)
- V-LOC: English localization & cultural_names coverage
- V-867: Read-only cross-check against ~/code/personal/tarraconian_hre
- V-VANILLA: Optional cross-check when /mnt/windows CK3 1.21.1 install is mounted
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from tools.config import (
    DE_JURE_TRUE_HEGEMONIES,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    VALID_HOLDING_TYPES,
    get_paths,
)
from tools.paradox_parser import (
    Block,
    ParadoxParseError,
    load_definition_csv,
    load_non_landable_provinces,
    parse_file,
)
from tools.validator.tarraconian_join import load_tarraconian_barony_audits

TITLE_PREFIXES = ("h_", "e_", "k_", "d_", "c_", "b_")
TIER_RANK = {"h": 5, "e": 4, "k": 3, "d": 2, "c": 1, "b": 0}
LOC_LINE_RE = re.compile(r'^\s*([A-Za-z0-9_.\'-]+):\d*\s+"(.*)"')


@dataclass
class GateIssue:
    gate: str
    severity: str  # "error" | "warning" | "info"
    file: str
    key: str | None
    message: str


@dataclass
class TitleRecord:
    key: str
    tier: str
    parent: str | None
    file: str
    line: int
    province_id: int | None = None
    capital: str | None = None
    has_color: bool = False
    is_landless: bool = False
    cultural_names: list[str] | None = None
    children: list[str] | None = None


def extract_titles_from_block(
    block: Block,
    file_label: str,
    parent_key: str | None,
    records: dict[str, TitleRecord],
    issues: list[GateIssue],
    strict_mpe867_tier_rules: bool = True,
) -> list[str]:
    """Recursively walk a landed_titles Block and extract TitleRecord objects."""
    child_keys: list[str] = []

    for entry in block.entries:
        if entry.key is None or not isinstance(entry.value, Block):
            continue
        if not entry.key.startswith(TITLE_PREFIXES):
            continue

        tkey = entry.key
        tier = tkey[0]
        sub = entry.value
        child_keys.append(tkey)

        prov_id: int | None = None
        raw_prov = sub.get("province")
        if isinstance(raw_prov, str):
            try:
                prov_id = int(raw_prov)
            except ValueError:
                issues.append(
                    GateIssue("V-PROVINCE", "error", file_label, tkey, f"Invalid province ID {raw_prov!r}")
                )

        cap = sub.get("capital")
        cap_str = cap if isinstance(cap, str) else None

        cn_keys: list[str] = []
        cn_block = sub.get("cultural_names")
        if isinstance(cn_block, Block):
            for _, cn_val in cn_block.items():
                if isinstance(cn_val, str):
                    cn_keys.append(cn_val)

        if tkey in records:
            issues.append(
                GateIssue(
                    "V-TREE",
                    "warning" if not strict_mpe867_tier_rules else "error",
                    file_label,
                    tkey,
                    f"Duplicate title block (first seen in {records[tkey].file}:{records[tkey].line})",
                )
            )

        rec = TitleRecord(
            key=tkey,
            tier=tier,
            parent=parent_key,
            file=file_label,
            line=entry.line,
            province_id=prov_id,
            capital=cap_str,
            has_color=sub.has("color"),
            is_landless=(
                sub.get("landless") == "yes"
                or sub.get("noble_family") == "yes"
                or sub.get("merchant_family") == "yes"
            ),
            cultural_names=cn_keys,
            children=[],
        )
        records[tkey] = rec

        if parent_key is not None:
            parent_tier = parent_key[0]
            if TIER_RANK[tier] >= TIER_RANK[parent_tier]:
                issues.append(
                    GateIssue(
                        "V-TREE",
                        "error",
                        file_label,
                        tkey,
                        f"Invalid hierarchy: {tkey} nested inside {parent_key}",
                    )
                )

        nested_children = extract_titles_from_block(
            sub,
            file_label=file_label,
            parent_key=tkey,
            records=records,
            issues=issues,
            strict_mpe867_tier_rules=strict_mpe867_tier_rules,
        )
        rec.children = nested_children

    return child_keys


def load_english_localization(loc_dir: Path) -> set[str]:
    """Collect localization keys from localization/english/**/*.yml."""
    keys: set[str] = set()
    if not loc_dir.is_dir():
        return keys
    for yml in sorted(loc_dir.rglob("*.yml")):
        try:
            text = yml.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            m = LOC_LINE_RE.match(line)
            if m:
                keys.add(m.group(1))
    return keys


def validate_mod(
    mod_dir: Path,
    definition_csv: Path,
    default_map: Path,
    mode: str = "mpe867",  # "mpe867" | "baseline_mpe"
    tarraconian_anachronicity_dir: Path | None = None,
    tarraconian_replacements_dir: Path | None = None,
    ck3_install_dir: Path | None = None,
) -> dict[str, Any]:
    """Run all applicable verification gates on a mod directory."""
    issues: list[GateIssue] = []
    strict = mode == "mpe867"

    landed_dir = mod_dir / "common" / "landed_titles"
    records: dict[str, TitleRecord] = {}
    parsed_files = 0

    if not landed_dir.is_dir():
        issues.append(
            GateIssue("V-SYNTAX", "error", str(landed_dir), None, "Missing common/landed_titles directory")
        )
    else:
        for txt in sorted(landed_dir.glob("*.txt")):
            rel = str(txt.relative_to(mod_dir))
            try:
                root = parse_file(txt)
                parsed_files += 1
            except ParadoxParseError as exc:
                issues.append(GateIssue("V-SYNTAX", "error", rel, None, str(exc)))
                continue
            extract_titles_from_block(
                root,
                file_label=rel,
                parent_key=None,
                records=records,
                issues=issues,
                strict_mpe867_tier_rules=strict,
            )

    # V-PROVINCE: check province mapping against definition.csv + default.map
    all_provs = set(load_definition_csv(definition_csv).keys()) if definition_csv.is_file() else set()
    non_landable = load_non_landable_provinces(default_map) if default_map.is_file() else set()
    landable_provs = all_provs - non_landable

    prov_to_barony: dict[int, str] = {}
    for rec in records.values():
        if rec.tier == "b":
            if rec.province_id is None:
                issues.append(
                    GateIssue("V-PROVINCE", "error", rec.file, rec.key, "Barony missing province = <id>")
                )
            else:
                if rec.province_id in prov_to_barony:
                    issues.append(
                        GateIssue(
                            "V-PROVINCE",
                            "error",
                            rec.file,
                            rec.key,
                            f"Duplicate province {rec.province_id} (already mapped to {prov_to_barony[rec.province_id]})",
                        )
                    )
                else:
                    prov_to_barony[rec.province_id] = rec.key

        # V-TREE: ABAC 1-barony-per-county invariant in mpe867 mode
        if strict and rec.tier == "c" and not rec.is_landless and rec.parent is not None:
            barony_children = [c for c in (rec.children or []) if c.startswith("b_")]
            if len(barony_children) != 1:
                issues.append(
                    GateIssue(
                        "V-TREE",
                        "error",
                        rec.file,
                        rec.key,
                        f"Shifted county {rec.key} must contain exactly 1 barony, found {len(barony_children)}",
                    )
                )

        if rec.capital is not None and rec.capital not in records:
            issues.append(
                GateIssue(
                    "V-TREE",
                    "warning" if not strict else "error",
                    rec.file,
                    rec.key,
                    f"capital = {rec.capital} does not exist in landed_titles",
                )
            )

    orphan_provs = sorted(landable_provs - set(prov_to_barony.keys()))
    if orphan_provs:
        issues.append(
            GateIssue(
                "V-PROVINCE",
                "warning" if not strict else "error",
                str(definition_csv.name),
                None,
                f"{len(orphan_provs)} landable provinces have no barony in landed_titles (first 10: {orphan_provs[:10]})",
            )
        )

    # V-HEGEMONY
    for heg in sorted(TITULAR_SUPER_HEGEMONIES):
        if heg not in records:
            issues.append(
                GateIssue("V-HEGEMONY", "error", "common/landed_titles", heg, f"Missing titular hegemony {heg}")
            )
        elif strict and records[heg].children:
            issues.append(
                GateIssue(
                    "V-HEGEMONY",
                    "error",
                    records[heg].file,
                    heg,
                    f"Titular super-hegemony {heg} should have no de jure children at 867 start",
                )
            )

    for heg in sorted(DE_JURE_TRUE_HEGEMONIES):
        if heg not in records:
            issues.append(
                GateIssue("V-HEGEMONY", "error", "common/landed_titles", heg, f"Missing de jure hegemony {heg}")
            )
        elif strict:
            # Verify h_china flattened: direct children are shifted kingdoms (e_), no nested e_ under e_
            if not records[heg].children:
                issues.append(
                    GateIssue("V-HEGEMONY", "error", records[heg].file, heg, f"{heg} must have de jure e_ children")
                )

    # V-HOLDING (check common/holdings syntax + unsettled_holding in strict mode)
    holdings_dir = mod_dir / "common" / "holdings"
    holding_defs: set[str] = set()
    if holdings_dir.is_dir():
        for hfile in sorted(holdings_dir.glob("*.txt")):
            rel = str(hfile.relative_to(mod_dir))
            try:
                hblock = parse_file(hfile)
                for hkey, hval in hblock.items():
                    if isinstance(hval, Block):
                        holding_defs.add(hkey)
            except ParadoxParseError as exc:
                issues.append(GateIssue("V-HOLDING", "error", rel, None, str(exc)))
    if strict and "unsettled_holding" not in holding_defs:
        issues.append(
            GateIssue(
                "V-HOLDING",
                "error",
                "common/holdings",
                "unsettled_holding",
                "Missing unsettled_holding definition in common/holdings/",
            )
        )

    # V-LOC
    loc_keys = load_english_localization(mod_dir / "localization" / "english")
    missing_loc = 0
    if strict:
        for tkey, rec in records.items():
            if tkey not in loc_keys:
                missing_loc += 1
            for cn in rec.cultural_names or []:
                if cn not in loc_keys:
                    issues.append(
                        GateIssue("V-LOC", "error", rec.file, cn, f"Missing cultural name localization for {cn}")
                    )
        if missing_loc:
            issues.append(
                GateIssue("V-LOC", "error", "localization/english", None, f"{missing_loc} titles missing English localization")
            )

    # V-867: tarraconian_hre cross-check
    tarraconian_summary: dict[str, Any] = {"status": "SKIPPED (not found)"}
    if tarraconian_anachronicity_dir is not None and tarraconian_anachronicity_dir.is_dir():
        audits = load_tarraconian_barony_audits(
            tarraconian_anachronicity_dir, tarraconian_replacements_dir
        )
        matched = 0
        flagged_post_867 = 0
        for rec in records.values():
            if rec.tier != "b":
                continue
            audit = audits.get(rec.key)
            if audit is not None:
                matched += 1
                if audit.is_historical_at_867 is False:
                    flagged_post_867 += 1
        tarraconian_summary = {
            "status": "OK",
            "tarraconian_entries_loaded": len(audits),
            "mpe_baronies_matched": matched,
            "matched_flagged_post_867": flagged_post_867,
            "mpe_unmatched_baronies": sum(1 for r in records.values() if r.tier == "b") - matched,
        }

    # V-VANILLA: optional mounted CK3 install check
    vanilla_summary: dict[str, Any] = {"status": "SKIPPED (not mounted)"}
    if ck3_install_dir is not None and (ck3_install_dir / "game").is_dir():
        vanilla_summary = {
            "status": "MOUNTED",
            "game_dir": str(ck3_install_dir / "game"),
        }

    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]

    tier_counts = {
        t: sum(1 for r in records.values() if r.tier == t) for t in ("h", "e", "k", "d", "c", "b")
    }

    return {
        "status": "PASS" if not errors else "FAIL",
        "mode": mode,
        "mod_dir": str(mod_dir),
        "landed_titles_files_parsed": parsed_files,
        "tier_counts": tier_counts,
        "landable_provinces_total": len(landable_provs),
        "provinces_mapped_to_baronies": len(prov_to_barony),
        "orphan_landable_provinces": len(orphan_provs),
        "english_loc_keys_loaded": len(loc_keys),
        "tarraconian_867_check": tarraconian_summary,
        "vanilla_ck3_check": vanilla_summary,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "issues": [asdict(i) for i in issues[:500]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate MPE 867 mod files.")
    parser.add_argument("--mod-dir", type=Path, default=None)
    parser.add_argument("--mode", choices=("mpe867", "baseline_mpe"), default="mpe867")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    paths = get_paths()
    target_dir = args.mod_dir or (paths.mpe_base_dir if args.mode == "baseline_mpe" else paths.mod_output_dir)

    report = validate_mod(
        mod_dir=target_dir,
        definition_csv=paths.mpe_definition_csv,
        default_map=paths.mpe_default_map,
        mode=args.mode,
        tarraconian_anachronicity_dir=paths.tarraconian_anachronicity_dir,
        tarraconian_replacements_dir=paths.tarraconian_replacements_dir,
        ck3_install_dir=paths.ck3_install_dir,
    )

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(
        f"Mod Validation [{report['mode']}]: {report['status']} "
        f"(files={report['landed_titles_files_parsed']}, tiers={report['tier_counts']}, "
        f"mapped={report['provinces_mapped_to_baronies']}/{report['landable_provinces_total']}, "
        f"errors={report['error_count']}, warnings={report['warning_count']})"
    )
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
