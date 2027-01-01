"""Black-box acceptance & regression tests for Milestone 2 (tools, schema, join, validator, map pipeline)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from tools.config import (
    HISTORICAL_TYPES,
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    WorkspacePaths,
    get_paths,
)
from tools.map_pipeline.build_map_data import EMPIRE_TO_MACRO_REGION, build_map_data
from tools.validator.tarraconian_join import (
    BaronyHistoricity,
    CountyRegisterEntry,
    TARRACONIAN_PHONOLOGY_RE,
    load_tarraconian_barony_audits,
    load_tarraconian_discrepancy_register,
    resolve_mpe_barony_historicity,
)
from tools.validator.validate_provenance import (
    CHINA_DIVISION_OLD_E_KEYS,
    CHINA_DIVISION_TITULAR_H_KEYS,
    validate_provenance_data,
    validate_provenance_directory,
)

R2_TRIBAL_TYPES = (
    "opole",
    "zupa",
    "fylki",
    "kihelkond",
    "ulus",
    "dirah",
    "qabila",
    "kafu",
)


# ---------------------------------------------------------------------------
# Shared synthetic fixture builders
# ---------------------------------------------------------------------------


def _make_county(
    tkey: str = "c_one",
    *,
    parent: str | None = "d_one",
    province_id: int = 1,
    barony_key: str = "b_one",
    holding_867: str = "castle_holding",
    english_name: str = "One",
    cultural_names: dict[str, str] | None = None,
    historical_type: str = "fortress_seat",
    mpe_titles: list[str] | None = None,
    sources: list[str] | None = None,
    notes: str = "Synthetic county fixture.",
    anachronism_type: str = "attested_pre_867",
    is_historical_at_867: bool | None = True,
    replacement_applied: str | None = None,
    exception_reason: str | None = None,
    is_titular: bool = False,
    capital: str | None = None,
) -> dict[str, Any]:
    return {
        "tier": "c",
        "parent": parent,
        "capital": tkey if capital is None else capital,
        "province_id": province_id,
        "barony_key": barony_key,
        "holding_867": holding_867,
        "color": [120, 130, 140],
        "is_titular": is_titular,
        "is_true_hegemony": False,
        "english_name": english_name,
        "cultural_names": {} if cultural_names is None else cultural_names,
        "based_on": {
            "mpe_titles": [barony_key] if mpe_titles is None else mpe_titles,
            "historical_entity": english_name,
            "historical_type": historical_type,
            "sources": ["MPE"] if sources is None else sources,
            "notes": notes,
        },
        "historicity_867": {
            "tarraconian_audit_match": None,
            "anachronism_type": anachronism_type,
            "is_historical_at_867": is_historical_at_867,
            "first_mention_year": 867 if is_historical_at_867 else 1150,
            "pre_867_historical_names": [],
            "replacement_applied": replacement_applied,
            "exception_reason": exception_reason,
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
    english_name: str = "Test Realm",
    historical_type: str | None = None,
    is_titular: bool = False,
    is_true_hegemony: bool = False,
    notes: str = "Synthetic supra-county fixture.",
) -> dict[str, Any]:
    default_htype = {"d": "county", "k": "realm", "e": "kingdom", "h": "empire"}[tier]
    return {
        "tier": tier,
        "parent": parent,
        "capital": capital,
        "color": [100, 110, 120],
        "is_titular": is_titular,
        "is_true_hegemony": is_true_hegemony,
        "english_name": english_name,
        "cultural_names": {},
        "based_on": {
            "mpe_titles": [tkey],
            "historical_entity": english_name,
            "historical_type": historical_type or default_htype,
            "sources": ["MPE"],
            "notes": notes,
        },
        "historicity_867": None,
        "children": children,
    }


def _make_doc(
    titles: dict[str, Any],
    *,
    macro_region: str = "western_europe",
    file_id: str = "h_test",
    status: str = "draft",
    start_date: str = "867-01-01",
    revision: int = 1,
    last_updated: str = "2026-12-27",
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "macro_region": macro_region,
        "file_id": file_id,
        "start_date": start_date,
        "status": status,
        "revision": revision,
        "last_updated": last_updated,
        "titles": titles,
    }


def _make_valid_chain_titles() -> dict[str, Any]:
    return {
        "h_test": _make_supra("h", "h_test", parent=None, capital="c_one", children=["e_test"]),
        "e_test": _make_supra("e", "e_test", parent="h_test", capital="c_one", children=["k_test"]),
        "k_test": _make_supra("k", "k_test", parent="e_test", capital="c_one", children=["d_one"]),
        "d_one": _make_supra("d", "d_one", parent="k_test", capital="c_one", children=["c_one"]),
        "c_one": _make_county("c_one", parent="d_one", province_id=1, barony_key="b_one"),
    }


# ---------------------------------------------------------------------------
# 1. Config & Schema: R2 Tribal Unit Types + Region Manifest Invariants
# ---------------------------------------------------------------------------


def test_historical_types_includes_r2_tribal_units_and_matches_schema_doc() -> None:
    for r2_type in R2_TRIBAL_TYPES:
        assert r2_type in HISTORICAL_TYPES, f"Missing R2 type {r2_type!r} in HISTORICAL_TYPES"

    schema_md = (get_paths().workspace_root / "docs" / "PROVENANCE_SCHEMA.md").read_text(
        encoding="utf-8"
    )
    match = re.search(
        r"\|\s*`historical_type`\s*\|\s*string\s*\|\s*Yes\s*\|\s*Controlled vocabulary:\s*([^|]+)\|",
        schema_md,
    )
    assert match is not None, "Controlled vocabulary row not found in docs/PROVENANCE_SCHEMA.md"
    doc_types = set(re.findall(r'"([a-z0-9_]+)"', match.group(1)))
    assert doc_types == set(HISTORICAL_TYPES)

    # Validator accepts all 8 R2 tribal unit types on supra-county entries
    for r2_type in R2_TRIBAL_TYPES:
        doc = _make_doc(
            {
                "d_tribal": _make_supra(
                    "d",
                    "d_tribal",
                    parent="k_tribal",
                    capital="c_one",
                    children=["c_one"],
                    historical_type=r2_type,
                )
            }
        )
        issues, _ = validate_provenance_data(doc, "r2.json")
        assert issues == [], f"Unexpected issues for historical_type={r2_type!r}: {issues}"


def test_region_manifest_structural_invariants() -> None:
    manifest_path = get_paths().provenance_dir / "region_manifest.json"
    assert manifest_path.is_file()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["schema_version"] == "1.0"
    assert manifest["landable_provinces_total"] == 24709
    mr_map = manifest["macro_regions"]
    assert set(mr_map.keys()) == set(MACRO_REGIONS)
    assert len(mr_map) == 7

    all_roots: list[str] = []
    for mr, info in mr_map.items():
        roots = info["baseline_mpe_roots"]
        assert isinstance(roots, list) and len(roots) >= 1
        for r in roots:
            assert EMPIRE_TO_MACRO_REGION.get(r) == mr
        all_roots.extend(roots)

    assert len(all_roots) == 38
    assert len(set(all_roots)) == 38
    assert set(all_roots) == set(EMPIRE_TO_MACRO_REGION.keys())


# ---------------------------------------------------------------------------
# 2. Tarraconian Join: Discrepancy Register, Phonology Exclusion & 3-Tier Join
# ---------------------------------------------------------------------------


def test_discrepancy_register_parsing_and_phonology_exclusion(tmp_path: Path) -> None:
    register_md = tmp_path / "audit_discrepancy_register.md"
    register_md.write_text(
        """# Audit Discrepancy Register
