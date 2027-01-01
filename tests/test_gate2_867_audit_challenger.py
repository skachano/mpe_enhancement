"""Gate 2 adversarial & boundary regression tests for the global 867 h_/e_ audit."""

from __future__ import annotations

import json
import math
import re
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

from tools.config import (
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    get_paths,
)
from tools.harmonize_colors import PLACEHOLDER_COLORS, harmonize_provenance_colors
from tools.map_pipeline.build_map_data import EMPIRE_TO_MACRO_REGION
from tools.paradox_parser import load_definition_csv, load_non_landable_provinces
from tools.validator.validate_provenance import (
    CHINA_DIVISION_OLD_E_KEYS,
    CHINA_DIVISION_TITULAR_H_KEYS,
)


def _load_provenance_titles() -> dict[str, tuple[str, str, dict[str, Any]]]:
    paths = get_paths()
    all_titles: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for jf in sorted(paths.provenance_dir.rglob("*.json")):
        if jf.name == "region_manifest.json":
            continue
        rel = str(jf.relative_to(paths.provenance_dir))
        doc = json.loads(jf.read_text(encoding="utf-8"))
        mr = doc["macro_region"]
        for tkey, tobj in doc["titles"].items():
            all_titles[tkey] = (mr, rel, tobj)
    return all_titles


def test_region_manifest_and_r3_r4_invariants() -> None:
    """Verify region_manifest 1:1 parity, R3 locked hegemonies, and R4 exclusion."""
    paths = get_paths()
    all_titles = _load_provenance_titles()
    rm = json.loads((paths.provenance_dir / "region_manifest.json").read_text(encoding="utf-8"))

    actual_roots: dict[str, list[str]] = {mr: [] for mr in MACRO_REGIONS}
    actual_counts: Counter[str] = Counter()
    for tkey, (mr, _, obj) in sorted(all_titles.items()):
        if obj["tier"] == "h" and not obj["is_titular"]:
            actual_roots[mr].append(tkey)
        if obj["tier"] == "c":
            actual_counts[mr] += 1

    flat_baseline = {}
    for mr, info in rm["macro_regions"].items():
        for root in info["baseline_mpe_roots"]:
            flat_baseline[root] = mr
        assert sorted(info["audited_867_roots"]) == sorted(actual_roots[mr])
        assert info["audited_province_count"] == actual_counts[mr]

    assert flat_baseline == EMPIRE_TO_MACRO_REGION
    assert {mr: sorted(v) for mr, v in rm["audited_867_roots"].items()} == {
        mr: sorted(v) for mr, v in actual_roots.items()
    }
    assert rm["audited_region_counts"] == dict(actual_counts)
    assert sum(actual_counts.values()) == 24709

    # R3
    for hkey in TRUE_HEGEMONIES:
        assert all_titles[hkey][2]["is_true_hegemony"] is True
        if hkey in TITULAR_SUPER_HEGEMONIES:
            hobj = all_titles[hkey][2]
            assert hobj["is_titular"] is True
            assert hobj["parent"] is None
            assert hobj["capital"] is None
            assert hobj["children"] == []
    assert all_titles["h_china"][2]["is_titular"] is False
    assert all(ch.startswith("e_") for ch in all_titles["h_china"][2]["children"])
    for old_e in CHINA_DIVISION_OLD_E_KEYS:
        assert old_e not in all_titles
    for div_h in CHINA_DIVISION_TITULAR_H_KEYS:
        dobj = all_titles[div_h][2]
        assert dobj["is_titular"] is True
        assert dobj["is_true_hegemony"] is False
        assert dobj["children"] == []

    # R4
    r4_marker_re = re.compile(r"Kestenholz|cn_tarr_|x_script_|Magistrat\s+van", re.IGNORECASE)
    for tkey, (_, _, obj) in all_titles.items():
        assert not r4_marker_re.search(obj.get("english_name") or ""), f"{tkey} leaked R4 marker"
        for nl, cv in (obj.get("cultural_names") or {}).items():
            assert not r4_marker_re.search(f"{nl}={cv}"), f"{tkey} cn leaked R4 marker"


def test_h_colors_distinct_no_placeholders_and_harmonizer_net_idempotent(tmp_path: Path) -> None:
    """Verify h_ pairwise RGB distance >= 36.0, 0 placeholders on h_/e_/k_, and net idempotency."""
    paths = get_paths()
    all_titles = _load_provenance_titles()

    h_colors = {
        k: tuple(obj["color"])
        for k, (_, _, obj) in sorted(all_titles.items())
        if obj["tier"] == "h"
    }
    keys = sorted(h_colors)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(h_colors[keys[i]], h_colors[keys[j]])))
            assert dist >= 36.0, f"{keys[i]} and {keys[j]} RGB distance {dist:.2f} < 36.0"

    for k, (_, _, obj) in all_titles.items():
        if obj["tier"] in ("h", "e", "k"):
            assert tuple(obj["color"]) not in PLACEHOLDER_COLORS, f"{k} uses placeholder color"

    tmp_prov = tmp_path / "provenance"
    shutil.copytree(paths.provenance_dir, tmp_prov)
    harmonize_provenance_colors(tmp_prov, paths.mpe_landed_titles_dir)
    for jf in sorted(tmp_prov.rglob("*.json")):
        if jf.name == "region_manifest.json":
            continue
        doc = json.loads(jf.read_text(encoding="utf-8"))
        for tkey, tobj in doc["titles"].items():
            assert tobj["color"] == all_titles[tkey][2]["color"], (
                f"Color drift after harmonize_colors on {tkey}: "
                f"{all_titles[tkey][2]['color']} != {tobj['color']}"
            )


