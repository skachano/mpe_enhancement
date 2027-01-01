"""Black-box acceptance tests for the Global 867 h_/e_ audit and provenance application."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from tools.config import (
    HISTORICAL_TYPES,
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    TRUE_HEGEMONIES,
    get_paths,
)
from tools.harmonize_colors import PLACEHOLDER_COLORS
from tools.validator.tarraconian_join import TARRACONIAN_PHONOLOGY_RE
from tools.validator.validate_provenance import (
    CHINA_DIVISION_OLD_E_KEYS,
    CHINA_DIVISION_TITULAR_H_KEYS,
)

# Frozen Day-1 / pre-M8 baseline inventory from patches/macro_h_e_skeleton.json
# (49 h_ + 226 e_ = 275 baseline titles across 7 macro-regions, 24,709 landable c_).
BASELINE_H_BY_REGION: dict[str, tuple[str, ...]] = {
    "western_europe": ("h_britannia", "h_carolingian", "h_france", "h_spain"),
    "central_northern_europe": (
        "h_germany",
        "h_scandinavia",
        "h_wendish_empire",
        "h_west_slavia",
    ),
    "mediterranean_mena": (
        "h_arabia",
        "h_byzantium",
        "h_dar_al_islam",
        "h_eastern_roman_empire",
        "h_italy",
        "h_maghreb",
        "h_persia",
        "h_roman_empire",
        "h_roman_republic",
    ),
    "eastern_europe_steppe": (
        "h_carpathia",
        "h_caspian-pontic_steppe",
        "h_mongolia",
        "h_russia",
        "h_siberia",
        "h_tartaria",
        "h_turan",
        "h_volga-ural",
    ),
    "east_se_asia": (
        "h_amur",
        "h_andong",
        "h_china",
        "h_goryeo",
        "h_japan",
        "h_jingyang",
        "h_kambuja",
        "h_liangyi",
        "h_lingnan",
        "h_nusantara",
        "h_srivijaya",
        "h_suvarnabhumi",
        "h_tibet",
        "h_yongliang",
        "h_zhongyuan",
    ),
    "india": ("h_bengal", "h_deccan", "h_india", "h_rajastan"),
    "africa": ("h_abyssinia", "h_azania", "h_guinea", "h_kanem_bornu", "h_mali"),
}

BASELINE_E_BY_REGION: dict[str, tuple[str, ...]] = {
    "western_europe": (
        "e_england",
        "e_ireland",
        "e_scotland",
        "e_wales",
        "e_aquitaine",
        "e_brittany",
        "e_burgundy",
        "e_france",
        "e_gascony",
        "e_gothia",
        "e_andalusia",
        "e_aragon",
        "e_badajoz",
        "e_castille",
        "e_leon",
        "e_navarra",
        "e_portugal",
        "e_spanish_galicia",
        "e_valencia",
    ),
    "central_northern_europe": (
        "e_alemania",
        "e_bavaria",
        "e_carinthia",
        "e_franconia",
        "e_lotharingia",
        "e_saxony",
        "e_denmark",
        "e_finland",
        "e_norway",
        "e_sapmi",
        "e_sweden",
        "e_esthonia",
        "e_lithuania",
        "e_pomerania",
        "e_bohemia",
        "e_galicia-volhynia",
        "e_moravia",
        "e_poland",
        "e_sorbia",
    ),
    "mediterranean_mena": (
        "e_arabia",
        "e_egypt",
        "e_jerusalem",
        "e_oman",
        "e_syria",
        "e_yemen",
        "e_anatolia",
        "e_antioch",
        "e_armenia",
        "e_bulgaria",
        "e_croatia",
        "e_cyprus",
        "e_epirus",
        "e_georgia",
        "e_hellas",
        "e_krete",
        "e_nikaea",
        "e_pontus",
        "e_serbia",
        "e_sicily",
        "e_thessalonika",
        "e_venice",
        "e_italy",
        "e_romagna",
        "e_sardinia",
        "e_africa",
        "e_anbiya",
        "e_maghreb",
        "e_sahara",
        "e_tahert",
        "e_daylam",
        "e_jazira",
        "e_kabulistan",
        "e_khorasan",
        "e_makran",
        "e_mesopotamia",
        "e_persia",
        "e_shirvan",
    ),
    "eastern_europe_steppe": (
        "e_dacia",
        "e_hungary",
        "e_moldavia",
        "e_nitra",
        "e_wallachia",
        "e_caspian_steppe",
        "e_caucasus",
        "e_pontic_steppe",
        "e_angara",
        "e_buryatia",
        "e_gobi",
        "e_khakassia",
        "e_naimania",
        "e_otuken",
        "e_tuva",
        "e_bjarmaland",
        "e_novgorod",
        "e_opolye",
        "e_ruthenia",
        "e_white_rus",
        "e_ob",
        "e_sibir",
        "e_yugra",
        "e_cuman",
        "e_dzungaria",
        "e_kipchak",
        "e_qara_dala",
        "e_saryarka",
        "e_zhetysu",
        "e_khotan",
        "e_oghuz_il",
        "e_syr_darya",
        "e_transoxiana",
        "e_bashkiria",
        "e_mordvinia",
        "e_permia",
        "e_volga_bulgaria",
    ),
    "east_se_asia": (
        "e_amur",
        "e_aynumosir",
        "e_hitakami",
        "e_balhae",
        "e_khitan",
        "e_luzhen",
        "e_raole",
        "e_shiwei",
        "e_daibei",
        "e_dali",
        "e_dongchuan",
        "e_fujian",
        "e_guannei",
        "e_hebei",
        "e_hedong",
        "e_henan",
        "e_hexi",
        "e_huainan",
        "e_hunan",
        "e_jiangdong",
        "e_jiangxi",
        "e_kuizhou",
        "e_liangzhe",
        "e_lingnan_circuit",
        "e_lingxi",
        "e_qianzhong",
        "e_qingxu",
        "e_shannan",
        "e_viet",
        "e_xia",
        "e_xichuan",
        "e_xingyuan",
        "e_youji",
        "e_baekje",
        "e_goguryeo",
        "e_silla",
        "e_azuma",
        "e_tsukushi",
        "e_yamato",
        "e_champa",
        "e_chenla",
        "e_funan",
        "e_kabisay-an",
        "e_liuqiu",
        "e_lusung",
        "e_maluku",
        "e_ruucuu",
        "e_sulawesi",
        "e_tanjungnagara",
        "e_hujung_medini",
        "e_malayadvipa",
        "e_yavakadvipa",
        "e_arakan",
        "e_dvaravati",
        "e_pagan",
        "e_amdo",
        "e_guge",
        "e_gyalrong",
        "e_kham",
        "e_lhomon",
        "e_maryul",
        "e_tsang",
        "e_u",
    ),
    "india": (
        "e_bengal",
        "e_bihar",
        "e_gondwana",
        "e_jaintia",
        "e_kamarupa",
        "e_manipur",
        "e_orissa",
        "e_andhra",
        "e_kanara",
        "e_karnata",
        "e_lanka",
        "e_maharastra",
        "e_maldives",
        "e_tamilakam",
        "e_telingana",
        "e_delhi",
        "e_gujarat",
        "e_himalaya",
        "e_kashmir",
        "e_kosala",
        "e_malwa",
        "e_punjab",
        "e_rajputana",
        "e_sindh",
    ),
    "africa": (
        "e_abyssinia",
        "e_adal",
        "e_blemmyia",
        "e_damot",
        "e_nubia",
        "e_ajuraan",
        "e_bale",
        "e_zanj",
        "e_akan",
        "e_borgu",
        "e_guinea",
        "e_gur",
        "e_igbo-benue",
        "e_kong",
        "e_yorubaland",
        "e_darfur",
        "e_hausaland",
        "e_kanem",
        "e_sao",
        "e_ghana",
        "e_gurma",
        "e_jenne",
        "e_kaabu",
        "e_mali",
        "e_songhay",
        "e_takrur",
    ),
}

BASELINE_H_REGION_MAP: dict[str, str] = {
    k: mr for mr, keys in BASELINE_H_BY_REGION.items() for k in keys
}
BASELINE_E_REGION_MAP: dict[str, str] = {
    k: mr for mr, keys in BASELINE_E_BY_REGION.items() for k in keys
}
BASELINE_TITULAR_H_KEYS: frozenset[str] = TITULAR_SUPER_HEGEMONIES | frozenset(
    CHINA_DIVISION_TITULAR_H_KEYS
)

ALLOWED_DISPOSITIONS: frozenset[str] = frozenset(
    {
        "locked_hegemony",
        "titularized",
        "retired",
        "merged",
        "split",
        "renamed",
        "reparented",
        "retained",
    }
)
ALLOWED_ORIGINS: frozenset[str] = frozenset(
    {
        "baseline_retained",
        "baseline_modified",
        "split_from_baseline",
        "newly_composed",
        "locked_hegemony",
    }
)

EXPECTED_LANDABLE_PROVINCES = 24709
MIN_H_COLOR_DISTANCE = 36.0

_TARR_FORBIDDEN_TEXT_RE = re.compile(
    r"(?:Kestenholz|cn_tarr_|x_script_|Magistrat\s+van\b)", re.IGNORECASE
)
_TARR_CIRCUMFLEX_RE = re.compile(r"[âêîôûÂÊÎÔÛ]")
_TARR_NON_FRENCH_PHONOLOGY_RE = re.compile(
    r"^(?:dem|van)\s+|(?:burch|berch|gouwe|ouwe|vort|warde)\b|-in-dem-|-an-der-|"
    r"(?:Schalouwen|Heidemarch|Nortmarch|Virdelant|Sommerlant|Osnabrücke|Brücke)|"
    r"\b(?:Wasse|Nanumbe|Daboje|Igane|Jagbe|Igale|Idschou|Kjadje|Bautschi|Titschitt|Dakadschalan)\b",
    re.IGNORECASE,
)
_CULTURAL_NAME_VAL_RE = re.compile(r"^[A-Za-z0-9_-]+$")


# ---------------------------------------------------------------------------
# Shared loaders
# ---------------------------------------------------------------------------


def _load_provenance_index() -> tuple[
    dict[str, tuple[str, str, dict[str, Any]]],
    dict[str, str],
    list[tuple[str, str, str]],
]:
    """Load all provenance titles (excluding region_manifest.json)."""
    prov_dir = get_paths().provenance_dir
    titles: dict[str, tuple[str, str, dict[str, Any]]] = {}
    file_statuses: dict[str, str] = {}
    duplicates: list[tuple[str, str, str]] = []

    for json_path in sorted(prov_dir.rglob("*.json")):
        if json_path.name == "region_manifest.json":
            continue
        rel = str(json_path.relative_to(prov_dir))
        doc = json.loads(json_path.read_text(encoding="utf-8"))
        mr = str(doc.get("macro_region") or "")
        file_statuses[rel] = str(doc.get("status") or "")
        for tkey, tobj in (doc.get("titles") or {}).items():
            if tkey in titles:
                duplicates.append((tkey, titles[tkey][1], rel))
            else:
                titles[tkey] = (mr, rel, tobj)

    return titles, file_statuses, duplicates


def _count_descendants(
    titles: dict[str, tuple[str, str, dict[str, Any]]], root_key: str
) -> dict[str, int]:
    counts = {"k": 0, "d": 0, "c": 0}
    stack = list(titles[root_key][2].get("children") or [])
    seen: set[str] = set()
    while stack:
        cur = stack.pop()
        if cur in seen or cur not in titles:
            continue
        seen.add(cur)
        cobj = titles[cur][2]
        tier = cobj.get("tier")
        if tier in counts:
            counts[tier] += 1
        stack.extend(cobj.get("children") or [])
    return counts


# ---------------------------------------------------------------------------
# 1. Compiled Audit Deliverables (SPEC.md §4.1)
# ---------------------------------------------------------------------------


def test_global_audit_json_and_md_conform_to_spec() -> None:
    paths = get_paths()
    audit_json_path = paths.reports_dir / "global_867_h_e_audit.json"
    audit_md_path = paths.reports_dir / "global_867_h_e_audit.md"

    assert audit_json_path.is_file(), f"Missing {audit_json_path}"
    assert audit_md_path.is_file(), f"Missing {audit_md_path}"

    audit = json.loads(audit_json_path.read_text(encoding="utf-8"))
    audit_md = audit_md_path.read_text(encoding="utf-8")
    assert audit_md.strip(), "global_867_h_e_audit.md must be non-empty"

    assert audit.get("schema_version") == "1.0"
    assert audit.get("start_date") == "867-01-01"

    # Baseline snapshot invariants (exact 49 h_ + 226 e_, 24,709 c_)
    bsnap = audit.get("baseline_snapshot") or {}
    assert bsnap.get("source") == "patches/macro_h_e_skeleton.json"
    assert bsnap.get("total_h") == 49
    assert bsnap.get("total_e") == 226
    assert bsnap.get("orphan_e") == 0
    assert bsnap.get("landable_provinces_total") == EXPECTED_LANDABLE_PROVINCES

    # Revised titles and provenance 1:1 matching
    prov_titles, file_statuses, duplicates = _load_provenance_index()
    assert duplicates == [], f"Duplicate title keys in data/provenance/: {duplicates}"
    assert all(
        st in ("reviewed", "verified") for st in file_statuses.values()
    ), f"Unexpected provenance file statuses: {set(file_statuses.values())}"

    prov_he = {
        k: v for k, v in prov_titles.items() if v[2].get("tier") in ("h", "e")
    }
    prov_c = {k: v for k, v in prov_titles.items() if v[2].get("tier") == "c"}
    assert len(prov_c) == EXPECTED_LANDABLE_PROVINCES

    revised_list = audit.get("revised_titles")
    assert isinstance(revised_list, list) and len(revised_list) == len(prov_he)
    revised_by_key: dict[str, dict[str, Any]] = {}
    for entry in revised_list:
        rkey = entry.get("key")
        assert isinstance(rkey, str) and rkey not in revised_by_key, f"Duplicate revised key {rkey!r}"
        revised_by_key[rkey] = entry

    assert set(revised_by_key.keys()) == set(prov_he.keys())

    # Validate every revised_titles entry against data/provenance/
    for rkey, entry in revised_by_key.items():
        mr, rel, pobj = prov_he[rkey]
        tier = pobj["tier"]
        assert entry.get("tier") == tier
        assert rkey.startswith(f"{tier}_")
        assert entry.get("macro_region") == mr
        assert mr in MACRO_REGIONS
        assert entry.get("file") == rel
        assert entry.get("parent") == pobj.get("parent")
        assert entry.get("capital") == pobj.get("capital")
        assert entry.get("english_name") == pobj.get("english_name")
        assert entry.get("is_titular") is pobj.get("is_titular")
        assert entry.get("is_true_hegemony") is pobj.get("is_true_hegemony")
        assert entry.get("origin") in ALLOWED_ORIGINS, f"Invalid origin on {rkey}: {entry.get('origin')!r}"

        derived = entry.get("derived_from_baseline")
        assert isinstance(derived, list) and len(derived) >= 1, f"{rkey} missing derived_from_baseline"
        assert all(isinstance(d, str) and d.strip() for d in derived)

        rationale = entry.get("rationale_867")
        assert isinstance(rationale, str) and rationale.strip(), f"{rkey} missing rationale_867"

        expected_counts = _count_descendants(prov_titles, rkey)
        assert entry.get("counts") == expected_counts, f"Count mismatch on {rkey}"

        if tier == "h":
            assert entry.get("e_children") == pobj.get("children")
            assert entry.get("k_children") == []
        else:
            if entry.get("is_titular"):
                assert entry.get("k_children") == []
                assert entry.get("parent") is None or entry["parent"] in revised_by_key
            else:
                assert entry.get("k_children") == pobj.get("children")
                assert isinstance(entry.get("parent"), str) and entry["parent"] in revised_by_key
            assert entry.get("e_children") == []

        assert rkey in audit_md, f"Revised key {rkey!r} missing from global_867_h_e_audit.md"

    # Baseline 275-title accounting
    baseline_list = audit.get("baseline_titles")
    assert isinstance(baseline_list, list) and len(baseline_list) == 275

    seen_baseline: dict[str, dict[str, Any]] = {}
    disp_h_counts: Counter[str] = Counter()
    disp_e_counts: Counter[str] = Counter()

    for bentry in baseline_list:
        bkey = bentry.get("baseline_key")
        assert isinstance(bkey, str) and bkey not in seen_baseline, f"Duplicate baseline_key {bkey!r}"
        seen_baseline[bkey] = bentry

        tier = bentry.get("tier")
        assert tier in ("h", "e") and bkey.startswith(f"{tier}_")

        bmr = bentry.get("baseline_macro_region")
        if tier == "h":
            assert bkey in BASELINE_H_REGION_MAP, f"Unexpected baseline h_ {bkey!r}"
            assert bmr == BASELINE_H_REGION_MAP[bkey]
            assert bentry.get("baseline_parent") is None
        else:
            assert bkey in BASELINE_E_REGION_MAP, f"Unexpected baseline e_ {bkey!r}"
            assert bmr == BASELINE_E_REGION_MAP[bkey]
            bparent = bentry.get("baseline_parent")
            assert isinstance(bparent, str) and bparent in BASELINE_H_REGION_MAP

        bname = bentry.get("baseline_english_name")
        assert isinstance(bname, str) and bname.strip()

        disp = bentry.get("disposition")
        assert disp in ALLOWED_DISPOSITIONS, f"Invalid disposition on {bkey}: {disp!r}"
        if tier == "h":
            disp_h_counts[disp] += 1
        else:
            disp_e_counts[disp] += 1

        targets = bentry.get("target_keys")
        assert isinstance(targets, list)
        is_baseline_titular = bkey in BASELINE_TITULAR_H_KEYS
        if disp in ("retired", "merged") and not is_baseline_titular:
            assert len(targets) >= 1, f"Landed {disp} baseline {bkey} must have non-empty target_keys"
        else:
            assert len(targets) >= 1, f"Baseline {bkey} ({disp}) must have non-empty target_keys"

        for tk in targets:
            assert tk in revised_by_key, f"Target key {tk!r} from {bkey} missing from revised_titles"
            if disp == "titularized":
                assert revised_by_key[tk]["tier"] == "h"
                assert revised_by_key[tk]["is_titular"] is True

        tmrs = bentry.get("target_macro_regions")
        assert isinstance(tmrs, list) and len(tmrs) >= 1
        assert all(m in MACRO_REGIONS for m in tmrs)
        expected_tmrs = {revised_by_key[tk]["macro_region"] for tk in targets}
        assert set(tmrs) == expected_tmrs, f"target_macro_regions mismatch on {bkey}"

        k_adj = bentry.get("k_boundary_adjustments")
        assert isinstance(k_adj, list) and all(isinstance(x, str) for x in k_adj)

        rationale = bentry.get("rationale_867")
        assert isinstance(rationale, str) and rationale.strip(), f"{bkey} missing rationale_867"

        sources = bentry.get("sources")
        assert isinstance(sources, list) and len(sources) >= 1
        assert all(isinstance(s, str) and s.strip() for s in sources)

        assert bkey in audit_md, f"Baseline key {bkey!r} missing from global_867_h_e_audit.md"

    assert {k for k, v in seen_baseline.items() if v["tier"] == "h"} == set(BASELINE_H_REGION_MAP)
    assert {k for k, v in seen_baseline.items() if v["tier"] == "e"} == set(BASELINE_E_REGION_MAP)

    # Post-audit summary checks
    summary = audit.get("post_audit_summary") or {}
    revised_h = [r for r in revised_list if r["tier"] == "h"]
    revised_e = [r for r in revised_list if r["tier"] == "e"]
    assert summary.get("total_h") == len(revised_h)
    assert summary.get("total_e") == len(revised_e)
    assert summary.get("orphan_e") == 0
    assert summary.get("titular_h") == sum(1 for r in revised_h if r["is_titular"])
    assert summary.get("true_hegemonies") == sum(1 for r in revised_h if r["is_true_hegemony"]) == 7
    assert summary.get("landable_provinces_total") == EXPECTED_LANDABLE_PROVINCES
    assert summary.get("dispositions_h") == dict(disp_h_counts)
    assert sum((summary.get("dispositions_h") or {}).values()) == 49
    assert summary.get("dispositions_e") == dict(disp_e_counts)
    assert sum((summary.get("dispositions_e") or {}).values()) == 226

    # Province conservation across non-titular h_ and e_
    assert sum(r["counts"]["c"] for r in revised_h if not r["is_titular"]) == EXPECTED_LANDABLE_PROVINCES
    assert sum(r["counts"]["c"] for r in revised_e) == EXPECTED_LANDABLE_PROVINCES


# ---------------------------------------------------------------------------
# 2. R3 Locked-In Hegemony Rules & R1/R2 Provenance Invariants
# ---------------------------------------------------------------------------


def test_r3_locked_hegemony_and_no_orphan_e_in_provenance() -> None:
    prov_titles, _, _ = _load_provenance_index()

    # 6 titular super-hegemonies
    for hkey in sorted(TITULAR_SUPER_HEGEMONIES):
        assert hkey in prov_titles, f"Missing titular super-hegemony {hkey}"
        obj = prov_titles[hkey][2]
        assert obj["tier"] == "h"
        assert obj["is_true_hegemony"] is True
        assert obj["is_titular"] is True
        assert obj["parent"] is None
        assert obj["capital"] is None
        assert obj["children"] == []

    # De jure flattened h_china
    assert "h_china" in prov_titles
    china = prov_titles["h_china"][2]
    assert china["tier"] == "h"
    assert china["is_true_hegemony"] is True
    assert china["is_titular"] is False
    assert china["parent"] is None
    assert isinstance(china["capital"], str) and china["capital"].startswith("c_")
    assert china["children"] and all(ch.startswith("e_") for ch in china["children"])

    # Former 5 Chinese intermediate e_ removed; 5 Division titular h_ preserved
    for old_e in CHINA_DIVISION_OLD_E_KEYS:
        assert old_e not in prov_titles, f"Forbidden intermediate Chinese title {old_e} present"

    for div_h in CHINA_DIVISION_TITULAR_H_KEYS:
        assert div_h in prov_titles, f"Missing Chinese division titular title {div_h}"
        dobj = prov_titles[div_h][2]
        assert dobj["tier"] == "h"
        assert dobj["is_titular"] is True
        assert dobj["is_true_hegemony"] is False
        assert dobj["parent"] is None
        assert dobj["capital"] is None
        assert dobj["children"] == []

    # All other h_ must have is_true_hegemony=False; all e_ non-titular under h_
    orphan_e: list[str] = []
    for tkey, (_, _, obj) in prov_titles.items():
        tier = obj["tier"]
        if tier == "h":
            if tkey not in TRUE_HEGEMONIES:
                assert obj["is_true_hegemony"] is False, f"{tkey} must not have is_true_hegemony=True"
        elif tier == "e":
            assert obj["is_true_hegemony"] is False
            if obj["is_titular"]:
                assert obj["children"] == [], f"Titular e_ title {tkey} must have empty children"
                continue
            parent = obj.get("parent")
            if (
                not isinstance(parent, str)
                or parent not in prov_titles
                or prov_titles[parent][2].get("tier") != "h"
                or prov_titles[parent][2].get("is_titular") is not False
                or tkey not in (prov_titles[parent][2].get("children") or [])
            ):
                orphan_e.append(tkey)
            assert obj.get("children") and all(ch.startswith("k_") for ch in obj["children"])

    assert orphan_e == [], f"Orphan e_ titles found: {orphan_e}"


def test_r1_provenance_metadata_and_cultural_names_hygiene() -> None:
    prov_titles, _, _ = _load_provenance_index()

    for tkey, (_, rel, obj) in prov_titles.items():
        if obj.get("tier") not in ("h", "e"):
            continue
        bo = obj.get("based_on") or {}
        assert bo.get("historical_type") in HISTORICAL_TYPES, f"{tkey} ({rel}) bad historical_type"
        assert isinstance(bo.get("historical_entity"), str) and bo["historical_entity"].strip()
        assert isinstance(bo.get("sources"), list) and len(bo["sources"]) >= 1
        assert isinstance(bo.get("notes"), str) and bo["notes"].strip()

        cn = obj.get("cultural_names")
        assert isinstance(cn, dict), f"{tkey} cultural_names must be a dict"
        for nl, val in cn.items():
            assert isinstance(nl, str) and nl.startswith("name_list_"), f"{tkey} bad name_list {nl!r}"
            assert isinstance(val, str) and _CULTURAL_NAME_VAL_RE.fullmatch(val), (
                f"{tkey} cultural_names value must be a loc/title key, got {val!r}"
            )


# ---------------------------------------------------------------------------
# 3. R4 Tarraconian / Kestenholz Exclusion
# ---------------------------------------------------------------------------


def test_r4_tarraconian_and_kestenholz_exclusion() -> None:
    paths = get_paths()

    text_targets = [
        paths.workspace_root / "patches" / "macro_h_e_skeleton.json",
        paths.workspace_root / "patches" / "macro_h_e_skeleton.md",
        paths.reports_dir / "global_867_h_e_audit.json",
        paths.reports_dir / "global_867_h_e_audit.md",
    ]
    for path in text_targets:
        assert path.is_file(), f"Missing R4 scan target {path}"
        content = path.read_text(encoding="utf-8")
        match = _TARR_FORBIDDEN_TEXT_RE.search(content)
        assert match is None, f"Disallowed Tarraconian/Kestenholz marker {match.group(0)!r} in {path}"

    for pjson in sorted(paths.provenance_dir.rglob("*.json")):
        if pjson.name == "region_manifest.json":
            continue
        raw = pjson.read_text(encoding="utf-8")
        match = _TARR_FORBIDDEN_TEXT_RE.search(raw)
        assert match is None, f"Disallowed Tarraconian/Kestenholz marker {match.group(0)!r} in {pjson}"

        doc = json.loads(raw)
        for tkey, obj in (doc.get("titles") or {}).items():
            tier = obj.get("tier")
            en = str(obj.get("english_name") or "")
            if tier in ("h", "e"):
                assert not _TARR_NON_FRENCH_PHONOLOGY_RE.search(en), (
                    f"Tarraconian phonology leaked into {tkey} english_name={en!r}"
                )
            elif tier == "c":
                hist = obj.get("historicity_867") or {}
                rep = hist.get("replacement_applied")
                if isinstance(rep, str):
                    assert not _TARR_CIRCUMFLEX_RE.search(rep)
                    assert not TARRACONIAN_PHONOLOGY_RE.search(rep.strip())
                for pn in hist.get("pre_867_historical_names") or []:
                    if isinstance(pn, str):
                        assert not _TARR_CIRCUMFLEX_RE.search(pn)
                        assert not TARRACONIAN_PHONOLOGY_RE.search(pn.strip())

    # Skeleton English names must also be free of Tarraconian chancellery markers
    skeleton = json.loads(
        (paths.workspace_root / "patches" / "macro_h_e_skeleton.json").read_text(encoding="utf-8")
    )
    for hlist in (skeleton.get("macro_regions") or {}).values():
        for h in hlist:
            assert not _TARR_NON_FRENCH_PHONOLOGY_RE.search(str(h.get("english_name") or ""))
            for e in h.get("kingdoms") or []:
                assert not _TARR_NON_FRENCH_PHONOLOGY_RE.search(str(e.get("english_name") or ""))


# ---------------------------------------------------------------------------
# 4. Macro Skeleton Sync & Distinct h_ Colors
# ---------------------------------------------------------------------------


def test_macro_skeleton_matches_provenance_and_h_colors_distinct() -> None:
    paths = get_paths()
    skel_json_path = paths.workspace_root / "patches" / "macro_h_e_skeleton.json"
    skel_md_path = paths.workspace_root / "patches" / "macro_h_e_skeleton.md"

    assert skel_json_path.is_file()
    assert skel_md_path.is_file()

    skel = json.loads(skel_json_path.read_text(encoding="utf-8"))
    skel_md = skel_md_path.read_text(encoding="utf-8")

    prov_titles, _, _ = _load_provenance_index()
    prov_h = {k: v for k, v in prov_titles.items() if v[2].get("tier") == "h"}
    prov_e = {k: v for k, v in prov_titles.items() if v[2].get("tier") == "e"}

    summary = skel.get("summary") or {}
    assert summary.get("total_h") == len(prov_h)
    assert summary.get("total_e") == len(prov_e)
    assert summary.get("orphan_e") == 0
    assert skel.get("orphan_e_titles") == []

    skel_h_keys: set[str] = set()
    skel_e_keys: set[str] = set()
    for mr, hlist in (skel.get("macro_regions") or {}).items():
        assert mr in MACRO_REGIONS
        for h in hlist:
            hk = h["key"]
            skel_h_keys.add(hk)
            assert hk in prov_h
            pmr, pre_rel, pobj = prov_h[hk]
            assert pmr == mr
            assert h["file"] == pre_rel
            assert h["is_titular"] is pobj["is_titular"]
            assert h["is_true_hegemony"] is pobj["is_true_hegemony"]
            assert f"`{hk}`" in skel_md

            for e in h.get("kingdoms") or []:
                ek = e["key"]
                skel_e_keys.add(ek)
                assert ek in prov_e
                assert prov_e[ek][2].get("parent") == hk
                assert e["is_titular"] is bool(prov_e[ek][2].get("is_titular", False))
                assert e["k_children"] == prov_e[ek][2].get("children")
                assert f"`{ek}`" in skel_md

    for te in skel.get("titular_e_titles") or []:
        ek = te["key"]
        skel_e_keys.add(ek)
        assert ek in prov_e
        assert te["is_titular"] is True
        assert te["k_children"] == []

    assert skel_h_keys == set(prov_h.keys())
    assert skel_e_keys == set(prov_e.keys())
    assert f"- **Total `h_` (Empires / Hegemonies):** {len(prov_h)}" in skel_md
    assert f"- **Total `e_` (Shifted Kingdoms):** {len(prov_e)}" in skel_md
    assert "- **Orphan / Titular `e_` (no parent `h_`):** 0" in skel_md

    # No placeholder colors on h_/e_, and pairwise Euclidean RGB distance >= 36 across all h_
    h_colors: list[tuple[str, list[int]]] = []
    for hk in sorted(prov_h):
        color = prov_h[hk][2]["color"]
        assert tuple(color) not in PLACEHOLDER_COLORS, f"{hk} uses placeholder color {color}"
        h_colors.append((hk, color))

    for ek in sorted(prov_e):
        color = prov_e[ek][2]["color"]
        assert tuple(color) not in PLACEHOLDER_COLORS, f"{ek} uses placeholder color {color}"

    close_pairs: list[tuple[str, str, float]] = []
    for i in range(len(h_colors)):
        k1, c1 = h_colors[i]
        for j in range(i + 1, len(h_colors)):
            k2, c2 = h_colors[j]
            dist = math.dist(c1, c2)
            if dist < MIN_H_COLOR_DISTANCE:
                close_pairs.append((k1, k2, round(dist, 2)))

    assert close_pairs == [], (
        f"h_ title pairs with Euclidean RGB distance < {MIN_H_COLOR_DISTANCE}: {close_pairs}"
    )
