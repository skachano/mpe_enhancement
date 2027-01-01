"""Validator CLI for data/provenance/ JSON files (schema_version 1.0)."""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from tools.config import (
    HISTORICAL_TYPES,
    MACRO_REGIONS,
    START_DATE,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    VALID_HOLDING_TYPES,
    get_paths,
)
from tools.paradox_parser import load_definition_csv, load_non_landable_provinces
from tools.validator.tarraconian_join import TARRACONIAN_PHONOLOGY_RE, VALID_ANACHRONISM_TYPES

VALID_TIERS = frozenset({"c", "d", "k", "e", "h"})
VALID_STATUSES = frozenset({"draft", "reviewed", "verified"})
PARENT_TIER_MAP = {"c": "d", "d": "k", "k": "e", "e": "h", "h": None}

ANACHRONISTIC_867_TYPES = frozenset(
    {
        "post_867_eponym",
        "renamed_post_867",
        "modern_anachronism",
        "early_modern_foundation",
        "high_late_medieval_attestation",
    }
)

CHINA_DIVISION_OLD_E_KEYS = (
    "e_zhongyuan",
    "e_yongliang",
    "e_jingyang",
    "e_liangyi",
    "e_lingnan",
)
CHINA_DIVISION_TITULAR_H_KEYS = (
    "h_zhongyuan",
    "h_yongliang",
    "h_jingyang",
    "h_liangyi",
    "h_lingnan",
)

