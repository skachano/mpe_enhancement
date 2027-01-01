"""Adversarial data-layer regression tests for Milestone 2 (data/provenance/)."""

from __future__ import annotations

import json
import re
from collections import Counter, deque
from pathlib import Path

import pytest

from tools.config import (
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    get_paths,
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
)

EXPECTED_REGION_COUNTS = {
    "western_europe": 3531,
    "central_northern_europe": 3981,
    "mediterranean_mena": 6275,
    "eastern_europe_steppe": 2781,
    "east_se_asia": 5057,
    "india": 1607,
    "africa": 1477,
}


def _load_all_provenance() -> tuple[dict[str, tuple[str, dict, str]], list[tuple[str, str, str]]]:
    paths = get_paths()
    all_titles: dict[str, tuple[str, dict, str]] = {}
    dups: list[tuple[str, str, str]] = []
    for jf in sorted(paths.provenance_dir.rglob("*.json")):
        if jf.name == "region_manifest.json":
            continue
        rel = str(jf.relative_to(paths.provenance_dir))
        data = json.loads(jf.read_text(encoding="utf-8"))
        mr = data.get("macro_region", "")
        for tkey, obj in data.get("titles", {}).items():
            if tkey in all_titles:
                dups.append((tkey, all_titles[tkey][0], rel))
            else:
                all_titles[tkey] = (rel, obj, mr)
    return all_titles, dups


def test_full_map_coverage_disjointness_and_tree_integrity() -> None:
    """Verify 24,709/24,709 coverage, exact 7-region partition, 0 duplicates, and connected BFS tree."""
    paths = get_paths()
    def_csv = load_definition_csv(paths.mpe_definition_csv)
    non_landable = load_non_landable_provinces(paths.mpe_default_map)
    landable = set(def_csv.keys()) - non_landable

    all_titles, dups = _load_all_provenance()
    assert dups == []

    region_counts: Counter[str] = Counter()
    seen_pids: set[int] = set()
    seen_bkeys: set[str] = set()
    for tkey, (_, obj, mr) in all_titles.items():
        if obj.get("tier") == "c":
            pid = obj["province_id"]
            bkey = obj["barony_key"]
            assert pid not in seen_pids, f"Duplicate province_id {pid}"
            assert bkey not in seen_bkeys, f"Duplicate barony_key {bkey}"
            seen_pids.add(pid)
            seen_bkeys.add(bkey)
            region_counts[mr] += 1

    assert seen_pids == landable
    assert sum(region_counts.values()) == 24709
    assert all(region_counts[mr] > 0 for mr in MACRO_REGIONS)
    assert dict(region_counts) == EXPECTED_REGION_COUNTS
    region_manifest = json.loads((paths.provenance_dir / "region_manifest.json").read_text(encoding="utf-8"))
    if "audited_region_counts" in region_manifest:
        assert dict(region_counts) == region_manifest["audited_region_counts"]

    # BFS from all non-titular h_ roots must visit all non-titular titles with 0 cycles
    roots = [tk for tk, (_, obj, _) in all_titles.items() if obj.get("tier") == "h" and not obj.get("is_titular")]
    assert len(roots) == 39
    assert len(roots) >= 7
    visited = set(roots)
    q = deque(roots)
    while q:
        cur = q.popleft()
        for ch in all_titles[cur][1].get("children", []):
            assert ch not in visited, f"Cycle or multi-parent detected at {cur} -> {ch}"
            visited.add(ch)
            q.append(ch)
    non_titular = {tk for tk, (_, obj, _) in all_titles.items() if not obj.get("is_titular")}
    assert visited == non_titular

    # Exact 6 titular super-h_ and flattened h_china
    for sk in TITULAR_SUPER_HEGEMONIES:
        assert all_titles[sk][1]["is_titular"] is True
        assert all_titles[sk][1]["is_true_hegemony"] is True
        assert all_titles[sk][1]["children"] == []
    assert all_titles["h_china"][1]["is_titular"] is False
    assert all(ch.startswith("e_") for ch in all_titles["h_china"][1]["children"])