def test_global_audit_matches_skeleton_and_provenance_1_to_1() -> None:
    """Verify global_867_h_e_audit.json matches macro_h_e_skeleton.json and data/provenance/ 1:1."""
    paths = get_paths()
    all_titles = _load_provenance_titles()
    audit = json.loads((paths.reports_dir / "global_867_h_e_audit.json").read_text(encoding="utf-8"))
    skel = json.loads((paths.workspace_root / "patches" / "macro_h_e_skeleton.json").read_text(encoding="utf-8"))

    prov_he = {k: v for k, v in all_titles.items() if v[2]["tier"] in ("h", "e")}
    rev_by_key = {r["key"]: r for r in audit["revised_titles"]}
    assert len(rev_by_key) == len(audit["revised_titles"])
    assert set(rev_by_key) == set(prov_he)

    assert len([b for b in audit["baseline_titles"] if b["tier"] == "h"]) == 49
    assert len([b for b in audit["baseline_titles"] if b["tier"] == "e"]) == 226
    assert skel["summary"]["total_h"] == audit["post_audit_summary"]["total_h"]
    assert skel["summary"]["total_e"] == audit["post_audit_summary"]["total_e"]
    assert skel["summary"]["orphan_e"] == 0

    for b in audit["baseline_titles"]:
        assert b["target_keys"], f"{b['baseline_key']} has empty target_keys"
        for tk in b["target_keys"]:
            assert tk in rev_by_key, f"{b['baseline_key']} target {tk} missing from revised_titles"

    for key, r in rev_by_key.items():
        mr, rel, obj = prov_he[key]
        assert r["tier"] == obj["tier"]
        assert r["macro_region"] == mr
        assert r["file"] == rel
        assert r["parent"] == obj["parent"]
        assert r["capital"] == obj["capital"]
        assert r["english_name"] == obj["english_name"]
        assert r["is_titular"] == obj["is_titular"]
        assert r["is_true_hegemony"] == obj["is_true_hegemony"]


def test_non_titular_h_e_k_capitals_prefer_settled_holdings() -> None:
    """Reproduces bug: non-titular e_/k_ titles point to unsettled_holding capitals despite settled descendants."""
    all_titles = _load_provenance_titles()
    bad_caps: list[tuple[str, str, int]] = []

    for tkey, (_, _, obj) in sorted(all_titles.items()):
        if obj["tier"] not in ("h", "e", "k") or obj["is_titular"]:
            continue
        cap = obj["capital"]
        cap_obj = all_titles[cap][2]
        if cap_obj.get("holding_867") != "unsettled_holding":
            continue
        settled_desc = 0
        stack = list(obj.get("children") or [])
        while stack:
            cur = stack.pop()
            co = all_titles[cur][2]
            if co["tier"] == "c":
                if co.get("holding_867") != "unsettled_holding":
                    settled_desc += 1
            else:
                stack.extend(co.get("children") or [])
        if settled_desc > 0:
            bad_caps.append((tkey, cap, settled_desc))

    assert bad_caps == [], (
        f"Non-titular h_/e_/k_ titles use unsettled_holding capitals despite settled descendants: {bad_caps}"
    )


def test_egypt_and_fustat_do_not_use_post_969_cairo_capital() -> None:
    """Reproduces bug: e_egypt and k_fustat still point to c_cairo (founded 969 CE) instead of c_fustat."""
    all_titles = _load_provenance_titles()
    assert "c_fustat" in all_titles
    assert all_titles["e_egypt"][2]["capital"] != "c_cairo"
    assert all_titles["k_fustat"][2]["capital"] != "c_cairo"


def test_h_e_k_historical_entity_no_machine_prefixes_and_no_post_867_cultural_fossils() -> None:
    """Reproduces bug: 28 k_ titles retain raw Bal/Bor/Phi/Sw prefixes in historical_entity and post-867 cn fossils."""
    all_titles = _load_provenance_titles()
    prefix_re = re.compile(r"^(Em|Phi|Bor|Bal|Sw|Liao|Goryeo)\s+")
    bad_entities = []
    bad_cns = []

    for tkey, (_, _, obj) in sorted(all_titles.items()):
        if obj["tier"] not in ("h", "e", "k"):
            continue
        he = (obj.get("based_on") or {}).get("historical_entity") or ""
        if prefix_re.match(he):
            bad_entities.append((tkey, he))
        cns = obj.get("cultural_names") or {}
        if "name_list_cuman" in cns:
            bad_cns.append((tkey, "name_list_cuman", cns["name_list_cuman"]))
        for nl, cv in cns.items():
            if cv == "cn_mingzheng":
                bad_cns.append((tkey, nl, cv))

    assert bad_entities == [], f"Machine-prefixed historical_entity on h_/e_/k_: {bad_entities}"
    assert bad_cns == [], f"Post-867 cultural_names fossils on h_/e_/k_: {bad_cns}"