_TARR_CIRCUMFLEX_RE = re.compile(r"[âêîôûÂÊÎÔÛ]")
_TARR_CHANCELLERY_RE = re.compile(r"(?:cn_tarr_|x_script_|^Magistrat\s+van\b)", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class ValidationIssue:
    severity: str  # "error" | "warning"
    code: str
    file: str
    title_key: str | None
    message: str


def _is_rgb(val: Any) -> bool:
    return (
        isinstance(val, list)
        and len(val) == 3
        and all(isinstance(c, int) and not isinstance(c, bool) and 0 <= c <= 255 for c in val)
    )


def _check_r3_resolution(
    tkey: str,
    obj: dict[str, Any],
    file_label: str,
) -> ValidationIssue | None:
    """Return P-867-UNRESOLVED if a c_ title flagged post-867 lacks resolution/exception."""
    hist = obj.get("historicity_867")
    if not isinstance(hist, dict):
        return None
    is_hist = hist.get("is_historical_at_867")
    atype = hist.get("anachronism_type")
    flagged = (is_hist is False) or (atype in ANACHRONISTIC_867_TYPES)
    if not flagged:
        return None

    rep = hist.get("replacement_applied")
    if isinstance(rep, str) and rep.strip():
        return None
    if obj.get("holding_867") == "unsettled_holding":
        return None
    exc = hist.get("exception_reason")
    if isinstance(exc, str) and exc.strip():
        return None
    based_on = obj.get("based_on")
    notes = based_on.get("notes", "") if isinstance(based_on, dict) else ""
    if isinstance(notes, str) and ("exception:" in notes.lower() or "867 exception:" in notes.lower()):
        return None

    return ValidationIssue(
        "error",
        "P-867-UNRESOLVED",
        file_label,
        tkey,
        f"Post-867 flagged title ({atype}) has neither replacement_applied, unsettled_holding, nor documented exception",
    )


def validate_provenance_data(
    data: dict[str, Any],
    file_label: str,
    valid_provinces: set[int] | None = None,
) -> tuple[list[ValidationIssue], dict[str, dict[str, Any]]]:
    """Validate a single provenance JSON dict against docs/PROVENANCE_SCHEMA.md."""
    issues: list[ValidationIssue] = []

    if data.get("schema_version") != "1.0":
        issues.append(
            ValidationIssue("error", "P-SCHEMA", file_label, None, "schema_version must be '1.0'")
        )
    if data.get("macro_region") not in MACRO_REGIONS:
        issues.append(
            ValidationIssue(
                "error",
                "P-REGION",
                file_label,
                None,
                f"macro_region {data.get('macro_region')!r} not in {MACRO_REGIONS}",
            )
        )
    status = data.get("status")
    if status not in VALID_STATUSES:
        issues.append(
            ValidationIssue(
                "error",
                "P-STATUS",
                file_label,
                None,
                f"status {status!r} must be one of {sorted(VALID_STATUSES)}",
            )
        )
    if not isinstance(data.get("file_id"), str) or not data["file_id"]:
        issues.append(
            ValidationIssue("error", "P-FILEID", file_label, None, "file_id must be a non-empty string")
        )

    # P-META: start_date, revision, last_updated
    if data.get("start_date") != START_DATE:
        issues.append(
            ValidationIssue(
                "error",
                "P-META",
                file_label,
                None,
                f"start_date must be {START_DATE!r}, got {data.get('start_date')!r}",
            )
        )
    rev = data.get("revision")
    if not isinstance(rev, int) or isinstance(rev, bool) or rev < 1:
        issues.append(
            ValidationIssue("error", "P-META", file_label, None, "revision must be integer >= 1")
        )
    last_updated = data.get("last_updated")
    valid_date = False
    if isinstance(last_updated, str) and _ISO_DATE_RE.match(last_updated):
        try:
            datetime.date.fromisoformat(last_updated)
            valid_date = True
        except ValueError:
            valid_date = False
    if not valid_date:
        issues.append(
            ValidationIssue(
                "error",
                "P-META",
                file_label,
                None,
                f"last_updated must be valid ISO YYYY-MM-DD date, got {last_updated!r}",
            )
        )

    titles = data.get("titles")
    if not isinstance(titles, dict) or not titles:
        issues.append(
            ValidationIssue("error", "P-TITLES", file_label, None, "titles must be a non-empty object")
        )
        return issues, {}

    for tkey, obj in titles.items():
        if not isinstance(obj, dict):
            issues.append(
                ValidationIssue("error", "P-OBJ", file_label, tkey, "Title entry must be an object")
            )
            continue

        tier = obj.get("tier")
        if tier not in VALID_TIERS:
            issues.append(
                ValidationIssue("error", "P-TIER", file_label, tkey, f"Invalid tier {tier!r}")
            )
        elif not tkey.startswith(f"{tier}_"):
            issues.append(
                ValidationIssue(
                    "error",
                    "P-PREFIX",
                    file_label,
                    tkey,
                    f"Title key {tkey!r} does not match tier prefix '{tier}_'",
                )
            )

        if not _is_rgb(obj.get("color")):
            issues.append(
                ValidationIssue("error", "P-COLOR", file_label, tkey, "color must be [r, g, b] ints 0..255")
            )

        english_name = obj.get("english_name")
        if not isinstance(english_name, str) or not english_name.strip():
            issues.append(
                ValidationIssue("error", "P-NAME", file_label, tkey, "english_name must be non-empty")
            )
        elif _TARR_CHANCELLERY_RE.search(english_name.strip()):
            issues.append(
                ValidationIssue(
                    "error",
                    "P-TARR-PHON",
                    file_label,
                    tkey,
                    f"english_name contains disallowed Tarraconian/script marker: {english_name!r}",
                )
            )

        cultural_names = obj.get("cultural_names")
        if not isinstance(cultural_names, dict):
            issues.append(
                ValidationIssue("error", "P-CN", file_label, tkey, "cultural_names must be an object")
            )
        else:
            for nl, cn_val in cultural_names.items():
                if (isinstance(nl, str) and _TARR_CHANCELLERY_RE.search(nl)) or (
                    isinstance(cn_val, str) and _TARR_CHANCELLERY_RE.search(cn_val.strip())
                ):
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TARR-PHON",
                            file_label,
                            tkey,
                            f"cultural_names contains disallowed Tarraconian/script marker: {nl!r}={cn_val!r}",
                        )
                    )

        # P-TITULAR
        is_titular = obj.get("is_titular")
        if not isinstance(is_titular, bool):
            issues.append(
                ValidationIssue("error", "P-TITULAR", file_label, tkey, "is_titular must be boolean")
            )
        else:
            if tier == "c" and is_titular is not False:
                issues.append(
                    ValidationIssue("error", "P-TITULAR", file_label, tkey, "c_ title must have is_titular=false")
                )
            if is_titular:
                if isinstance(obj.get("children"), list) and len(obj["children"]) > 0:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TITULAR",
                            file_label,
                            tkey,
                            f"Titular {tier}_ title must have empty children list",
                        )
                    )
            else:
                if tier in ("c", "d", "k", "e") and obj.get("parent") is None:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TITULAR",
                            file_label,
                            tkey,
                            f"Non-titular {tier}_ title must have non-null parent",
                        )
                    )
                if tier in ("d", "k", "e", "h") and (
                    not isinstance(obj.get("children"), list) or len(obj["children"]) == 0
                ):
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TITULAR",
                            file_label,
                            tkey,
                            f"Non-titular {tier}_ title must have non-empty children",
                        )
                    )

        is_true_heg = obj.get("is_true_hegemony")
        if not isinstance(is_true_heg, bool):
            issues.append(
                ValidationIssue("error", "P-HEG", file_label, tkey, "is_true_hegemony must be boolean")
            )
        elif is_true_heg and tkey not in TRUE_HEGEMONIES:
            issues.append(
                ValidationIssue(
                    "error",
                    "P-HEG",
                    file_label,
                    tkey,
                    f"is_true_hegemony=true is only permitted for {sorted(TRUE_HEGEMONIES)}",
                )
            )
        elif not is_true_heg and tkey in TRUE_HEGEMONIES:
            issues.append(
                ValidationIssue(
                    "error",
                    "P-HEG",
                    file_label,
                    tkey,
                    f"{tkey} must have is_true_hegemony=true",
                )
            )

        # based_on validation
        based_on = obj.get("based_on")
        if not isinstance(based_on, dict):
            issues.append(
                ValidationIssue("error", "P-BASEDON", file_label, tkey, "Missing required based_on object")
            )
        else:
            mpe_titles = based_on.get("mpe_titles")
            effective_mpe_titles: list[str] = []
            if not isinstance(mpe_titles, list):
                issues.append(
                    ValidationIssue("error", "P-BASEDON", file_label, tkey, "based_on.mpe_titles must be a list")
                )
            else:
                if any(not isinstance(m, str) or not m.strip() for m in mpe_titles):
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-BASEDON",
                            file_label,
                            tkey,
                            "based_on.mpe_titles entries must be non-empty strings",
                        )
                    )
                effective_mpe_titles = [m for m in mpe_titles if isinstance(m, str) and m.strip()]
            if not isinstance(based_on.get("historical_entity"), str) or not based_on["historical_entity"].strip():
                issues.append(
                    ValidationIssue(
                        "error", "P-BASEDON", file_label, tkey, "based_on.historical_entity must be non-empty"
                    )
                )
            if based_on.get("historical_type") not in HISTORICAL_TYPES:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-BASEDON",
                        file_label,
                        tkey,
                        f"based_on.historical_type {based_on.get('historical_type')!r} not in controlled vocabulary",
                    )
                )
            sources = based_on.get("sources")
            if (
                not isinstance(sources, list)
                or len(sources) == 0
                or any(not isinstance(s, str) or not s.strip() for s in sources)
            ):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-BASEDON",
                        file_label,
                        tkey,
                        "based_on.sources must be a non-empty list of non-empty strings",
                    )
                )
            notes = based_on.get("notes")
            if not isinstance(notes, str):
                issues.append(
                    ValidationIssue("error", "P-BASEDON", file_label, tkey, "based_on.notes must be a string")
                )
            elif not notes.strip() and (len(effective_mpe_titles) == 0 or status in ("reviewed", "verified")):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-BASEDON",
                        file_label,
                        tkey,
                        "based_on.notes must be non-empty when mpe_titles is empty or status is reviewed/verified",
                    )
                )

        # County-specific checks
        if tier == "c":
            pid = obj.get("province_id")
            if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
                issues.append(
                    ValidationIssue("error", "P-PROV", file_label, tkey, "c_ title requires positive integer province_id")
                )
            elif valid_provinces is not None and pid not in valid_provinces:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-PROV",
                        file_label,
                        tkey,
                        f"province_id {pid} is not a landable province in definition.csv",
                    )
                )
            bkey = obj.get("barony_key")
            if not isinstance(bkey, str) or not bkey.startswith("b_"):
                issues.append(
                    ValidationIssue("error", "P-BKEY", file_label, tkey, "c_ title requires barony_key starting with 'b_'")
                )
            holding = obj.get("holding_867")
            if holding not in VALID_HOLDING_TYPES:
                issues.append(
                    ValidationIssue("error", "P-HOLDING", file_label, tkey, f"Invalid holding_867 {holding!r}")
                )
            hist = obj.get("historicity_867")
            if not isinstance(hist, dict):
                issues.append(
                    ValidationIssue("error", "P-HIST", file_label, tkey, "c_ title requires historicity_867 object")
                )
            else:
                if "anachronism_type" not in hist or "pre_867_historical_names" not in hist:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-HIST",
                            file_label,
                            tkey,
                            "historicity_867 must include anachronism_type and pre_867_historical_names",
                        )
                    )
                if hist.get("anachronism_type") not in VALID_ANACHRONISM_TYPES:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-HIST-ENUM",
                            file_label,
                            tkey,
                            f"historicity_867.anachronism_type {hist.get('anachronism_type')!r} not in valid enum",
                        )
                    )
                rep = hist.get("replacement_applied")
                if isinstance(rep, str) and (
                    _TARR_CIRCUMFLEX_RE.search(rep)
                    or _TARR_CHANCELLERY_RE.search(rep.strip())
                    or TARRACONIAN_PHONOLOGY_RE.search(rep.strip())
                ):
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TARR-PHON",
                            file_label,
                            tkey,
                            f"historicity_867.replacement_applied contains Tarraconian/script marker: {rep!r}",
                        )
                    )
                pre_names = hist.get("pre_867_historical_names")
                if isinstance(pre_names, list):
                    for pn in pre_names:
                        if isinstance(pn, str) and (
                            _TARR_CIRCUMFLEX_RE.search(pn)
                            or _TARR_CHANCELLERY_RE.search(pn.strip())
                            or TARRACONIAN_PHONOLOGY_RE.search(pn.strip())
                        ):
                            issues.append(
                                ValidationIssue(
                                    "error",
                                    "P-TARR-PHON",
                                    file_label,
                                    tkey,
                                    f"historicity_867.pre_867_historical_names contains Tarraconian/script marker: {pn!r}",
                                )
                            )
                if status in ("reviewed", "verified"):
                    r3_issue = _check_r3_resolution(tkey, obj, file_label)
                    if r3_issue is not None:
                        issues.append(r3_issue)

            if obj.get("capital") != tkey:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-TREE-CAP",
                        file_label,
                        tkey,
                        f"County {tkey!r} must have capital == {tkey!r}, got {obj.get('capital')!r}",
                    )
                )
            if obj.get("children"):
                issues.append(
                    ValidationIssue("error", "P-CHILDREN", file_label, tkey, "c_ title must have empty children list")
                )
        else:
            if not obj.get("is_titular") and not isinstance(obj.get("capital"), str):
                issues.append(
                    ValidationIssue(
                        "error", "P-CAP", file_label, tkey, "Non-titular supra-county title requires capital"
                    )
                )
            children_list = obj.get("children")
            if isinstance(children_list, list) and len(children_list) != len(set(children_list)):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-TREE-CHILD",
                        file_label,
                        tkey,
                        f"Duplicate child keys in {tkey!r}.children",
                    )
                )

        # Parent-tier check
        parent = obj.get("parent")
        expected_parent_tier = PARENT_TIER_MAP.get(tier)
        if parent is not None:
            if not isinstance(parent, str):
                issues.append(
                    ValidationIssue("error", "P-PARENT", file_label, tkey, "parent must be string or null")
                )
            elif expected_parent_tier is None:
                issues.append(
                    ValidationIssue("error", "P-PARENT", file_label, tkey, "h_ title must have parent=null")
                )
            elif not parent.startswith(f"{expected_parent_tier}_"):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-PARENT",
                        file_label,
                        tkey,
                        f"parent {parent!r} must have prefix '{expected_parent_tier}_'",
                    )
                )

    return issues, titles


