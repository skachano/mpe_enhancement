"""Black-box acceptance and regression tests for the Post-867 Continuity Subdivision Rule."""

from __future__ import annotations

import json
import re
from collections import Counter
from functools import lru_cache
from typing import Any

import pytest

from tools.config import (
    HISTORICAL_TYPES,
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    get_paths,
)
from tools.validator.validate_provenance import (
    CHINA_DIVISION_OLD_E_KEYS,
    CHINA_DIVISION_TITULAR_H_KEYS,
)

CONTINUITY_TYPES = frozenset({"continuity_subdivision", "appanage"})
TIER_RANK = {"c": 1, "d": 2, "k": 3, "e": 4, "h": 5}
TITLE_KEY_PREFIX_RE = re.compile(r"^(h|e|k|d|c)_")
TARR_MARKER_RE = re.compile(
    r"(?:Kestenholz|cn_tarr_|x_script_|Magistrat\s+van\b)", re.IGNORECASE
)
TARR_CIRCUMFLEX_RE = re.compile(r"[âêîôûÂÊÎÔÛ]")


@lru_cache(maxsize=1)
def _load_all_provenance() -> tuple[
    dict[str, tuple[str, str, dict[str, Any]]],
    list[str],
]:
    """Load all 42 regional provenance files once for black-box inspection."""
    prov_dir = get_paths().provenance_dir
    titles: dict[str, tuple[str, str, dict[str, Any]]] = {}
    files: list[str] = []

    for json_path in sorted(prov_dir.rglob("*.json")):
        if json_path.name == "region_manifest.json":
            continue
        rel = str(json_path.relative_to(prov_dir))
        files.append(rel)
        doc = json.loads(json_path.read_text(encoding="utf-8"))
        mr = str(doc.get("macro_region") or "")
        for tkey, tobj in (doc.get("titles") or {}).items():
            assert tkey not in titles, f"Duplicate title key {tkey!r} across provenance files"
            titles[tkey] = (mr, rel, tobj)

    return titles, files


# ---------------------------------------------------------------------------
# 1. Required Continuity Metadata (R2)
# ---------------------------------------------------------------------------


def test_continuity_metadata_contract_across_all_42_files() -> None:
    """Every continuity_subdivision/appanage title and every continuity_parent entry must satisfy R2."""
    titles, files = _load_all_provenance()
    assert len(files) == 43

    missing_parent: list[tuple[str, str, str | None]] = []
    missing_notes: list[tuple[str, str]] = []
    invalid_type: list[tuple[str, str, Any]] = []
    missing_entity_or_sources: list[tuple[str, str]] = []

    for tkey, (_, rel, obj) in sorted(titles.items()):
        bo = obj.get("based_on") or {}
        ht = bo.get("historical_type")
        cp = bo.get("continuity_parent")
        notes = bo.get("notes")

        if ht in CONTINUITY_TYPES:
            assert obj.get("tier") in ("h", "e", "k", "d"), (
                f"Continuity type {ht!r} on {tkey} ({rel}) must be at h_/e_/k_/d_ tier"
            )
            if not isinstance(cp, str) or not cp.strip():
                missing_parent.append((tkey, rel, ht))
            if not isinstance(notes, str) or not notes.strip():
                missing_notes.append((tkey, rel))

        if cp is not None:
            if not isinstance(cp, str) or not cp.strip():
                missing_parent.append((tkey, rel, ht))
            if ht not in HISTORICAL_TYPES:
                invalid_type.append((tkey, rel, ht))
            if not isinstance(notes, str) or not notes.strip():
                missing_notes.append((tkey, rel))
            he = bo.get("historical_entity")
            sources = bo.get("sources")
            if not isinstance(he, str) or not he.strip() or not isinstance(sources, list) or not sources:
                missing_entity_or_sources.append((tkey, rel))

    assert missing_parent == [], f"Continuity titles missing non-empty continuity_parent: {missing_parent}"
    assert missing_notes == [], f"Continuity titles missing non-empty notes: {missing_notes}"
    assert invalid_type == [], f"Titles with continuity_parent have invalid historical_type: {invalid_type}"
    assert missing_entity_or_sources == [], (
        f"Titles with continuity_parent missing historical_entity or sources: {missing_entity_or_sources}"
    )


