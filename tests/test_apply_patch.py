"""Unit tests for tools/apply_provenance_patch.py."""

from __future__ import annotations

import pytest

from tools.apply_provenance_patch import PatchError, apply_patch_to_doc
from tools.validator.validate_provenance import validate_provenance_data


def _sample_doc() -> dict:
    return {
        "schema_version": "1.0",
        "macro_region": "eastern_europe_steppe",
        "file_id": "h_russia",
        "start_date": "867-01-01",
        "status": "reviewed",
        "revision": 3,
        "last_updated": "2026-12-27",
        "titles": {
            "h_russia": {
                "tier": "h",
                "parent": None,
                "capital": "c_orsha",
                "color": [80, 120, 80],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Russia",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["e_russia"],
                    "historical_entity": "Rus",
                    "historical_type": "empire",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": None,
                "children": ["e_white_rus"],
            },
            "e_white_rus": {
                "tier": "e",
                "parent": "h_russia",
                "capital": "c_orsha",
                "color": [100, 140, 100],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "White Rus",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["k_white_rus"],
                    "historical_entity": "White Rus",
                    "historical_type": "kingdom",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": None,
                "children": ["k_minsk", "k_polotsk"],
            },
            "k_minsk": {
                "tier": "k",
                "parent": "e_white_rus",
                "capital": "c_orsha",
                "color": [100, 140, 91],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Minsk",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["d_minsk"],
                    "historical_entity": "Minsk",
                    "historical_type": "tribal_territory",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": None,
                "children": ["d_orsha"],
            },
            "k_polotsk": {
                "tier": "k",
                "parent": "e_white_rus",
                "capital": "c_orsha",
                "color": [120, 150, 110],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Polotsk",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["d_polotsk"],
                    "historical_entity": "Polochans",
                    "historical_type": "tribal_territory",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": None,
                "children": [],
            },
            "d_orsha": {
                "tier": "d",
                "parent": "k_minsk",
                "capital": "c_orsha",
                "color": [100, 140, 91],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Orsha",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["c_orsha"],
                    "historical_entity": "Orshitsa Opole",
                    "historical_type": "opole",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": None,
                "children": ["c_orsha", "c_starobin"],
            },
            "c_orsha": {
                "tier": "c",
                "parent": "d_orsha",
                "capital": "c_orsha",
                "province_id": 5100,
                "barony_key": "b_orsha",
                "holding_867": "tribal_holding",
                "color": [100, 140, 91],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Orsha",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["b_orsha"],
                    "historical_entity": "Orsha",
                    "historical_type": "settlement",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": {
                    "tarraconian_audit_match": None,
                    "anachronism_type": "unmatched_mpe_province",
                    "is_historical_at_867": None,
                    "first_mention_year": None,
                    "pre_867_historical_names": [],
                    "replacement_applied": None,
                    "source_url": None,
                },
                "children": [],
            },
            "c_starobin": {
                "tier": "c",
                "parent": "d_orsha",
                "capital": "c_starobin",
                "province_id": 21202,
                "barony_key": "b_starobin",
                "holding_867": "unsettled_holding",
                "color": [110, 140, 91],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Starobin",
                "cultural_names": {},
                "based_on": {
                    "mpe_titles": ["b_starobin"],
                    "historical_entity": "Starobin",
                    "historical_type": "unsettled_slot",
                    "sources": ["MPE"],
                    "notes": "Test fixture note.",
                },
                "historicity_867": {
                    "tarraconian_audit_match": None,
                    "anachronism_type": "unmatched_mpe_province",
                    "is_historical_at_867": None,
                    "first_mention_year": None,
                    "pre_867_historical_names": [],
                    "replacement_applied": None,
                    "source_url": None,
                },
                "children": [],
            },
        },
    }


def test_apply_patch_reparent_rename_and_retire() -> None:
    doc = _sample_doc()
    patch = {
        "target_file": "eastern_europe_steppe/h_russia.json",
        "reparent": {"d_orsha": "k_polotsk"},
        "update_titles": {
            "c_starobin": {
                "english_name": "Moroch",
                "based_on": {
                    "historical_entity": "Moroch River Tract (867)",
                    "historical_type": "hydronym",
                    "notes": "Replaced 16th-c. Starobin.",
                },
            }
        },
        "retire_titles": ["k_minsk"],
    }
    patched, stats = apply_patch_to_doc(doc, patch)
    assert stats == {"created": 0, "reparented": 1, "capitals_set": 0, "updated": 1, "retired": 1}
    assert "k_minsk" not in patched["titles"]
    assert patched["titles"]["d_orsha"]["parent"] == "k_polotsk"
    assert "d_orsha" in patched["titles"]["k_polotsk"]["children"]
    assert patched["titles"]["c_starobin"]["english_name"] == "Moroch"
    assert patched["titles"]["c_starobin"]["historicity_867"]["replacement_applied"] == "Moroch"
    assert patched["titles"]["c_starobin"]["based_on"]["mpe_titles"] == ["b_starobin"]
    assert patched["revision"] == 4

    issues, _ = validate_provenance_data(patched, "fixture.json", valid_provinces={5100, 21202})
    assert issues == []


def test_apply_patch_blocks_retiring_non_empty_or_county() -> None:
    doc = _sample_doc()
    with pytest.raises(PatchError, match="still has children"):
        apply_patch_to_doc(doc, {"retire_titles": ["k_minsk"]})
    with pytest.raises(PatchError, match="forbidden"):
        apply_patch_to_doc(doc, {"retire_titles": ["c_starobin"]})
