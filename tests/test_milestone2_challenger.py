"""Adversarial & boundary regression tests for Milestone 2 (Gate 2 Challenger Shard 1)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from tools.config import get_paths
from tools.map_pipeline.build_map_data import build_map_data
from tools.paradox_parser import load_definition_csv, load_non_landable_provinces
from tools.validator.tarraconian_join import (
    TARRACONIAN_PHONOLOGY_RE,
    load_tarraconian_barony_audits,
    load_tarraconian_discrepancy_register,
)
from tools.validator.validate_provenance import (
    validate_provenance_data,
    validate_provenance_directory,
)


def _make_county(
    tkey: str = "c_a",
    *,
    parent: str = "d_a",
    province_id: int = 1,
    barony_key: str = "b_a",
    mpe_titles: list[str] | None = None,
    sources: list[str] | None = None,
    notes: str = "Synthetic note.",
    anachronism_type: str = "attested_pre_867",
    is_historical_at_867: bool | None = True,
    pre_867_historical_names: list[str] | None = None,
    capital: str | None = None,
) -> dict[str, Any]:
    return {
        "tier": "c",
        "parent": parent,
        "capital": tkey if capital is None else capital,
        "province_id": province_id,
        "barony_key": barony_key,
        "holding_867": "castle_holding",
        "color": [10, 20, 30],
        "is_titular": False,
        "is_true_hegemony": False,
        "english_name": "A",
        "cultural_names": {},
        "based_on": {
            "mpe_titles": [barony_key] if mpe_titles is None else mpe_titles,
            "historical_entity": "A",
            "historical_type": "fortress_seat",
            "sources": ["MPE"] if sources is None else sources,
            "notes": notes,
        },
        "historicity_867": {
            "tarraconian_audit_match": None,
            "anachronism_type": anachronism_type,
            "is_historical_at_867": is_historical_at_867,
            "first_mention_year": 867 if is_historical_at_867 else 1150,
            "pre_867_historical_names": [] if pre_867_historical_names is None else pre_867_historical_names,
            "replacement_applied": None,
            "exception_reason": None,
            "source_url": None,
        },
        "children": [],
    }


def _make_supra(
    tier: str,
    tkey: str,
    *,
    parent: str | None,
    capital: str | None,
    children: list[str],
    is_titular: bool = False,
) -> dict[str, Any]:
    return {
        "tier": tier,
        "parent": parent,
        "capital": capital,
        "color": [10, 20, 30],
        "is_titular": is_titular,
        "is_true_hegemony": False,
        "english_name": tkey,
        "cultural_names": {},
        "based_on": {
            "mpe_titles": [tkey],
            "historical_entity": tkey,
            "historical_type": {"d": "county", "k": "realm", "e": "kingdom", "h": "empire"}[tier],
            "sources": ["MPE"],
            "notes": "Synthetic supra note.",
        },
        "historicity_867": None,
        "children": children,
    }


def _make_doc(
    titles: dict[str, Any],
    *,
    macro_region: str = "western_europe",
    file_id: str = "h_a",
    status: str = "draft",
    last_updated: str = "2026-12-27",
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "macro_region": macro_region,
        "file_id": file_id,
        "start_date": "867-01-01",
        "status": status,
        "revision": 1,
        "last_updated": last_updated,
        "titles": titles,
    }


# ---------------------------------------------------------------------------
# 1. Tarraconian Join Probes (real 2,436-row register + 242-row barony audit)
# ---------------------------------------------------------------------------


def test_tarraconian_join_zero_circumflex_leaks_across_full_corpus() -> None:
    paths = get_paths()
    reg_path = paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    if not paths.tarraconian_available or not reg_path.is_file():
        pytest.skip("tarraconian_hre reference repo not present")

    barony_audits = load_tarraconian_barony_audits(
        paths.tarraconian_anachronicity_dir, paths.tarraconian_replacements_dir
    )
    reg = load_tarraconian_discrepancy_register(reg_path)
    assert len(barony_audits) >= 242
    assert len(reg) == 2436

    circ_re = re.compile(r"[âêîôûÂÊÎÔÛ]")
    for bkey, ba in barony_audits.items():
        for name in ba.pre_867_historical_names:
            assert name.strip(), f"Empty name in {bkey}"
            assert not circ_re.search(name), f"Circumflex leaked in barony audit {bkey}: {name!r}"
            assert not TARRACONIAN_PHONOLOGY_RE.search(name), f"Phonology leaked in {bkey}: {name!r}"

    for ckey, entry in reg.items():
        for cand in entry.curated_candidates:
            assert cand.strip(), f"Empty candidate in {ckey}"
            assert not circ_re.search(cand), f"Circumflex leaked in register {ckey}: {cand!r}"
            assert not TARRACONIAN_PHONOLOGY_RE.search(cand), f"Phonology leaked in {ckey}: {cand!r}"


def test_tarraconian_join_excludes_non_circumflex_chancellery_calques() -> None:
    """Reproduces leak of Middle High German calques without circumflexes into curated_candidates."""
    paths = get_paths()
    reg_path = paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    if not reg_path.is_file():
        pytest.skip("tarraconian_hre reference repo not present")

    reg = load_tarraconian_discrepancy_register(reg_path)
    # Representative non-circumflex Tarraconian calques present in Section 4 col 6
    leaked = {
        ckey: reg[ckey].curated_candidates
        for ckey in (
            "c_cheongju",
            "c_gongju",
            "c_yingzhou_5",
            "c_yinzhou",
            "c_giurgiu",
            "c_dnipro",
            "c_serres",
            "c_kalliopolis",
            "c_bekes",
            "c_staffordshire",
        )
        if reg[ckey].curated_candidates
    }
    assert leaked == {}, f"Non-circumflex Tarraconian calques leaked into curated_candidates: {leaked}"


# ---------------------------------------------------------------------------
# 2. Validator Boundary & Cross-File Probes
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_date",
    ["2026-99-99", "2026-02-30", "2026-13-01", "26-12-27", "", None, 20261227],
)
def test_validator_rejects_malformed_last_updated(bad_date: Any) -> None:
    doc = _make_doc(
        {"h_a": _make_supra("h", "h_a", parent=None, capital="c_a", children=["e_a"])},
        last_updated=bad_date,
    )
    issues, _ = validate_provenance_data(doc, "bad_date.json")
    assert any(i.code == "P-META" for i in issues)


def test_validator_cross_file_capital_parent_duplicate_and_draft_r3(tmp_path: Path) -> None:
    (tmp_path / "western_europe").mkdir()
    (tmp_path / "western_europe" / "a.json").write_text(
        json.dumps(
            _make_doc(
                {
                    "h_a": _make_supra("h", "h_a", parent=None, capital="c_b", children=["e_a"]),
                    "e_a": _make_supra("e", "e_a", parent="h_a", capital="c_a", children=["k_a"]),
                    "k_a": _make_supra("k", "k_a", parent="e_a", capital="c_a", children=["d_a"]),
                    "d_a": _make_supra("d", "d_a", parent="k_a", capital="c_a", children=["c_a"]),
                    "c_a": _make_county("c_a", parent="d_a", province_id=1, barony_key="b_a"),
                },
                file_id="h_a",
                status="draft",
            )
        ),
        encoding="utf-8",
    )
    (tmp_path / "western_europe" / "b.json").write_text(
        json.dumps(
            _make_doc(
                {
                    "h_b": _make_supra("h", "h_b", parent=None, capital="c_b", children=["e_b"]),
                    "e_b": _make_supra("e", "e_b", parent="h_b", capital="c_b", children=["k_b"]),
                    "k_b": _make_supra("k", "k_b", parent="e_b", capital="c_b", children=["d_b"]),
                    "d_b": _make_supra("d", "d_b", parent="k_b", capital="c_b", children=["c_b"]),
                    "c_b": _make_county(
                        "c_b",
                        parent="d_b",
                        province_id=1,  # duplicate province_id across files
                        barony_key="b_b",
                        anachronism_type="post_867_eponym",
                        is_historical_at_867=False,
                    ),
                    "c_orphan": _make_county("c_orphan", parent="d_a", province_id=2, barony_key="b_o"),
                },
                file_id="h_b",
                status="draft",
            )
        ),
        encoding="utf-8",
    )

    rep_partial = validate_provenance_directory(tmp_path, require_full_coverage=False)
    codes_partial = {i["code"] for i in rep_partial["issues"]}
    assert "P-TREE-CAP" in codes_partial
    assert "P-DUP-PROV" in codes_partial
    assert "P-TREE-PARENT" in codes_partial
    assert "P-867-UNRESOLVED" not in codes_partial

    rep_full = validate_provenance_directory(tmp_path, require_full_coverage=True)
    codes_full = {i["code"] for i in rep_full["issues"]}
    assert "P-867-UNRESOLVED" in codes_full


def test_validator_rejects_empty_based_on_elements_and_titular_children(tmp_path: Path) -> None:
    """Reproduces validator bypasses on empty strings in based_on lists, titular children, and pre_867 circumflexes."""
    # 1. mpe_titles=[""] with empty notes in draft mode should not pass P-BASEDON
    doc_mpe = _make_doc(
        {"c_a": _make_county("c_a", mpe_titles=[""], notes="  ")},
        status="draft",
    )
    issues_mpe, _ = validate_provenance_data(doc_mpe, "empty_mpe.json")
    assert any(i.code == "P-BASEDON" for i in issues_mpe), "Validator allowed empty string in based_on.mpe_titles"

    # 2. sources=[""] should not pass P-BASEDON
    doc_src = _make_doc({"c_a": _make_county("c_a", sources=[""])})
    issues_src, _ = validate_provenance_data(doc_src, "empty_src.json")
    assert any(i.code == "P-BASEDON" for i in issues_src), "Validator allowed empty string in based_on.sources"

    # 3. pre_867_historical_names containing Tarraconian circumflex should trigger P-TARR-PHON
    doc_pre = _make_doc(
        {"c_a": _make_county("c_a", pre_867_historical_names=["Bêlgrat-in-Erdel"])},
        status="reviewed",
    )
    issues_pre, _ = validate_provenance_data(doc_pre, "pre_tarr.json")
    assert any(i.code == "P-TARR-PHON" for i in issues_pre), "Validator allowed Tarraconian circumflex in pre_867_historical_names"

    # 4. Titular title with non-empty children should be rejected
    (tmp_path / "western_europe").mkdir()
    (tmp_path / "western_europe" / "tit.json").write_text(
        json.dumps(
            _make_doc(
                {
                    "h_a": _make_supra("h", "h_a", parent=None, capital=None, children=["e_a"], is_titular=True),
                    "e_a": _make_supra("e", "e_a", parent="h_a", capital="c_a", children=["k_a"]),
                    "k_a": _make_supra("k", "k_a", parent="e_a", capital="c_a", children=["d_a"]),
                    "d_a": _make_supra("d", "d_a", parent="k_a", capital="c_a", children=["c_a"]),
                    "c_a": _make_county("c_a", parent="d_a", province_id=1, barony_key="b_a"),
                }
            )
        ),
        encoding="utf-8",
    )
    rep_tit = validate_provenance_directory(tmp_path)
    assert rep_tit["error_count"] > 0, "Validator allowed titular h_a to own non-titular children"


# ---------------------------------------------------------------------------
# 3. Full Map Data Cross-Check (27,419 provinces & dynamic provenance titles)
# ---------------------------------------------------------------------------


def test_web_public_data_matches_provenance_and_definitions_100_percent() -> None:
    paths = get_paths()
    web_data_dir = paths.web_dir / "public" / "data"
    manifest = json.loads((web_data_dir / "manifest.json").read_text(encoding="utf-8"))
    provinces_bundle = json.loads((web_data_dir / "provinces.json").read_text(encoding="utf-8"))
    titles_bundle = json.loads((web_data_dir / "titles.json").read_text(encoding="utf-8"))

    definitions = load_definition_csv(paths.mpe_definition_csv)
    non_landable = load_non_landable_provinces(paths.mpe_default_map)
    landable_pids = set(definitions.keys()) - non_landable

    # Load all provenance titles
    prov_files = [
        pjson
        for pjson in sorted(paths.provenance_dir.rglob("*.json"))
        if pjson.name != "region_manifest.json"
    ]
    prov_titles: dict[str, dict[str, Any]] = {}
    prov_status: dict[str, str] = {}
    prov_regions: set[str] = set()
    for pjson in prov_files:
        pdata = json.loads(pjson.read_text(encoding="utf-8"))
        prov_regions.add(pdata["macro_region"])
        st = pdata["status"]
        for tkey, tobj in pdata["titles"].items():
            prov_titles[tkey] = tobj
            prov_status[tkey] = st

    assert manifest["totalProvinces"] == len(definitions) == 27419
    assert manifest["landableProvinces"] == len(landable_pids) == 24709
    assert manifest["shiftedTitleCount"] == len(prov_titles)
    assert manifest["provenanceFilesLoaded"] == len(prov_files) >= 7
    assert len(prov_regions) == 7

    web_shifted = titles_bundle["shifted"]
    assert set(web_shifted.keys()) == set(prov_titles.keys())

    for tkey, po in prov_titles.items():
        wo = web_shifted[tkey]
        assert wo["tier"] == po["tier"]
        assert wo["parent"] == po["parent"]
        assert wo["capital"] == po["capital"]
        assert wo["children"] == po["children"]
        assert wo["isTitular"] == po["is_titular"]
        assert wo["isTrueHeg"] == po["is_true_hegemony"]
        assert wo["name"] == po["english_name"]
        assert wo["auditStatus"] == prov_status[tkey]
        if po["tier"] == "c":
            assert wo["provinceId"] == po["province_id"]
            assert wo["baronyKey"] == po["barony_key"]
            assert wo["holding867"] == po["holding_867"]
            ph = po["historicity_867"]
            wh = wo["historicity867"]
            assert wh["match"] == ph["tarraconian_audit_match"]
            assert wh["anachronismType"] == ph["anachronism_type"]
            assert wh["isHistorical867"] == ph["is_historical_at_867"]
            assert wh["firstMentionYear"] == ph["first_mention_year"]
            assert wh["pre867Names"] == ph["pre_867_historical_names"]
            assert wh["replacementApplied"] == ph["replacement_applied"]
            assert wh["exceptionReason"] == ph.get("exception_reason")
            assert wh["sourceUrl"] == ph["source_url"]

    # Check rgbToId exact 1:1
    expected_rgb = [[r, g, b, pid] for pid, (r, g, b, _n) in sorted(definitions.items())]
    assert provinces_bundle["rgbToId"] == expected_rgb

    # Check all 27,419 provinces
    prov_by_pid = {
        po["province_id"]: (tkey, po)
        for tkey, po in prov_titles.items()
        if po["tier"] == "c"
    }
    web_provs = provinces_bundle["provinces"]
    assert len(web_provs) == len(definitions)

    for pid in definitions:
        wp = web_provs[str(pid)]
        if pid in landable_pids:
            assert wp["l"] == 1
            ckey, cobj = prov_by_pid[pid]
            chain = {"c": ckey, "d": None, "k": None, "e": None, "h": None}
            cur = cobj["parent"]
            while cur is not None:
                pobj = prov_titles[cur]
                chain[pobj["tier"]] = cur
                cur = pobj["parent"]
            for tk in ("c", "d", "k", "e", "h"):
                assert wp[tk] == chain[tk]
            assert wp["hld"] == cobj["holding_867"]
            assert wp["hist"] == cobj["historicity_867"]["anachronism_type"]
            assert wp["aud"] == prov_status[ckey]
        else:
            assert wp["l"] == 0
            assert wp["hld"] == "water_or_impassable"
            assert wp["hist"] == "non_landable"
            assert wp["aud"] == "non_landable"
            for tk in ("c", "d", "k", "e", "h"):
                assert wp[tk] is None


def test_build_map_data_does_not_clobber_region_manifest_by_default(tmp_path: Path) -> None:
    rm_path = get_paths().provenance_dir / "region_manifest.json"
    before = rm_path.read_bytes()
    out_dir = tmp_path / "map_out"
    manifest = build_map_data(out_dir, write_region_manifest=False)
    prov_files = [
        pjson
        for pjson in sorted(get_paths().provenance_dir.rglob("*.json"))
        if pjson.name != "region_manifest.json"
    ]
    expected_title_count = sum(
        len(json.loads(pjson.read_text(encoding="utf-8"))["titles"]) for pjson in prov_files
    )
    prov_regions = {
        json.loads(pjson.read_text(encoding="utf-8"))["macro_region"] for pjson in prov_files
    }
    assert rm_path.read_bytes() == before
    assert manifest["landableProvinces"] == 24709
    assert manifest["shiftedTitleCount"] == expected_title_count
    assert manifest["provenanceFilesLoaded"] == len(prov_files) >= 7
    assert len(prov_regions) == 7