# ---------------------------------------------------------------------------
# 2. Referential & Hygiene Integrity (R2 / R4)
# ---------------------------------------------------------------------------


def test_continuity_parent_referential_tier_and_hygiene_integrity() -> None:
    """continuity_parent keys must exist, not self-reference, not invert tiers, and be free of R4 markers."""
    titles, _ = _load_all_provenance()

    dangling_refs: list[tuple[str, str, str]] = []
    self_refs: list[tuple[str, str]] = []
    inverted_tiers: list[tuple[str, str, str, str, str]] = []
    hygiene_leaks: list[tuple[str, str, str]] = []

    for tkey, (_, rel, obj) in sorted(titles.items()):
        bo = obj.get("based_on") or {}
        cp = bo.get("continuity_parent")
        ht = bo.get("historical_type")
        if cp is None and ht not in CONTINUITY_TYPES:
            continue

        if isinstance(cp, str) and TITLE_KEY_PREFIX_RE.match(cp):
            if cp == tkey:
                self_refs.append((tkey, rel))
            elif cp not in titles:
                dangling_refs.append((tkey, rel, cp))
            else:
                parent_tier = titles[cp][2].get("tier", "")
                child_tier = obj.get("tier", "")
                if TIER_RANK.get(parent_tier, 0) < TIER_RANK.get(child_tier, 0):
                    inverted_tiers.append((tkey, child_tier, cp, parent_tier, rel))

        texts_to_scan = [
            ("continuity_parent", str(cp or ""), True),
            ("notes", str(bo.get("notes") or ""), False),
            ("historical_entity", str(bo.get("historical_entity") or ""), False),
            ("english_name", str(obj.get("english_name") or ""), False),
        ]
        for nl, cv in (obj.get("cultural_names") or {}).items():
            texts_to_scan.append((f"cultural_names[{nl}]", f"{nl}={cv}", True))

        for field_name, val, check_circumflex in texts_to_scan:
            if TARR_MARKER_RE.search(val) or (check_circumflex and TARR_CIRCUMFLEX_RE.search(val)):
                hygiene_leaks.append((tkey, rel, f"{field_name}:{val}"))

    assert self_refs == [], f"Self-referential continuity_parent: {self_refs}"
    assert dangling_refs == [], f"Dangling/retired continuity_parent title keys: {dangling_refs}"
    assert inverted_tiers == [], f"continuity_parent from strictly lower tier: {inverted_tiers}"
    assert hygiene_leaks == [], f"Tarraconian/Kestenholz markers on continuity titles: {hygiene_leaks}"


# ---------------------------------------------------------------------------
# 3. Positive Multi-Region & Multi-Tier Coverage (R1)
# ---------------------------------------------------------------------------


def test_continuity_subdivisions_cover_all_7_regions_and_e_k_d_tiers() -> None:
    """Verified continuity subdivisions must span all 7 macro-regions and e_, k_, d_ tiers."""
    titles, _ = _load_all_provenance()

    by_region: Counter[str] = Counter()
    by_tier: Counter[str] = Counter()

    for tkey, (mr, _, obj) in titles.items():
        bo = obj.get("based_on") or {}
        if bo.get("historical_type") in CONTINUITY_TYPES:
            by_region[mr] += 1
            by_tier[obj["tier"]] += 1

    for mr in MACRO_REGIONS:
        assert by_region[mr] > 0, f"Macro-region {mr!r} has 0 continuity_subdivision/appanage titles"

    for tier in ("e", "k", "d"):
        assert by_tier[tier] > 0, f"Tier {tier}_ has 0 continuity_subdivision/appanage titles"