def test_all_mpe_tarraconian_register_counties_matched_and_resolved() -> None:
    """Every MPE county in audit_discrepancy_register.md must be joined and R3-resolved on its seat barony."""
    paths = get_paths()
    reg_path = paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    if not reg_path.is_file():
        pytest.skip("tarraconian_hre reference repo not present")

    reg = load_tarraconian_discrepancy_register(reg_path)
    all_titles, _ = _load_all_provenance()
    prov_by_b = {
        obj["barony_key"]: (rel, tk, obj)
        for tk, (rel, obj, _) in all_titles.items()
        if obj.get("tier") == "c"
    }

    # Parse MPE c_ -> (explicit capital, ordered b_ children)
    mpe_c_info: dict[str, tuple[str | None, list[str]]] = {}
    for txt in sorted(paths.mpe_landed_titles_dir.glob("*.txt")):
        def walk(blk: Block) -> None:
            for k, v in blk.items():
                if isinstance(v, Block):
                    if k.startswith("c_"):
                        bs = [ck for ck, cv in v.items() if ck.startswith("b_") and isinstance(cv, Block)]
                        mpe_c_info[k] = (v.get("capital") if isinstance(v.get("capital"), str) else None, bs)
                    else:
                        walk(v)
        walk(parse_file(txt))

    missed_counties: list[tuple[str, str, str, str]] = []
    for ckey, entry in sorted(reg.items()):
        if ckey not in mpe_c_info:
            continue
        cap, bs = mpe_c_info[ckey]
        if not bs:
            continue
        matches = [
            prov_by_b[b][2]["historicity_867"]["tarraconian_audit_match"]
            for b in bs
            if b in prov_by_b
        ]
        if not any(m is not None for m in matches):
            seat_b = cap if cap in bs else bs[0]
            rel, tk, obj = prov_by_b[seat_b]
            missed_counties.append((rel, ckey, tk, entry.anachronism_type))

    assert missed_counties == [], (
        f"{len(missed_counties)} MPE counties in audit_discrepancy_register.md have ZERO matched baronies "
        f"in data/provenance/ (first 10: {missed_counties[:10]})"
    )


def test_provenance_free_of_tarraconian_chancellery_names() -> None:
    """pre_867_historical_names and replacement_applied must not leak Tarraconian Chancellery rewrites."""
    paths = get_paths()
    reg_path = paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    if not reg_path.is_file():
        pytest.skip("tarraconian_hre reference repo not present")

    text = reg_path.read_text(encoding="utf-8", errors="replace")
    sec4 = text.split("## 4. Master Title Discrepancy & Resolution Register", 1)[1]
    chancellery_by_ck: dict[str, tuple[str, str]] = {}
    for line in sec4.splitlines():
        if not line.startswith("| `c_"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) >= 9:
            ck = cols[0].strip("` ").strip()
            res = cols[5]
            opt = "B" if "**Option B:**" in res else ("A_NONE" if "**Option A:** `None`" in res else "A_BARONY")
            ch = re.sub(r"^\*\*Magistrat van\s+", "", cols[6]).rstrip("*").strip()
            chancellery_by_ck[ck] = (opt, ch)

    all_titles, _ = _load_all_provenance()
    leaks: list[tuple[str, str, str, str]] = []
    # Representative chancellery rewrites (Option B / Option A None) that diverge from authentic historical forms
    for tk, (rel, obj, _) in all_titles.items():
        if obj.get("tier") != "c":
            continue
        hist = obj.get("historicity_867") or {}
        match = hist.get("tarraconian_audit_match")
        if match in chancellery_by_ck:
            opt, ch = chancellery_by_ck[match]
            if opt == "A_BARONY":
                continue
            stem = match[2:].replace("_", " ").lower()
            for pn in hist.get("pre_867_historical_names") or []:
                if pn == ch and pn.lower() != stem and re.search(
                    r"(?:tsch|dsch|ouwe|stat|vort|warde|march|furt|-an-der-|-in-dem-|-an-)",
                    pn,
                    re.I,
                ):
                    leaks.append((rel, tk, match, pn))

    assert leaks == [], (
        f"{len(leaks)} Tarraconian Chancellery names leaked into pre_867_historical_names "
        f"(first 10: {leaks[:10]})"
    )