def validate_provenance_directory(
    provenance_dir: Path,
    definition_csv: Path | None = None,
    default_map: Path | None = None,
    require_full_coverage: bool = False,
) -> dict[str, Any]:
    """Validate all provenance JSON files under `provenance_dir`."""
    issues: list[ValidationIssue] = []

    valid_provinces: set[int] | None = None
    if definition_csv is not None and definition_csv.is_file():
        all_provs = set(load_definition_csv(definition_csv).keys())
        excluded = (
            load_non_landable_provinces(default_map)
            if default_map is not None and default_map.is_file()
            else set()
        )
        valid_provinces = all_provs - excluded

    all_titles: dict[str, tuple[str, dict[str, Any], str]] = {}  # tkey -> (rel, obj, file_status)
    seen_provinces: dict[int, str] = {}
    seen_bkeys: dict[str, str] = {}
    region_file_counts: Counter[str] = Counter()
    region_prov_counts: Counter[str] = Counter()
    files_checked = 0

    if not provenance_dir.is_dir():
        issues.append(
            ValidationIssue(
                "warning",
                "P-DIR",
                str(provenance_dir),
                None,
                "Provenance directory does not exist yet.",
            )
        )
    else:
        for json_path in sorted(provenance_dir.rglob("*.json")):
            if json_path.name == "region_manifest.json":
                continue
            files_checked += 1
            rel_path = json_path.relative_to(provenance_dir)
            rel = str(rel_path)
            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                issues.append(ValidationIssue("error", "P-JSON", rel, None, str(exc)))
                continue

            if len(rel_path.parts) >= 2:
                dir_region = rel_path.parts[0]
                if data.get("macro_region") != dir_region:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-REGION-DIR",
                            rel,
                            None,
                            f"macro_region {data.get('macro_region')!r} does not match directory {dir_region!r}",
                        )
                    )
            elif require_full_coverage:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-REGION-DIR",
                        rel,
                        None,
                        "Provenance file must live under data/provenance/<macro_region>/",
                    )
                )

            mr = data.get("macro_region")
            if isinstance(mr, str) and mr in MACRO_REGIONS:
                region_file_counts[mr] += 1

            file_issues, titles = validate_provenance_data(data, rel, valid_provinces=valid_provinces)
            issues.extend(file_issues)
            file_status = str(data.get("status") or "draft")

            for tkey, obj in titles.items():
                if tkey in all_titles:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-DUP-TITLE",
                            rel,
                            tkey,
                            f"Duplicate title key already defined in {all_titles[tkey][0]}",
                        )
                    )
                else:
                    all_titles[tkey] = (rel, obj, file_status)

                if obj.get("tier") == "c":
                    pid = obj.get("province_id")
                    if isinstance(pid, int) and not isinstance(pid, bool):
                        if pid in seen_provinces:
                            issues.append(
                                ValidationIssue(
                                    "error",
                                    "P-DUP-PROV",
                                    rel,
                                    tkey,
                                    f"Duplicate province_id {pid} already assigned to {seen_provinces[pid]}",
                                )
                            )
                        else:
                            seen_provinces[pid] = tkey
                            if isinstance(mr, str) and mr in MACRO_REGIONS:
                                region_prov_counts[mr] += 1

                    bkey = obj.get("barony_key")
                    if isinstance(bkey, str):
                        if bkey in seen_bkeys:
                            issues.append(
                                ValidationIssue(
                                    "error",
                                    "P-DUP-BKEY",
                                    rel,
                                    tkey,
                                    f"Duplicate barony_key {bkey!r} already assigned to {seen_bkeys[bkey]}",
                                )
                            )
                        else:
                            seen_bkeys[bkey] = tkey

                    if require_full_coverage and file_status not in ("reviewed", "verified"):
                        r3_issue = _check_r3_resolution(tkey, obj, rel)
                        if r3_issue is not None:
                            issues.append(r3_issue)

        # Cross-title tree & symmetry checks
        cycle_nodes: set[str] = set()
        for tkey, (rel, obj, _) in all_titles.items():
            # P-TREE-PARENT
            parent = obj.get("parent")
            if isinstance(parent, str):
                if parent not in all_titles:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TREE-PARENT",
                            rel,
                            tkey,
                            f"Parent {parent!r} does not exist in provenance titles",
                        )
                    )
                else:
                    p_children = all_titles[parent][1].get("children")
                    if not isinstance(p_children, list) or tkey not in p_children:
                        issues.append(
                            ValidationIssue(
                                "error",
                                "P-TREE-PARENT",
                                rel,
                                tkey,
                                f"Parent {parent!r} does not list {tkey!r} in children",
                            )
                        )

            # P-TREE-CHILD
            tier = obj.get("tier")
            children = obj.get("children")
            if isinstance(children, list):
                for child_key in children:
                    if not isinstance(child_key, str) or child_key not in all_titles:
                        issues.append(
                            ValidationIssue(
                                "error",
                                "P-TREE-CHILD",
                                rel,
                                tkey,
                                f"Child {child_key!r} does not exist in provenance titles",
                            )
                        )
                    else:
                        c_obj = all_titles[child_key][1]
                        if c_obj.get("parent") != tkey:
                            issues.append(
                                ValidationIssue(
                                    "error",
                                    "P-TREE-CHILD",
                                    rel,
                                    tkey,
                                    f"Child {child_key!r} has parent {c_obj.get('parent')!r}, expected {tkey!r}",
                                )
                            )
                        if PARENT_TIER_MAP.get(c_obj.get("tier")) != tier:
                            issues.append(
                                ValidationIssue(
                                    "error",
                                    "P-TREE-CHILD",
                                    rel,
                                    tkey,
                                    f"Child {child_key!r} tier {c_obj.get('tier')!r} invalid under {tier!r}",
                                )
                            )

            # P-CYCLE
            if tkey not in cycle_nodes:
                path_seen: list[str] = []
                path_set: set[str] = set()
                cur: Any = tkey
                while isinstance(cur, str) and cur in all_titles:
                    if cur in path_set:
                        issues.append(
                            ValidationIssue(
                                "error",
                                "P-CYCLE",
                                rel,
                                tkey,
                                f"Parent cycle detected involving {cur!r}",
                            )
                        )
                        cycle_nodes.update(path_set)
                        break
                    if cur in cycle_nodes:
                        break
                    path_seen.append(cur)
                    path_set.add(cur)
                    cur = all_titles[cur][1].get("parent")
                cycle_nodes.update(path_seen)

            # P-TREE-CAP
            cap = obj.get("capital")
            if tier == "c":
                pass  # Checked in validate_provenance_data
            elif not obj.get("is_titular"):
                if not isinstance(cap, str) or not cap.startswith("c_") or cap not in all_titles:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-TREE-CAP",
                            rel,
                            tkey,
                            f"Non-titular title {tkey!r} capital {cap!r} must be an existing c_ title",
                        )
                    )
                else:
                    cur_cap: Any = cap
                    seen_cap: set[str] = set()
                    in_subtree = False
                    while isinstance(cur_cap, str) and cur_cap in all_titles and cur_cap not in seen_cap:
                        if cur_cap == tkey:
                            in_subtree = True
                            break
                        seen_cap.add(cur_cap)
                        cur_cap = all_titles[cur_cap][1].get("parent")
                    if not in_subtree:
                        issues.append(
                            ValidationIssue(
                                "error",
                                "P-TREE-CAP",
                                rel,
                                tkey,
                                f"Capital {cap!r} does not descend within {tkey!r}'s subtree",
                            )
                        )

    if require_full_coverage:
        if valid_provinces is not None:
            missing = sorted(valid_provinces - set(seen_provinces.keys()))
            if missing:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-COVERAGE",
                        str(provenance_dir),
                        None,
                        f"{len(missing)} landable provinces missing from provenance (first 10: {missing[:10]})",
                    )
                )

        # P-HEG-SET
        for hkey in sorted(TRUE_HEGEMONIES):
            if hkey not in all_titles:
                issues.append(
                    ValidationIssue("error", "P-HEG-SET", str(provenance_dir), hkey, f"Missing true hegemony {hkey}")
                )
            else:
                rel, hobj, _ = all_titles[hkey]
                if hobj.get("is_true_hegemony") is not True:
                    issues.append(
                        ValidationIssue("error", "P-HEG-SET", rel, hkey, f"{hkey} must have is_true_hegemony=true")
                    )
                if hkey in TITULAR_SUPER_HEGEMONIES:
                    if hobj.get("is_titular") is not True or hobj.get("parent") is not None or hobj.get("children") != []:
                        issues.append(
                            ValidationIssue(
                                "error",
                                "P-HEG-SET",
                                rel,
                                hkey,
                                f"Super-hegemony {hkey} must be titular with parent=null and children=[]",
                            )
                        )

        if "h_china" in all_titles:
            crel, cobj, _ = all_titles["h_china"]
            c_children = cobj.get("children") or []
            if cobj.get("is_titular") is not False or cobj.get("is_true_hegemony") is not True:
                issues.append(
                    ValidationIssue("error", "P-HEG-SET", crel, "h_china", "h_china must be non-titular true hegemony")
                )
            if not c_children or not all(isinstance(ch, str) and ch.startswith("e_") for ch in c_children):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-HEG-SET",
                        crel,
                        "h_china",
                        "h_china must directly own e_* shifted kingdoms",
                    )
                )
        for old_e in CHINA_DIVISION_OLD_E_KEYS:
            if old_e in all_titles:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-HEG-SET",
                        all_titles[old_e][0],
                        old_e,
                        f"Intermediate Chinese {old_e} must be flattened and emitted as titular h_ instead",
                    )
                )
        for div_h in CHINA_DIVISION_TITULAR_H_KEYS:
            if div_h not in all_titles:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-HEG-SET",
                        str(provenance_dir),
                        div_h,
                        f"Missing titular Chinese division title {div_h}",
                    )
                )
            else:
                drel, dobj, _ = all_titles[div_h]
                if dobj.get("is_titular") is not True or dobj.get("is_true_hegemony") is not False or dobj.get("children") != []:
                    issues.append(
                        ValidationIssue(
                            "error",
                            "P-HEG-SET",
                            drel,
                            div_h,
                            f"Chinese division title {div_h} must have is_titular=true, is_true_hegemony=false, children=[]",
                        )
                    )

        # P-MANIFEST
        manifest_path = provenance_dir / "region_manifest.json"
        if not manifest_path.is_file():
            issues.append(
                ValidationIssue("error", "P-MANIFEST", "region_manifest.json", None, "Missing region_manifest.json")
            )
        else:
            try:
                manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                issues.append(
                    ValidationIssue("error", "P-MANIFEST", "region_manifest.json", None, str(exc))
                )
                manifest_data = {}

            mr_map = manifest_data.get("macro_regions")
            if not isinstance(mr_map, dict) or set(mr_map.keys()) != set(MACRO_REGIONS):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-MANIFEST",
                        "region_manifest.json",
                        None,
                        f"region_manifest.json macro_regions must define exact 7 regions {MACRO_REGIONS}",
                    )
                )
            if valid_provinces is not None and manifest_data.get("landable_provinces_total") != len(valid_provinces):
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-MANIFEST",
                        "region_manifest.json",
                        None,
                        f"landable_provinces_total={manifest_data.get('landable_provinces_total')!r} != {len(valid_provinces)}",
                    )
                )

        for mr in MACRO_REGIONS:
            if region_file_counts[mr] < 1 or region_prov_counts[mr] <= 0:
                issues.append(
                    ValidationIssue(
                        "error",
                        "P-MANIFEST",
                        str(provenance_dir),
                        None,
                        f"Macro-region {mr!r} has {region_file_counts[mr]} files and {region_prov_counts[mr]} provinces",
                    )
                )

    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]
    error_counts_by_code = dict(Counter(i.code for i in errors).most_common())

    return {
        "status": "PASS" if not errors else "FAIL",
        "files_checked": files_checked,
        "titles_checked": len(all_titles),
        "provinces_mapped": len(seen_provinces),
        "landable_provinces_total": len(valid_provinces) if valid_provinces is not None else None,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "error_counts_by_code": error_counts_by_code,
        "issues": [asdict(i) for i in issues],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate data/provenance/ JSON files.")
    parser.add_argument("--provenance-dir", type=Path, default=None)
    parser.add_argument("--require-full-coverage", action="store_true")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    paths = get_paths()
    prov_dir = args.provenance_dir or paths.provenance_dir
    report = validate_provenance_directory(
        provenance_dir=prov_dir,
        definition_csv=paths.mpe_definition_csv,
        default_map=paths.mpe_default_map,
        require_full_coverage=args.require_full_coverage,
    )

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(
        f"Provenance Validation: {report['status']} "
        f"(files={report['files_checked']}, titles={report['titles_checked']}, "
        f"provinces={report['provinces_mapped']}, errors={report['error_count']}, "
        f"warnings={report['warning_count']})"
    )
    if report["error_counts_by_code"]:
        breakdown = ", ".join(f"{k}={v}" for k, v in report["error_counts_by_code"].items())
        print(f"Error breakdown: {breakdown}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
