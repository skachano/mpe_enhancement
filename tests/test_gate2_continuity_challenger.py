"""Gate 2 adversarial regression tests for Post-867 Continuity Subdivision bugs."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.config import get_paths

CONTINUITY_TYPES = frozenset({"continuity_subdivision", "appanage"})


def _load_provenance_titles() -> dict[str, tuple[str, dict[str, Any]]]:
    prov_dir = get_paths().provenance_dir
    titles: dict[str, tuple[str, dict[str, Any]]] = {}
    for jf in sorted(prov_dir.rglob("*.json")):
        if jf.name == "region_manifest.json":
            continue
        rel = str(jf.relative_to(prov_dir))
        doc = json.loads(jf.read_text(encoding="utf-8"))
        for tkey, tobj in (doc.get("titles") or {}).items():
            titles[tkey] = (rel, tobj)
    return titles


def test_continuity_subdivisions_do_not_duplicate_sibling_english_names() -> None:
    """Reproduces bug: new continuity_subdivision d_kampili duplicates sibling d_adoni's english_name 'Kampili'."""
    titles = _load_provenance_titles()
    collisions: list[tuple[str, str, str, list[str]]] = []

    for pkey, (rel, pobj) in sorted(titles.items()):
        if pobj.get("tier") not in ("h", "e", "k"):
            continue
        by_name: dict[str, list[tuple[str, str | None]]] = defaultdict(list)
        for ckey in pobj.get("children") or []:
            cobj = titles[ckey][1]
            en = (cobj.get("english_name") or "").strip().lower()
            ht = (cobj.get("based_on") or {}).get("historical_type")
            by_name[en].append((ckey, ht))
        for en, entries in sorted(by_name.items()):
            if len(entries) > 1 and any(ht in CONTINUITY_TYPES for _, ht in entries):
                collisions.append((rel, pkey, en, [k for k, _ in entries]))

    assert collisions == [], (
        f"Continuity subdivision(s) duplicate sibling english_name under the same parent: {collisions}"
    )


def test_continuity_duchies_prefer_settled_holding_capitals() -> None:
    """Reproduces bug: continuity_subdivision d_torontal and d_vaslui use unsettled_holding capitals despite settled children."""
    titles = _load_provenance_titles()
    bad_caps: list[tuple[str, str, str, list[str]]] = []

    for tkey, (rel, obj) in sorted(titles.items()):
        if obj.get("tier") != "d" or obj.get("is_titular"):
            continue
        bo = obj.get("based_on") or {}
        if bo.get("historical_type") not in CONTINUITY_TYPES and bo.get("continuity_parent") is None:
            continue
        cap = obj.get("capital")
        assert isinstance(cap, str) and cap in titles
        if titles[cap][1].get("holding_867") != "unsettled_holding":
            continue
        settled = [
            ck
            for ck in (obj.get("children") or [])
            if titles[ck][1].get("tier") == "c" and titles[ck][1].get("holding_867") != "unsettled_holding"
        ]
        if settled:
            bad_caps.append((rel, tkey, cap, settled))

    assert bad_caps == [], (
        f"Continuity-tagged d_ titles use unsettled_holding capitals despite settled children: {bad_caps}"
    )
