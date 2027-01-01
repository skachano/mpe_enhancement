"""Unit tests for Milestone 0: config, Paradox parser, provenance validator, mod validator."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.config import TRUE_HEGEMONIES, get_paths
from tools.paradox_parser import Block, ParadoxParseError, parse_text
from tools.validator.validate_mod import validate_mod
from tools.validator.validate_provenance import validate_provenance_data


def test_config_paths_and_true_hegemonies() -> None:
    paths = get_paths()
    assert paths.mpe_base_dir.is_dir()
    assert paths.mpe_definition_csv.is_file()
    assert paths.mpe_default_map.is_file()
    assert len(TRUE_HEGEMONIES) == 7
    assert "h_china" in TRUE_HEGEMONIES
    assert "h_carolingian" in TRUE_HEGEMONIES


def test_paradox_parser_handles_tagged_blocks_dups_and_comments() -> None:
    script = """\ufeff
    @score = 100
    # Comment line
    sea_zones = RANGE { 10 20 }
    h_china = {
        color = hsv { 0.1 0.5 0.9 }
        rite = coptic_rite
        rite = ethiopian_rite
        can_create = {
            tier >= kingdom
            NOT = { exists = situation:dynastic_cycle }
        }
    }
    """
    root = parse_text(script)
    assert root.get("@score") == "100"
    sea = root.get("sea_zones")
    assert isinstance(sea, Block)
    assert sea.tag == "RANGE"
    assert sea.values() == ["10", "20"]

    china = root.get("h_china")
    assert isinstance(china, Block)
    assert china.get_all("rite") == ["coptic_rite", "ethiopian_rite"]
    color = china.get("color")
    assert isinstance(color, Block)
    assert color.tag == "hsv"
    assert color.values() == ["0.1", "0.5", "0.9"]


def test_paradox_parser_rejects_unbalanced_braces() -> None:
    with pytest.raises(ParadoxParseError):
        parse_text("h_china = { color = { 1 2 3 }")
    with pytest.raises(ParadoxParseError):
        parse_text("h_china = { } }")


def test_provenance_validator_accepts_valid_and_rejects_invalid() -> None:
    valid_doc = {
        "schema_version": "1.0",
        "macro_region": "central_northern_europe",
        "file_id": "e_bohemia",
        "start_date": "867-01-01",
        "status": "draft",
        "revision": 1,
        "last_updated": "2026-12-27",
        "titles": {
            "c_praha": {
                "tier": "c",
                "parent": "d_praha",
                "capital": "c_praha",
                "province_id": 4125,
                "barony_key": "b_praha",
                "holding_867": "castle_holding",
                "color": [199, 114, 15],
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": "Prague",
                "cultural_names": {"name_list_czech": "cn_praha"},
                "based_on": {
                    "mpe_titles": ["b_praha"],
                    "historical_entity": "Prague Castle",
                    "historical_type": "fortress_seat",
                    "sources": ["MPE"],
                    "notes": "Test fixture",
                },
                "historicity_867": {
                    "tarraconian_audit_match": "b_praha",
                    "anachronism_type": "attested_pre_867",
                    "is_historical_at_867": True,
                    "first_mention_year": 867,
                    "pre_867_historical_names": [],
                    "replacement_applied": None,
                    "source_url": None,
                },
                "children": [],
            }
        },
    }
    issues, titles = validate_provenance_data(valid_doc, "fixture.json", valid_provinces={4125})
    assert issues == []
    assert "c_praha" in titles

    # Break true_hegemony rule & holding type
    bad_doc = json.loads(json.dumps(valid_doc))
    bad_doc["titles"]["c_praha"]["is_true_hegemony"] = True
    bad_doc["titles"]["c_praha"]["holding_867"] = "bogus_holding"
    bad_issues, _ = validate_provenance_data(bad_doc, "bad.json", valid_provinces={4125})
    codes = {i.code for i in bad_issues}
    assert "P-HEG" in codes
    assert "P-HOLDING" in codes


def test_mod_validator_strict_catches_missing_unsettled_holding(tmp_path: Path) -> None:
    mod_dir = tmp_path / "mod"
    (mod_dir / "common" / "landed_titles").mkdir(parents=True)
    (mod_dir / "common" / "holdings").mkdir(parents=True)
    (mod_dir / "localization" / "english").mkdir(parents=True)

    (mod_dir / "common" / "landed_titles" / "00_test.txt").write_text(
        """
        h_roman_empire = { color = { 167 10 0 } }
        h_roman_republic = { color = { 201 12 0 } }
        h_carolingian = { color = { 11 22 170 } }
        h_eastern_roman_empire = { color = { 150 35 165 } }
        h_dar_al_islam = { color = { 20 160 30 } }
        h_india = { color = { 255 110 0 } }
        h_china = {
            color = { 230 180 10 }
            capital = c_one
            e_north = {
                color = { 200 180 10 }
                capital = c_one
                k_a = {
                    color = { 100 100 100 }
                    capital = c_one
                    d_a = {
                        color = { 100 100 100 }
                        capital = c_one
                        c_one = {
                            color = { 100 100 100 }
                            b_one = { province = 1 }
                        }
                    }
                }
            }
        }
        """,
        encoding="utf-8",
    )
    (mod_dir / "common" / "holdings" / "00_holdings.txt").write_text(
        "castle_holding = { primary_district = castle_holding_district }",
        encoding="utf-8",
    )
    (mod_dir / "localization" / "english" / "titles_l_english.yml").write_text(
        '\ufeffl_english:\n h_china:0 "China"\n',
        encoding="utf-8",
    )
    def_csv = tmp_path / "definition.csv"
    def_csv.write_text("0;0;0;0;x;x;\n1;10;20;30;ONE;x;\n", encoding="utf-8")
    def_map = tmp_path / "default.map"
    def_map.write_text("# empty\n", encoding="utf-8")

    report = validate_mod(mod_dir, def_csv, def_map, mode="mpe867")
    assert report["status"] == "FAIL"
    gates = {i["gate"] for i in report["issues"] if i["severity"] == "error"}
    assert "V-HOLDING" in gates  # missing unsettled_holding
    assert "V-LOC" in gates  # missing loc for titles