## 2. Cadet Branch Realignment Coupling Summary
| House ID | Original Save Name | Phase 1 Baseline | Resolved Seat Origin | Final Tarraconian House Name | Living Members | Historical Resolution Justification |
| `13928` | **Kestenholz-Metz** | `Kestenholz-Metz` | `b_metz (Metz)` | **Kestenholz-Metz** | 3545 | Authentic pre-867 |

## 3. Dynamic Culture Realignment Coupling Summary
| Culture ID | Old In-Game Name | Divergence Date | Underlying Origin Seat | Resolved Historical Toponym |
| `260` | **Jutribocian** | 900.8.26 | `c_juterbog` | **Pagus Nicici** |

## 4. Master Title Discrepancy & Resolution Register (Synthetic)

| County Key | Current Save Name | De Jure Kingdom | Tier | Discrepancy / Mismatch Reason | Final Historical Resolution | Official Tarraconian Chancellery Title | Official Adjective | Historical & Etymological Justification |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `c_lasta` | **cn_tarr_hist_c_lasta** | k_abyssinia | **Tier 3** | Sub-barony `b_lalibela` (1181 AD) post-867. | **Option A:** `b_adafa` (Roha / Adafa) | **Magistrat van Rôhe** | *Rôher* | Roha (Adafa) was Zagwe seat. |
| `c_tigre` | **cn_tarr_hist_c_tigre** | k_abyssinia | **Tier 3** | Unverified title (unverified AD). | **Option A:** `None` (Aksûm) | **Magistrat van Aksûm** | *Aksûmer* | Aksum circumflexed in chancellery. |
| `c_amhara` | **cn_tarr_c_amhara** | k_abyssinia | **Tier 3** | Lacks attestation (unverified AD). | **Option B:** `Felsburch River Basin / Territorial Substrate` (Felsburch) | **Magistrat van Felsburch** | *Felsburcher* | Felsburch calque must be excluded. |
| `c_begemder` | **cn_tarr_c_begemder** | k_abyssinia | **Tier 3** | Lacks attestation (unverified AD). | **Option B:** `dem Tâborberch River Basin / Territorial Substrate` (dem Tâborberch) | **Magistrat van dem Tâborberch** | *dem Tâborbercher* | Prefix+circumflex+berch excluded. |
| `c_showa` | **cn_tarr_c_showa** | k_abyssinia | **Tier 3** | Lacks attestation (unverified AD). | **Option B:** `van Sêouwe River Basin / Territorial Substrate` (van Sêouwe) | **Magistrat van Sêouwe** | *Sêouweer* | van-prefix excluded. |
| `c_bystrzyca` | **cn_tarr_c_bystrzyca** | k_poland | **Tier 3** | Title renamed in (1200 AD). | **Option B:** `Bystrzyca River Basin / Territorial Substrate` (Bystrzyca) | **Magistrat van Bîstritze** | *Bîstritzer* | Authentic hydronym Bystrzyca. |
| `c_mixed` | **cn_tarr_c_mixed** | k_ruthenia | **Tier 2** | Named after prince (992 AD). | **Option B:** `Trubezh River (Trubizh / Trubêzh)` | **Magistrat van Trûbesch** | *Trûbescher* | Keep Trubizh, strip Trubêzh. |
| `c_earlymod` | **cn_tarr_c_earlymod** | k_don | **Tier 3** | Cossack stanitsa (1647 AD). | **Option B:** `Tanais River` (Tanais) | **Magistrat van Dôn** | *Dôner* | Early modern foundation. |
| `c_pre867` | **cn_tarr_c_pre867** | k_bavaria | **Tier 2** | Validated Pre-867 (788 AD) settlement. | **Option A:** `b_frantenhusa` (Frantenhusa) | **Magistrat van Frantenhûs** | *Frantenhûser* | Attested pre-867. |
""",
        encoding="utf-8",
    )

    reg = load_tarraconian_discrepancy_register(register_md)
    assert len(reg) == 9
    assert "c_juterbog" not in reg  # Section 3 ignored

    # Option A with barony_ref and clean candidates
    lasta = reg["c_lasta"]
    assert lasta.option == "A"
    assert lasta.barony_ref == "b_adafa"
    assert lasta.attestation_year == 1181
    assert lasta.anachronism_type == "high_late_medieval_attestation"
    assert lasta.is_historical_at_867 is False
    assert lasta.curated_candidates == ("Roha", "Adafa")

    # Option A with None + circumflexed Aksûm rejected
    tigre = reg["c_tigre"]
    assert tigre.option == "A"
    assert tigre.barony_ref is None
    assert tigre.curated_candidates == ()

    # Tarraconian phonology strictly excluded from Option B candidates
    for bad_key in ("c_amhara", "c_begemder", "c_showa"):
        assert reg[bad_key].curated_candidates == ()
        assert reg[bad_key].is_generic_substrate is True

    # Clean Option B substrate strips boilerplate
    bys = reg["c_bystrzyca"]
    assert bys.curated_candidates == ("Bystrzyca",)
    assert bys.is_generic_substrate is True
    assert bys.anachronism_type == "renamed_post_867"

    # Mixed parenthetical filters circumflexed alternative while keeping clean one
    mixed = reg["c_mixed"]
    assert mixed.anachronism_type == "post_867_eponym"
    assert mixed.curated_candidates == ("Trubezh River (Trubizh)",)

    # Early modern & validated pre-867 classifications
    assert reg["c_earlymod"].anachronism_type == "early_modern_foundation"
    assert reg["c_pre867"].anachronism_type == "attested_pre_867"
    assert reg["c_pre867"].is_historical_at_867 is True

    # No candidate anywhere leaks Tarraconian chancellery markers
    for entry in reg.values():
        for cand in entry.curated_candidates:
            assert not TARRACONIAN_PHONOLOGY_RE.search(cand)
            assert "Magistrat" not in cand
            assert "cn_tarr_" not in cand
            assert "Kestenholz" not in cand


def test_real_tarraconian_register_if_present_has_no_phonology_leaks() -> None:
    paths = get_paths()
    reg_path = paths.tarraconian_hre_dir / "audit_discrepancy_register.md"
    if not reg_path.is_file():
        pytest.skip("External tarraconian_hre register not present")
    reg = load_tarraconian_discrepancy_register(reg_path)
    assert len(reg) >= 2400
    for ckey, entry in reg.items():
        for cand in entry.curated_candidates:
            assert not TARRACONIAN_PHONOLOGY_RE.search(cand), f"{ckey} leaked {cand!r}"


def test_barony_audit_loader_filters_tarraconian_markers_and_handles_missing_replacements(
    tmp_path: Path,
) -> None:
    audit_dir = tmp_path / "anachronicity_audit"
    audit_dir.mkdir()
    (audit_dir / "barony_audit_e_test.json").write_text(
        json.dumps(
            {
                "schema_version": "2.0.1",
                "baronies": {
                    "b_good": {
                        "barony_key": "b_good",
                        "anachronism_type": "renamed_post_867",
                        "is_historical_at": {"867": False},
                        "first_mention_year": 1100,
                        "historical_names": [
                            {"name": "Stare Mesto"},
                            {"name": "cn_tarr_b_good"},
                            {"name": "Felsburch"},
                            {"name": "dem Tâborberch"},
                            {"name": "x_script_good"},
                        ],
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    audits = load_tarraconian_barony_audits(audit_dir, tmp_path / "missing_replacements")
    assert "b_good" in audits
    assert audits["b_good"].pre_867_historical_names == ("Stare Mesto",)


def test_resolve_mpe_barony_historicity_three_tier_precedence() -> None:
    barony_audits = {
        "b_brno": BaronyHistoricity(
            barony_key="b_brno",
            anachronism_type="attested_pre_867",
            is_historical_at_867=True,
            first_mention_year=850,
            pre_867_historical_names=("Mikulcice",),
            source_url="https://example.org/brno",
        )
    }
    register = {
        "c_brno": CountyRegisterEntry(
            county_key="c_brno",
            de_jure_kingdom="k_moravia",
            anachronism_type="high_late_medieval_attestation",
            is_historical_at_867=False,
            attestation_year=1091,
            option="A",
            barony_ref="b_znojmo",
            curated_candidates=("Mikulcice",),
            is_generic_substrate=False,
            justification="Test",
        ),
        "c_lasta": CountyRegisterEntry(
            county_key="c_lasta",
            de_jure_kingdom="k_abyssinia",
            anachronism_type="high_late_medieval_attestation",
            is_historical_at_867=False,
            attestation_year=1181,
            option="A",
            barony_ref="b_adafa",
            curated_candidates=("Roha", "Adafa"),
            is_generic_substrate=False,
            justification="Test",
        ),
    }

    # Priority 1: barony_audits overrides discrepancy_register
    p1 = resolve_mpe_barony_historicity("b_brno", "c_brno", "b_brno", barony_audits, register)
    assert p1["tarraconian_audit_match"] == "b_brno"
    assert p1["is_historical_at_867"] is True
    assert p1["source_url"] == "https://example.org/brno"

    # Priority 2a: county seat via mpe_county_capital
    p2_cap = resolve_mpe_barony_historicity(
        "b_lalibela", "c_lasta", "b_lalibela", barony_audits, register
    )
    assert p2_cap["tarraconian_audit_match"] == "c_lasta"
    assert p2_cap["pre_867_historical_names"] == ["Roha", "Adafa"]
    assert p2_cap["is_historical_at_867"] is False

    # Priority 2b: county seat via b_<county_stem>
    p2_stem = resolve_mpe_barony_historicity(
        "b_lasta", "c_lasta", "b_other", barony_audits, register
    )
    assert p2_stem["tarraconian_audit_match"] == "c_lasta"

    # Priority 2c: explicit barony_ref match on non-capital barony
    p2_ref = resolve_mpe_barony_historicity(
        "b_adafa", "c_lasta", "b_lalibela", barony_audits, register
    )
    assert p2_ref["tarraconian_audit_match"] == "c_lasta"

    # Priority 3a: non-seat sibling barony inside registered county does NOT inherit county flag
    p3_sib = resolve_mpe_barony_historicity(
        "b_sibling", "c_lasta", "b_lalibela", barony_audits, register
    )
    assert p3_sib["tarraconian_audit_match"] is None
    assert p3_sib["anachronism_type"] == "unmatched_mpe_province"

    # Priority 3b: completely unmatched county & barony
    p3_none = resolve_mpe_barony_historicity(
        "b_unknown", "c_unknown", "b_unknown", barony_audits, register
    )
    assert p3_none["tarraconian_audit_match"] is None
    assert p3_none["anachronism_type"] == "unmatched_mpe_province"


# ---------------------------------------------------------------------------
# 3. validate_provenance.py: Single-File & Cross-Title Invariants
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("mutator_name", "expected_code"),
    [
        ("bad_start_date", "P-META"),
        ("bad_revision_zero", "P-META"),
        ("bad_revision_bool", "P-META"),
        ("bad_last_updated", "P-META"),
        ("non_bool_titular", "P-TITULAR"),
        ("county_titular_true", "P-TITULAR"),
        ("non_titular_d_missing_parent", "P-TITULAR"),
        ("non_titular_d_empty_children", "P-TITULAR"),
        ("bad_anachronism_enum", "P-HIST-ENUM"),
        ("empty_sources", "P-BASEDON"),
        ("empty_notes_with_empty_mpe_titles", "P-BASEDON"),
        ("empty_notes_when_reviewed", "P-BASEDON"),
        ("tarr_cn_cultural_name", "P-TARR-PHON"),
        ("tarr_x_script_cultural_name", "P-TARR-PHON"),
        ("tarr_magistrat_english_name", "P-TARR-PHON"),
        ("tarr_circumflex_replacement", "P-TARR-PHON"),
        ("unresolved_post_867_on_reviewed", "P-867-UNRESOLVED"),
    ],
)
def test_validate_provenance_data_rejects_milestone2_error_codes(
    mutator_name: str, expected_code: str
) -> None:
    doc = _make_doc(_make_valid_chain_titles())

    if mutator_name == "bad_start_date":
        doc["start_date"] = "1066-01-01"
    elif mutator_name == "bad_revision_zero":
        doc["revision"] = 0
    elif mutator_name == "bad_revision_bool":
        doc["revision"] = True
    elif mutator_name == "bad_last_updated":
        doc["last_updated"] = "2026-13-45"
    elif mutator_name == "non_bool_titular":
        doc["titles"]["d_one"]["is_titular"] = "false"
    elif mutator_name == "county_titular_true":
        doc["titles"]["c_one"]["is_titular"] = True
    elif mutator_name == "non_titular_d_missing_parent":
        doc["titles"]["d_one"]["parent"] = None
    elif mutator_name == "non_titular_d_empty_children":
        doc["titles"]["d_one"]["children"] = []
    elif mutator_name == "bad_anachronism_enum":
        doc["titles"]["c_one"]["historicity_867"]["anachronism_type"] = "bogus_enum"
    elif mutator_name == "empty_sources":
        doc["titles"]["c_one"]["based_on"]["sources"] = []
    elif mutator_name == "empty_notes_with_empty_mpe_titles":
        doc["titles"]["c_one"]["based_on"]["mpe_titles"] = []
        doc["titles"]["c_one"]["based_on"]["notes"] = "   "
    elif mutator_name == "empty_notes_when_reviewed":
        doc["status"] = "reviewed"
        doc["titles"]["c_one"]["based_on"]["notes"] = ""
    elif mutator_name == "tarr_cn_cultural_name":
        doc["titles"]["c_one"]["cultural_names"] = {"name_list_german": "cn_tarr_one"}
    elif mutator_name == "tarr_x_script_cultural_name":
        doc["titles"]["c_one"]["cultural_names"] = {"name_list_german": "x_script_one"}
    elif mutator_name == "tarr_magistrat_english_name":
        doc["titles"]["c_one"]["english_name"] = "Magistrat van One"
    elif mutator_name == "tarr_circumflex_replacement":
        doc["titles"]["c_one"]["historicity_867"]["replacement_applied"] = "Kairwân"
    elif mutator_name == "unresolved_post_867_on_reviewed":
        doc["status"] = "reviewed"
        doc["titles"]["c_one"]["historicity_867"]["is_historical_at_867"] = False
        doc["titles"]["c_one"]["historicity_867"]["anachronism_type"] = "post_867_eponym"

    issues, _ = validate_provenance_data(doc, "mutated.json", valid_provinces={1})
    assert expected_code in {i.code for i in issues}


@pytest.mark.parametrize(
    "resolution_kind",
    ["replacement_applied", "unsettled_holding", "exception_reason", "notes_exception"],
)
def test_validate_provenance_data_accepts_valid_r3_resolutions_on_reviewed(
    resolution_kind: str,
) -> None:
    titles = _make_valid_chain_titles()
    c_one = titles["c_one"]
    c_one["historicity_867"]["is_historical_at_867"] = False
    c_one["historicity_867"]["anachronism_type"] = "renamed_post_867"

    if resolution_kind == "replacement_applied":
        c_one["historicity_867"]["replacement_applied"] = "Old Pre-867 Burg"
    elif resolution_kind == "unsettled_holding":
        c_one["holding_867"] = "unsettled_holding"
    elif resolution_kind == "exception_reason":
        c_one["historicity_867"]["exception_reason"] = "Earliest charter post-867, settlement older"
    elif resolution_kind == "notes_exception":
        c_one["based_on"]["notes"] = "867 exception: pastoral steppe corridor"

    doc = _make_doc(titles, status="reviewed")
    issues, _ = validate_provenance_data(doc, "resolved.json", valid_provinces={1})
    assert issues == []


def _write_prov_tree_fixture(
    prov_dir: Path,
    titles: dict[str, Any],
    *,
    macro_region: str = "western_europe",
    dir_region: str | None = None,
    status: str = "draft",
) -> Path:
    target_dir = prov_dir / (dir_region or macro_region)
    target_dir.mkdir(parents=True, exist_ok=True)
    doc = _make_doc(titles, macro_region=macro_region, status=status)
    p = target_dir / "h_test.json"
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


@pytest.mark.parametrize(
    ("case_name", "expected_code"),
    [
        ("parent_missing", "P-TREE-PARENT"),
        ("parent_missing_child_backlink", "P-TREE-PARENT"),
        ("child_missing", "P-TREE-CHILD"),
        ("child_wrong_parent", "P-TREE-CHILD"),
        ("child_wrong_tier", "P-TREE-CHILD"),
        ("county_wrong_capital", "P-TREE-CAP"),
        ("supra_capital_out_of_subtree", "P-TREE-CAP"),
        ("parent_cycle", "P-CYCLE"),
        ("duplicate_barony_key", "P-DUP-BKEY"),
        ("region_dir_mismatch", "P-REGION-DIR"),
    ],
)
def test_validate_provenance_directory_catches_tree_symmetry_and_integrity_errors(
    tmp_path: Path, case_name: str, expected_code: str
) -> None:
    prov_dir = tmp_path / "provenance"
    titles = _make_valid_chain_titles()
    dir_override: str | None = None

    if case_name == "parent_missing":
        titles["c_one"]["parent"] = "d_missing"
    elif case_name == "parent_missing_child_backlink":
        titles["c_two"] = _make_county("c_two", parent="d_one", province_id=2, barony_key="b_two")
    elif case_name == "child_missing":
        titles["d_one"]["children"].append("c_missing")
    elif case_name == "child_wrong_parent":
        titles["d_two"] = _make_supra("d", "d_two", parent="k_test", capital="c_two", children=["c_two"])
        titles["k_test"]["children"].append("d_two")
        titles["c_two"] = _make_county("c_two", parent="d_two", province_id=2, barony_key="b_two")
        titles["d_one"]["children"].append("c_two")
    elif case_name == "child_wrong_tier":
        titles["e_test"]["children"].append("d_one")
    elif case_name == "county_wrong_capital":
        titles["c_one"]["capital"] = "c_other"
    elif case_name == "supra_capital_out_of_subtree":
        titles["d_two"] = _make_supra("d", "d_two", parent="k_test", capital="c_two", children=["c_two"])
        titles["k_test"]["children"].append("d_two")
        titles["c_two"] = _make_county("c_two", parent="d_two", province_id=2, barony_key="b_two")
        titles["d_one"]["capital"] = "c_two"
    elif case_name == "parent_cycle":
        titles["d_two"] = _make_supra("d", "d_two", parent="d_one", capital="c_one", children=["c_one"])
        titles["d_one"]["parent"] = "d_two"
    elif case_name == "duplicate_barony_key":
        titles["c_two"] = _make_county("c_two", parent="d_one", province_id=2, barony_key="b_one")
        titles["d_one"]["children"].append("c_two")
    elif case_name == "region_dir_mismatch":
        dir_override = "india"

    _write_prov_tree_fixture(prov_dir, titles, dir_region=dir_override)
    report = validate_provenance_directory(prov_dir, require_full_coverage=False)
    assert report["status"] == "FAIL"
    assert expected_code in report["error_counts_by_code"]


def test_validate_provenance_directory_catches_p_heg_set_on_unflattened_china(
    tmp_path: Path,
) -> None:
    prov_dir = tmp_path / "provenance"
    def_csv = tmp_path / "definition.csv"
    def_csv.write_text("0;0;0;0;x;x;\n1;10;20;30;ONE;x;\n", encoding="utf-8")
    def_map = tmp_path / "default.map"
    def_map.write_text("# empty\n", encoding="utf-8")

    titles: dict[str, Any] = {
        "h_china": _make_supra(
            "h",
            "h_china",
            parent=None,
            capital="c_one",
            children=["e_zhongyuan"],
            is_true_hegemony=True,
            historical_type="hegemony",
        ),
        "e_zhongyuan": _make_supra(
            "e", "e_zhongyuan", parent="h_china", capital="c_one", children=["k_one"]
        ),
        "k_one": _make_supra("k", "k_one", parent="e_zhongyuan", capital="c_one", children=["d_one"]),
        "d_one": _make_supra("d", "d_one", parent="k_one", capital="c_one", children=["c_one"]),
        "c_one": _make_county("c_one", parent="d_one", province_id=1, barony_key="b_one"),
    }
    for super_h in sorted(TITULAR_SUPER_HEGEMONIES):
        titles[super_h] = _make_supra(
            "h",
            super_h,
            parent=None,
            capital=None,
            children=[],
            is_titular=True,
            is_true_hegemony=True,
            historical_type="hegemony",
        )
    # Deliberately omit h_zhongyuan and retain e_zhongyuan -> triggers P-HEG-SET
    for div_h in CHINA_DIVISION_TITULAR_H_KEYS[1:]:
        titles[div_h] = _make_supra(
            "h",
            div_h,
            parent=None,
            capital=None,
            children=[],
            is_titular=True,
            is_true_hegemony=False,
        )

    _write_prov_tree_fixture(prov_dir, titles, macro_region="east_se_asia")
    report = validate_provenance_directory(
        prov_dir, definition_csv=def_csv, default_map=def_map, require_full_coverage=True
    )
    assert report["status"] == "FAIL"
    assert "P-HEG-SET" in report["error_counts_by_code"]
    heg_msgs = [i["message"] for i in report["issues"] if i["code"] == "P-HEG-SET"]
    assert any(CHINA_DIVISION_OLD_E_KEYS[0] in m for m in heg_msgs)
    assert any("h_zhongyuan" in m for m in heg_msgs)


# ---------------------------------------------------------------------------
# 4. build_map_data.py: Provenance Overlay, No Stale Leakage & Manifest Safety
# ---------------------------------------------------------------------------


def test_build_map_data_overlays_provenance_without_clobbering_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mpe_dir = tmp_path / "mpe"
    (mpe_dir / "map_data").mkdir(parents=True)
    (mpe_dir / "common" / "landed_titles").mkdir(parents=True)
    (mpe_dir / "history" / "provinces").mkdir(parents=True)
    (mpe_dir / "localization" / "english").mkdir(parents=True)

    (mpe_dir / "map_data" / "definition.csv").write_text(
        "0;0;0;0;x;x;\n1;10;20;30;ONE;x;\n2;40;50;60;TWO;x;\n3;0;0;255;SEA;x;\n",
        encoding="utf-8",
    )
    (mpe_dir / "map_data" / "default.map").write_text(
        "sea_zones = LIST { 3 }\n", encoding="utf-8"
    )
    (mpe_dir / "map_data" / "provinces.png").write_bytes(b"PNG_SYNTHETIC_STUB")
    (mpe_dir / "history" / "provinces" / "00_test.txt").write_text(
        "1 = { holding = castle_holding }\n2 = { holding = city_holding }\n",
        encoding="utf-8",
    )
    (mpe_dir / "localization" / "english" / "titles_l_english.yml").write_text(
        '\ufeffl_english:\n e_spain:0 "Hispania"\n b_one:0 "One"\n b_two:0 "Two"\n',
        encoding="utf-8",
    )
    (mpe_dir / "common" / "landed_titles" / "00_test.txt").write_text(
        """
        e_spain = {
            color = { 200 180 20 }
            capital = c_stale_galicia
            k_stale_galicia = {
                color = { 190 170 20 }
                capital = c_stale_galicia
                d_stale_coruna = {
                    color = { 180 160 20 }
                    capital = c_stale_galicia
                    c_stale_galicia = {
                        color = { 170 150 20 }
                        b_one = { province = 1 }
                        b_two = { province = 2 }
                    }
                }
            }
        }
        """,
        encoding="utf-8",
    )

    prov_dir = tmp_path / "provenance"
    we_dir = prov_dir / "western_europe"
    we_dir.mkdir(parents=True)
    sentinel_manifest = {"schema_version": "1.0", "sentinel": "keep_me_intact"}
    (prov_dir / "region_manifest.json").write_text(
        json.dumps(sentinel_manifest), encoding="utf-8"
    )

    prov_titles = {
        "h_spain": _make_supra(
            "h", "h_spain", parent=None, capital="c_one", children=["e_asturias_867"]
        ),
        "e_asturias_867": _make_supra(
            "e",
            "e_asturias_867",
            parent="h_spain",
            capital="c_one",
            children=["k_galicia_867"],
            english_name="Asturias",
        ),
        "k_galicia_867": _make_supra(
            "k",
            "k_galicia_867",
            parent="e_asturias_867",
            capital="c_one",
            children=["d_coruna_867"],
            english_name="Galicia",
        ),
        "d_coruna_867": _make_supra(
            "d",
            "d_coruna_867",
            parent="k_galicia_867",
            capital="c_one",
            children=["c_one", "c_two"],
            english_name="Coruna",
        ),
        "c_one": _make_county(
            "c_one",
            parent="d_coruna_867",
            province_id=1,
            barony_key="b_one",
            holding_867="tribal_holding",
            english_name="Brigantia",
            anachronism_type="renamed_post_867",
            is_historical_at_867=False,
            replacement_applied="Brigantia",
        ),
        "c_two": _make_county(
            "c_two",
            parent="d_coruna_867",
            province_id=2,
            barony_key="b_two",
            holding_867="unsettled_holding",
            english_name="Two",
            anachronism_type="post_867_eponym",
            is_historical_at_867=False,
            exception_reason="Sparse coastal outpost in 867",
        ),
    }
    (we_dir / "h_spain.json").write_text(
        json.dumps(_make_doc(prov_titles, file_id="h_spain", status="reviewed")),
        encoding="utf-8",
    )

    fake_paths = WorkspacePaths(
        workspace_root=tmp_path,
        mpe_base_dir=mpe_dir,
        abac_ref_dir=tmp_path / "abac_unused",
        k_audits_dir=tmp_path / "k_audits_unused",
        provenance_dir=prov_dir,
        mod_output_dir=tmp_path / "mod",
        reports_dir=tmp_path / "reports",
        web_dir=tmp_path / "web",
        tarraconian_hre_dir=tmp_path / "tarr_unused",
        ck3_install_dir=tmp_path / "ck3_unused",
        ck3_user_dir=tmp_path / "ck3_user_unused",
    )
    monkeypatch.setattr("tools.map_pipeline.build_map_data.get_paths", lambda: fake_paths)

    out_dir = tmp_path / "web" / "public" / "data"
    manifest = build_map_data(out_dir, write_region_manifest=False)

    # 1. region_manifest.json was NOT overwritten
    assert json.loads((prov_dir / "region_manifest.json").read_text(encoding="utf-8")) == sentinel_manifest

    # 2. Manifest counters reflect provenance overlay
    assert manifest["landableProvinces"] == 2
    assert manifest["provenanceFilesLoaded"] == 1

    titles_bundle = json.loads((out_dir / "titles.json").read_text(encoding="utf-8"))
    shifted = titles_bundle["shifted"]
    provs_bundle = json.loads((out_dir / "provinces.json").read_text(encoding="utf-8"))
    provs = provs_bundle["provinces"]

    # 3. No stale baseline shifted titles leaked into titles.json["shifted"]
    for stale_key in ("e_stale_galicia", "k_stale_coruna", "d_stale_galicia"):
        assert stale_key not in shifted

    # 4. Provenance hierarchy & R3 fields reflected in titles.json and provinces.json
    assert shifted["c_one"]["historicity867"]["replacementApplied"] == "Brigantia"
    assert shifted["c_two"]["historicity867"]["exceptionReason"] == "Sparse coastal outpost in 867"

    p1 = provs["1"]
    assert (p1["c"], p1["d"], p1["k"], p1["e"], p1["h"]) == (
        "c_one",
        "d_coruna_867",
        "k_galicia_867",
        "e_asturias_867",
        "h_spain",
    )
    assert p1["hld"] == "tribal_holding"
    assert p1["hist"] == "renamed_post_867"
    assert p1["aud"] == "reviewed"

    p2 = provs["2"]
    assert p2["hld"] == "unsettled_holding"
    assert p2["hist"] == "post_867_eponym"
    assert p2["aud"] == "reviewed"

    # Non-landable province keeps non_landable markers
    assert provs["3"]["l"] == 0
    assert provs["3"]["aud"] == "non_landable"


def test_build_map_data_write_region_manifest_rejects_unmapped_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mpe_dir = tmp_path / "mpe"
    (mpe_dir / "map_data").mkdir(parents=True)
    (mpe_dir / "common" / "landed_titles").mkdir(parents=True)
    (mpe_dir / "history" / "provinces").mkdir(parents=True)
    (mpe_dir / "localization" / "english").mkdir(parents=True)

    (mpe_dir / "map_data" / "definition.csv").write_text(
        "0;0;0;0;x;x;\n1;10;20;30;ONE;x;\n", encoding="utf-8"
    )
    (mpe_dir / "map_data" / "default.map").write_text("# empty\n", encoding="utf-8")
    (mpe_dir / "map_data" / "provinces.png").write_bytes(b"PNG")
    (mpe_dir / "common" / "landed_titles" / "00_test.txt").write_text(
        "e_unmapped_fantasy = { k_a = { d_a = { c_a = { b_a = { province = 1 } } } } }\n",
        encoding="utf-8",
    )

    fake_paths = WorkspacePaths(
        workspace_root=tmp_path,
        mpe_base_dir=mpe_dir,
        abac_ref_dir=tmp_path / "abac_unused",
        k_audits_dir=tmp_path / "k_audits_unused",
        provenance_dir=tmp_path / "provenance",
        mod_output_dir=tmp_path / "mod",
        reports_dir=tmp_path / "reports",
        web_dir=tmp_path / "web",
        tarraconian_hre_dir=tmp_path / "tarr_unused",
        ck3_install_dir=tmp_path / "ck3_unused",
        ck3_user_dir=tmp_path / "ck3_user_unused",
    )
    monkeypatch.setattr("tools.map_pipeline.build_map_data.get_paths", lambda: fake_paths)

    with pytest.raises(KeyError, match="e_unmapped_fantasy"):
        build_map_data(tmp_path / "out", write_region_manifest=True)
