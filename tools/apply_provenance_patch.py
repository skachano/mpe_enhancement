"""Safely apply a Gemini Web structural 867 JSON patch to data/provenance/.

Usage:
    PYTHONPATH=. python3 -m tools.apply_provenance_patch patches/h_russia_patch.json
    PYTHONPATH=. python3 -m tools.apply_provenance_patch patches/h_russia_patch.json --dry-run
    PYTHONPATH=. python3 -m tools.apply_provenance_patch patches/h_russia_patch.json --pipeline
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Any

from tools.config import TRUE_HEGEMONIES, get_paths
from tools.harmonize_colors import harmonize_provenance_colors
from tools.map_pipeline.build_map_data import build_map_data
from tools.validator.validate_provenance import (
    PARENT_TIER_MAP,
    validate_provenance_data,
    validate_provenance_directory,
)


class PatchError(ValueError):
    """Raised when a patch violates provenance invariants or references unknown keys."""


def apply_patch_to_doc(doc: dict[str, Any], patch: dict[str, Any]) -> tuple[dict[str, Any], dict[str, int]]:
    """Return a patched copy of `doc` and summary stats; raises PatchError on invariant failure."""
    patched = json.loads(json.dumps(doc))
    titles: dict[str, dict[str, Any]] = patched["titles"]
    original_c_keys = {k for k, v in titles.items() if v.get("tier") == "c"}

    stats = {"created": 0, "reparented": 0, "capitals_set": 0, "updated": 0, "retired": 0}

    # 1. create_titles (supra-county only; never invent c_ provinces)
    for tkey, spec in (patch.get("create_titles") or {}).items():
        if tkey in titles:
            raise PatchError(f"create_titles: {tkey!r} already exists")
        tier = spec.get("tier") or tkey[0]
        if tier == "c":
            raise PatchError(f"create_titles: creating new c_ title {tkey!r} is forbidden (provinces are immutable)")
        if not tkey.startswith(f"{tier}_"):
            raise PatchError(f"create_titles: key {tkey!r} does not match tier {tier!r}")
        based_on = dict(spec.get("based_on") or {})
        based_on.setdefault("mpe_titles", [])
        based_on.setdefault("sources", ["Gemini Web 867 structural boundary pass"])
        if not based_on.get("notes"):
            based_on["notes"] = "Created in Gemini Web 867 structural boundary pass."
        titles[tkey] = {
            "tier": tier,
            "parent": spec.get("parent"),
            "capital": spec.get("capital"),
            "color": list(spec.get("color") or [140, 140, 140]),
            "is_titular": bool(spec.get("is_titular", False)),
            "is_true_hegemony": tkey in TRUE_HEGEMONIES,
            "english_name": spec.get("english_name") or tkey.split("_", 1)[-1].replace("_", " ").title(),
            "cultural_names": dict(spec.get("cultural_names") or {}),
            "based_on": based_on,
            "historicity_867": spec.get("historicity_867"),
            "children": [],
        }
        stats["created"] += 1

    # 2. reparent
    for tkey, new_parent in (patch.get("reparent") or {}).items():
        if tkey not in titles:
            raise PatchError(f"reparent: unknown title {tkey!r}")
        tier = titles[tkey]["tier"]
        expected_parent_tier = PARENT_TIER_MAP.get(tier)
        if new_parent is not None:
            if new_parent not in titles:
                raise PatchError(f"reparent: target parent {new_parent!r} for {tkey!r} does not exist in file")
            if expected_parent_tier is None or not new_parent.startswith(f"{expected_parent_tier}_"):
                raise PatchError(
                    f"reparent: invalid parent {new_parent!r} for {tkey!r} (expected '{expected_parent_tier}_*')"
                )
        titles[tkey]["parent"] = new_parent
        stats["reparented"] += 1

    # 3. set_capital
    for tkey, cap_key in (patch.get("set_capital") or {}).items():
        if tkey not in titles:
            raise PatchError(f"set_capital: unknown title {tkey!r}")
        if cap_key is not None and cap_key not in titles:
            raise PatchError(f"set_capital: capital {cap_key!r} for {tkey!r} does not exist")
        titles[tkey]["capital"] = cap_key
        stats["capitals_set"] += 1

    # 4. update_titles (partial merge preserving mpe_titles / province_id / barony_key)
    for tkey, upd in (patch.get("update_titles") or {}).items():
        if tkey not in titles:
            raise PatchError(f"update_titles: unknown title {tkey!r}")
        obj = titles[tkey]
        old_name = obj.get("english_name")

        for field in ("english_name", "holding_867", "color", "is_titular"):
            if field in upd:
                obj[field] = upd[field]

        if "cultural_names" in upd and isinstance(upd["cultural_names"], dict):
            obj["cultural_names"] = dict(upd["cultural_names"])

        if "based_on" in upd and isinstance(upd["based_on"], dict):
            bo = dict(obj.get("based_on") or {})
            bo.update(upd["based_on"])
            obj["based_on"] = bo

        if "historicity_867" in upd and isinstance(upd["historicity_867"], dict):
            h867 = dict(obj.get("historicity_867") or {})
            h867.update(upd["historicity_867"])
            obj["historicity_867"] = h867

        # Auto-record replacement_applied if english_name changed on a c_ title
        if (
            obj.get("tier") == "c"
            and "english_name" in upd
            and upd["english_name"] != old_name
            and isinstance(obj.get("historicity_867"), dict)
            and not obj["historicity_867"].get("replacement_applied")
        ):
            obj["historicity_867"]["replacement_applied"] = upd["english_name"]

        stats["updated"] += 1

    # Recompute children lists from parent links before retiring
    children_map: dict[str, list[str]] = {k: [] for k in titles}
    for tkey, obj in titles.items():
        p = obj.get("parent")
        if p is not None and p in children_map:
            children_map[p].append(tkey)
    for tkey, obj in titles.items():
        obj["children"] = children_map[tkey]

    # 5. retire_titles (must be empty and never c_)
    for tkey in patch.get("retire_titles") or []:
        if tkey not in titles:
            raise PatchError(f"retire_titles: unknown title {tkey!r}")
        if titles[tkey].get("tier") == "c":
            raise PatchError(f"retire_titles: retiring c_ title {tkey!r} is forbidden")
        if titles[tkey]["children"]:
            raise PatchError(
                f"retire_titles: cannot retire {tkey!r}; still has children {titles[tkey]['children'][:5]}"
            )
        parent = titles[tkey].get("parent")
        del titles[tkey]
        if parent and parent in titles:
            titles[parent]["children"] = [c for c in titles[parent]["children"] if c != tkey]
        stats["retired"] += 1

    # Verify 0 dropped c_ provinces
    final_c_keys = {k for k, v in titles.items() if v.get("tier") == "c"}
    if final_c_keys != original_c_keys:
        missing = sorted(original_c_keys - final_c_keys)
        raise PatchError(f"Invariant violation: c_ titles changed (missing: {missing[:5]})")

    # Auto-fix any d_ whose capital was reparented away
    for tkey, obj in titles.items():
        if obj.get("tier") == "d" and not obj.get("is_titular"):
            if obj.get("capital") not in obj["children"] and obj["children"]:
                # Prefer first settled child, fallback to first child
                settled = [
                    c for c in obj["children"] if titles[c].get("holding_867") != "unsettled_holding"
                ]
                obj["capital"] = settled[0] if settled else obj["children"][0]

    patched["revision"] = int(patched.get("revision", 1)) + 1
    patched["last_updated"] = datetime.date.today().isoformat()
    return patched, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply a Gemini Web 867 provenance JSON patch.")
    parser.add_argument("patch_file", type=Path, help="Path to JSON patch file")
    parser.add_argument("--dry-run", action="store_true", help="Validate patch without writing to disk")
    parser.add_argument(
        "--pipeline",
        action="store_true",
        help="After writing, also run harmonize_colors, validate_provenance --require-full-coverage, and build_map_data",
    )
    args = parser.parse_args(argv)

    paths = get_paths()
    patch = json.loads(args.patch_file.read_text(encoding="utf-8"))
    target_rel = patch.get("target_file")
    if not isinstance(target_rel, str) or not target_rel:
        raise PatchError("Patch must specify 'target_file' (e.g. 'eastern_europe_steppe/h_russia.json')")

    target_path = paths.provenance_dir / target_rel
    if not target_path.is_file():
        raise PatchError(f"Target provenance file not found: {target_path}")

    doc = json.loads(target_path.read_text(encoding="utf-8"))
    patched_doc, stats = apply_patch_to_doc(doc, patch)

    issues, _ = validate_provenance_data(patched_doc, target_rel)
    errors = [i for i in issues if i.severity == "error"]
    if errors:
        for err in errors[:20]:
            print(f"ERROR [{err.code}] {err.title_key}: {err.message}", file=sys.stderr)
        return 1

    print(f"Patch valid for {target_rel}: {json.dumps(stats)} (dry_run={args.dry_run})")
    if args.dry_run:
        return 0

    target_path.write_text(json.dumps(patched_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.pipeline:
        c_stats = harmonize_provenance_colors(paths.provenance_dir, paths.mpe_landed_titles_dir)
        print(f"Harmonized colors: {json.dumps(c_stats)}")
        report = validate_provenance_directory(
            provenance_dir=paths.provenance_dir,
            definition_csv=paths.mpe_definition_csv,
            default_map=paths.mpe_default_map,
            require_full_coverage=True,
        )
        print(
            f"Full Provenance Validation: {report['status']} "
            f"(provinces={report['provinces_mapped']}/{report['landable_provinces_total']}, "
            f"errors={report['error_count']})"
        )
        if report["status"] != "PASS":
            return 1
        manifest = build_map_data(paths.web_dir / "public" / "data", write_region_manifest=False)
        print(f"Rebuilt web/public/data/: {manifest['shiftedTitleCount']} titles")

    return 0


if __name__ == "__main__":
    sys.exit(main())