@pytest.mark.parametrize(
    ("child_key", "expected_parent_key", "expected_cp"),
    [
        ("e_leon", "h_spain", "e_asturias"),
        ("e_galicia", "h_spain", "e_asturias"),
        ("e_castilla", "h_spain", "e_asturias"),
    ],
)
def test_asturias_continuity_subdivisions_under_e_asturias(
    child_key: str, expected_parent_key: str, expected_cp: str
) -> None:
    """Asturias post-867 peer-kingdom subdivisions sit as de jure e_ titles under h_spain; k_porto sits under e_galicia (910 partition) with e_portugal deferred to decision."""
    titles, _ = _load_all_provenance()
    assert expected_parent_key in titles
    assert child_key in titles

    _, rel, obj = titles[child_key]
    assert rel == "western_europe/h_spain.json"
    assert obj["tier"] == "e"
    assert obj["parent"] == expected_parent_key
    assert child_key in titles[expected_parent_key][2]["children"]
    assert titles["k_porto"][2]["parent"] == "e_galicia"
    assert "e_portugal" not in titles

    bo = obj["based_on"]
    assert bo["historical_type"] == "continuity_subdivision"
    assert bo["continuity_parent"] == expected_cp
    assert isinstance(bo["notes"], str) and bo["notes"].strip()


@pytest.mark.parametrize(
    ("rel_file", "required_types", "expected_tiers"),
    [
        ("western_europe/h_france.json", {"continuity_subdivision", "appanage"}, {"k", "d"}),
        ("central_northern_europe/h_germany.json", {"continuity_subdivision"}, {"e", "k", "d"}),
        ("eastern_europe_steppe/h_russia.json", {"continuity_subdivision", "appanage"}, {"d"}),
        ("east_se_asia/h_china.json", {"continuity_subdivision"}, {"k", "d"}),
        ("mediterranean_mena/h_byzantium.json", {"continuity_subdivision"}, {"k", "d"}),
        ("mediterranean_mena/h_arabia.json", {"continuity_subdivision"}, {"k", "d"}),
        ("mediterranean_mena/h_persia.json", {"continuity_subdivision"}, {"k", "d"}),
        ("mediterranean_mena/h_maghreb.json", {"continuity_subdivision"}, {"k", "d"}),
        ("india/h_deccan.json", {"continuity_subdivision", "appanage"}, {"k", "d"}),
        ("india/h_gauda.json", {"continuity_subdivision", "appanage"}, {"k", "d"}),
        ("india/h_pratihara.json", {"continuity_subdivision"}, {"k", "d"}),
    ],
)
def test_representative_regional_continuity_coverage(
    rel_file: str, required_types: set[str], expected_tiers: set[str]
) -> None:
    """Representative polities across Europe, Rus, China, Byzantium, MENA, and India carry continuity tags."""
    titles, _ = _load_all_provenance()
    found_types: set[str] = set()
    found_tiers: set[str] = set()

    for tkey, (_, rel, obj) in titles.items():
        if rel != rel_file:
            continue
        bo = obj.get("based_on") or {}
        ht = bo.get("historical_type")
        if ht in CONTINUITY_TYPES:
            found_types.add(ht)
            found_tiers.add(obj["tier"])
            assert isinstance(bo.get("continuity_parent"), str) and bo["continuity_parent"].strip(), (
                f"{tkey} in {rel_file} missing continuity_parent"
            )

    missing_types = required_types - found_types
    missing_tiers = expected_tiers - found_tiers
    assert not missing_types, f"{rel_file} missing continuity historical_types: {missing_types}"
    assert not missing_tiers, f"{rel_file} missing continuity tiers: {missing_tiers}"


# ---------------------------------------------------------------------------
# 4. Negative Exclusion Checks (R1)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "conserved_key",
    [
        "d_konigsberg",
        "d_memel",
        "d_malbork",
        "k_saare_laane",
        "d_yekaterinburg",
        "d_pavlodar",
        "d_salavat",
        "d_krasnoyarsk",
        "d_lozova",
        "d_petropavl",
        "d_astana",
    ],
)
def test_conserved_non_continuity_slots_are_not_tagged_as_continuity(conserved_key: str) -> None:
    """Conserved MPE slots named after post-867/colonial/Soviet sites must NOT be continuity-tagged."""
    titles, _ = _load_all_provenance()
    assert conserved_key in titles, f"Expected conserved MPE slot {conserved_key} in provenance"
    _, rel, obj = titles[conserved_key]
    bo = obj.get("based_on") or {}
    assert bo.get("historical_type") not in CONTINUITY_TYPES, (
        f"{conserved_key} ({rel}) must not be tagged {bo.get('historical_type')!r}"
    )
    assert bo.get("continuity_parent") is None, (
        f"{conserved_key} ({rel}) must not have continuity_parent={bo.get('continuity_parent')!r}"
    )


@pytest.mark.parametrize(
    "excluded_fragment",
    [
        "marienburg",
        "konigsberg",
        "memelburg",
        "osel_wiek",
        "baranovichi",
        "suvorov",
        "kingdom_of_jerusalem",
        "acre",
        "krak_des_chevaliers",
    ],
)
def test_discontinuous_external_colonial_crusader_soviet_names_excluded_from_continuity(
    excluded_fragment: str,
) -> None:
    """No title matching colonial/Teutonic/Crusader/Soviet exclusion patterns may carry continuity tags."""
    titles, _ = _load_all_provenance()
    violations: list[tuple[str, str, str | None, str | None]] = []

    for tkey, (_, rel, obj) in sorted(titles.items()):
        if excluded_fragment not in tkey:
            continue
        bo = obj.get("based_on") or {}
        ht = bo.get("historical_type")
        cp = bo.get("continuity_parent")
        if ht in CONTINUITY_TYPES or cp is not None:
            violations.append((tkey, rel, ht, cp))

    assert violations == [], (
        f"Discontinuous exclusion pattern {excluded_fragment!r} tagged as continuity: {violations}"
    )


# ---------------------------------------------------------------------------
# 5. R3 Locked Hegemony & China Flattening
# ---------------------------------------------------------------------------


def test_r3_locked_hegemonies_and_china_flattening_preserved() -> None:
    """The 6 titular super-h_, flattened h_china, and 5 Chinese division titular h_ preserve R3 locks."""
    titles, _ = _load_all_provenance()

    for hkey in sorted(TITULAR_SUPER_HEGEMONIES):
        assert hkey in titles
        _, rel, hobj = titles[hkey]
        assert hobj["tier"] == "h"
        assert hobj["is_titular"] is True
        assert hobj["is_true_hegemony"] is True
        assert hobj["parent"] is None
        assert hobj["capital"] is None
        assert hobj["children"] == []
        bo = hobj.get("based_on") or {}
        assert bo.get("historical_type") not in CONTINUITY_TYPES, f"{hkey} ({rel}) altered"
        assert bo.get("continuity_parent") is None

    assert "h_china" in titles
    china = titles["h_china"][2]
    assert china["tier"] == "h"
    assert china["is_titular"] is False
    assert china["is_true_hegemony"] is True
    assert china["parent"] is None
    assert isinstance(china["capital"], str) and china["capital"].startswith("c_")
    assert china["children"] and all(ch.startswith("e_") for ch in china["children"])

    for old_e in CHINA_DIVISION_OLD_E_KEYS:
        assert old_e not in titles, f"Forbidden intermediate Chinese e_ {old_e} present"

    for div_h in CHINA_DIVISION_TITULAR_H_KEYS:
        assert div_h in titles
        dobj = titles[div_h][2]
        assert dobj["tier"] == "h"
        assert dobj["is_titular"] is True
        assert dobj["is_true_hegemony"] is False
        assert dobj["parent"] is None
        assert dobj["capital"] is None
        assert dobj["children"] == []

    non_true = [
        tk
        for tk, (_, _, obj) in titles.items()
        if obj["tier"] == "h" and tk not in TITULAR_SUPER_HEGEMONIES and tk != "h_china"
    ]
    for tk in non_true:
        assert titles[tk][2]["is_true_hegemony"] is False
