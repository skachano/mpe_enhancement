"""Generate tier-shifted defines, modifiers, and Vanilla + MPE flavorization (§4.7 & §4.8)."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.mod_generator.gen_landed_titles import (
    _UNSHIFTED_SPECIAL_K_TITLES,
    load_all_provenance,
)

DEFINES_TXT = """# MPE 867: Tier-Shifted Core Defines (§4.7)

NCharacterOpinion = {
\tMAX_DUCHIES_BEFORE_PENALTY = 99
\tTOO_MANY_DUCHIES_OPINION = 0
}

NRoyalCourt = {
\tMIN_ROYAL_COURT_TIER = "empire"
}

NTitle = {
\tDRIFT_PROGRESS_LIMIT = 960
\tCREATE_TITLE_PRESTIGE_GAIN = { 0 0 0 150 300 400 500 }
\tUSURP_TITLE_PRESTIGE_GAIN = { 0 0 0 150 300 400 500 }
\tCREATE_TITLE_LEGITIMACY_GAIN = { 0 0 0 15 25 50 75 }
\tDESTROY_TITLE_LEGITIMACY_LOSS = { 0 0 0 15 25 50 75 }
}

NDynasty = {
\tMONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER = { 0 0.05 0.125 0.25 0.5 1 2 }
\tMONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER_SPOUSE = { 0 0.04 0.1 0.2 0.4 0.8 1.6 }
\tHEAD_MONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER = { 0 0.01 0.01 0.02 0.03 0.04 0.05 }
}

NHouse = {
\tHEAD_MONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER = { 0 0.01 0.02 0.04 0.06 0.08 0.1 }
}

NImprisonment = {
\tRANSOM_COST_BY_TIER = { 10 10 25 50 100 200 500 }
}

NWar = {
\tOCCUPATION_SCORE_PER_BARONY_SCALE = 0.012
}

NSiege = {
\tBASE_DEFENDER_MORALE = 15
\tDEFENDER_MORALE_PER_FORT_LEVEL = 60
\tBASE_DAILY_MORALE_LOSS = 2.5
}
"""

MODIFIERS_TXT = """# MPE 867: Tier-Shifted Basic Tier Modifiers (§4.7 Balanced Historical)

baron_modifier = {
\tdomain_limit = 1
\tmonthly_treasury_from_liege_mult = -0.6
}

count_modifier = {
\tdomain_limit = 3
\tknight_limit = 1
\taccolades = -2
\ttax_slot_add = 1
\tai_war_chance = -0.9
\tmonthly_treasury_from_liege_mult = -0.4
}

duke_modifier = {
\tdomain_limit = 6
\tknight_limit = 2
\tvassal_limit = 15
\taccolades = -2
\ttax_slot_add = 1
\tmercenary_hire_cost_mult = 0.05
\tenemy_scheme_secrecy_add = -5
\tmonthly_treasury_from_liege_mult = -0.3
}

king_modifier = {
\tdomain_limit = 9
\tknight_limit = 3
\tvassal_limit = 30
\taccolades = 0
\ttax_slot_add = 2
\tmercenary_hire_cost_mult = 0.15
\tmercenary_hire_limit = 1
\tenemy_scheme_secrecy_add = -15
\tcounty_fertility_growth_mult = 0.2
\tmonthly_merit_mult = 0.35
\tmonthly_treasury_from_liege_mult = -0.15
}

emperor_modifier = {
\tdomain_limit = 12
\tknight_limit = 4
\tvassal_limit = 50
\tai_amenity_target_baseline = 0.3
\taccolades = 1
\ttax_slot_add = 2
\tmercenary_hire_cost_mult = 0.35
\tmercenary_hire_limit = 2
\tenemy_scheme_secrecy_add = -25
\tcounty_fertility_growth_mult = 0.4
\tmonthly_merit_mult = 0.75
}

hegemon_modifier = {
\tdomain_limit = 15
\tknight_limit = 6
\tvassal_limit = 75
\tai_amenity_target_baseline = 0.4
\taccolades = 2
\ttax_slot_add = 3
\tmercenary_hire_cost_mult = 0.6
\tmercenary_hire_limit = 3
\tenemy_scheme_secrecy_add = -35
\tcounty_fertility_growth_mult = 0.6
}

held_barony_modifier = {
\tmonthly_prestige = 0.01
}
held_county_modifier = {
\tmonthly_prestige = 0.02
\tcounty_fertility_growth_mult = 0.1
}
held_duchy_modifier = {
\tmonthly_prestige = 0.05
}
held_kingdom_modifier = {
\tmonthly_prestige = 0.2
}
held_empire_modifier = {
\tmonthly_prestige = 0.8
}
held_hegemony_modifier = {
\tmonthly_prestige = 1.6
}

mpe867_papal_tithe_modifier = {
\ticon = stewardship_positive
\tmonthly_income = 20
}

mpe867_patriarch_tithe_modifier = {
\ticon = stewardship_positive
\tmonthly_income = 5
}

mpe867_hof_tithe_modifier = {
\ticon = stewardship_positive
\tmonthly_income = 3
}
"""

CORE_FLAVORIZATION_TXT = """# MPE 867: Baseline +1 Tier-Shifted Flavorization (§2.1 & §4.8)

mpe867_baron_male = {
\ttype = character
\tgender = male
\tspecial = holder
\ttier = county
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_baron_female = {
\ttype = character
\tgender = female
\tspecial = holder
\ttier = county
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_count_male = {
\ttype = character
\tgender = male
\tspecial = holder
\ttier = duchy
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_count_female = {
\ttype = character
\tgender = female
\tspecial = holder
\ttier = duchy
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_duke_male = {
\ttype = character
\tgender = male
\tspecial = holder
\ttier = kingdom
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_duke_female = {
\ttype = character
\tgender = female
\tspecial = holder
\ttier = kingdom
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_king_male = {
\ttype = character
\tgender = male
\tspecial = holder
\ttier = empire
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_king_female = {
\ttype = character
\tgender = female
\tspecial = holder
\ttier = empire
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_emperor_male = {
\ttype = character
\tgender = male
\tspecial = holder
\ttier = hegemony
\tpriority = 12
\tgovernments = { feudal_government }
}

mpe867_emperor_female = {
\ttype = character
\tgender = female
\tspecial = holder
\ttier = hegemony
\tpriority = 12
\tgovernments = { feudal_government }
}

# Minimal barony-tier fallbacks (prevents landed_title_name_util.cpp:931 errors on b_* titles)
mpe867_barony_title_fallback = {
\ttype = title
\ttier = barony
\tpriority = 4
\tflavourization_rules = {
\t\ttop_liege = no
\t\tignore_top_liege_government = yes
\t}
}

mpe867_barony_title_top_fallback = {
\ttype = title
\ttier = barony
\tpriority = 3
\tflavourization_rules = {
\t\tignore_top_liege_government = yes
\t}
}

mpe867_barony_holder_fallback = {
\ttype = character
\tspecial = holder
\ttier = barony
\tpriority = 4
\tflavourization_rules = {
\t\ttop_liege = no
\t\tignore_top_liege_government = yes
\t}
}
"""

FLAVOR_LOC_YML = """l_english:
 mpe867_baron_male:0 "Baron"
 mpe867_baron_female:0 "Baroness"
 mpe867_count_male:0 "Count"
 mpe867_count_female:0 "Countess"
 mpe867_duke_male:0 "Duke"
 mpe867_duke_female:0 "Duchess"
 mpe867_king_male:0 "King"
 mpe867_king_female:0 "Queen"
 mpe867_emperor_male:0 "Emperor"
 mpe867_emperor_female:0 "Empress"
 mpe867_barony_title_fallback:0 "Barony"
 mpe867_barony_title_top_fallback:0 "Barony"
 mpe867_barony_holder_fallback:0 "Baron"
"""

_TIER_SHIFT_MAP = {
    "barony": "county",
    "county": "duchy",
    "duchy": "kingdom",
    "kingdom": "empire",
    "empire": "hegemony",
}

_TIER_LINE_RE = re.compile(r"^(\s*tier\s*=\s*)(barony|county|duchy|kingdom|empire)(\b.*)$")
_TITLE_REF_RE = re.compile(r"\b([ekdc])_([a-z0-9_-]+)\b")


_HOLDING_LINE_RE = re.compile(r"^\s*holding\s*=")
_TITLES_BLOCK_RE = re.compile(r"(titles|de_jure_liege)\s*=\s*\{([^\}]*)\}", re.S)
_FLAV_TITLE_KEY_RE = re.compile(r"\b([hekdcb]_[A-Za-z0-9_-]+)\b")
_GERMAN_DUCHY_BLOCK_RE = re.compile(r"^\s*king_german_(?:duke|duke_female|duchy)\s*=")


def shift_flavorization_text(
    text: str,
    key_mapper: Callable[[str], str | None] | None = None,
) -> str:
    """Shift `tier = <x>` directives up +1 tier, drop `holding = ...` on shifted county-tier blocks,
    and optionally shift `titles = { ... }` landed title keys."""
    out_lines: list[str] = []
    # Process top-level blocks so we know whether a block's shifted tier is `county`
    lines = text.splitlines()
    depth = 0
    buf: list[str] = []

    def _flush(blk: list[str]) -> list[str]:
        shifted_blk: list[str] = []
        is_shifted_county = False
        for ln in blk:
            m = _TIER_LINE_RE.match(ln)
            if m:
                shifted = _TIER_SHIFT_MAP[m.group(2)]
                if shifted == "county":
                    is_shifted_county = True
                shifted_blk.append(f"{m.group(1)}{shifted}{m.group(3)}")
            else:
                shifted_blk.append(ln)
        if is_shifted_county:
            shifted_blk = [ln for ln in shifted_blk if not _HOLDING_LINE_RE.match(ln)]

        if key_mapper is not None:
            joined = "\n".join(shifted_blk)
            is_german_duchy_blk = bool(shifted_blk and _GERMAN_DUCHY_BLOCK_RE.match(shifted_blk[0]))
            if _TITLES_BLOCK_RE.search(joined):
                drop_block = False

                def _remap_titles_block(tm: re.Match[str]) -> str:
                    nonlocal drop_block
                    field_name = tm.group(1)
                    body = tm.group(2)
                    # Strip comments inside titles/de_jure_liege = { ... } before extracting keys
                    clean_body = "\n".join(l.split("#", 1)[0] for l in body.splitlines())
                    orig_keys = _FLAV_TITLE_KEY_RE.findall(clean_body)
                    if not orig_keys:
                        return tm.group(0)
                    mapped: list[str] = []
                    seen: set[str] = set()
                    for k in orig_keys:
                        nk = key_mapper(k)
                        if is_german_duchy_blk and nk == "e_alemania":
                            continue
                        if nk and nk not in seen:
                            seen.add(nk)
                            mapped.append(nk)
                    if not mapped:
                        drop_block = True
                        return f"{field_name} = {{}}"
                    return f"{field_name} = {{ " + " ".join(mapped) + " }"

                joined = _TITLES_BLOCK_RE.sub(_remap_titles_block, joined)
                if drop_block:
                    return []
                shifted_blk = joined.splitlines()

        return shifted_blk

    for line in lines:
        s = line.split("#", 1)[0]
        if depth == 0:
            if "{" in s:
                buf = [line]
                depth += s.count("{") - s.count("}")
                if depth <= 0:
                    out_lines.extend(_flush(buf))
                    buf = []
                    depth = 0
            else:
                out_lines.append(line)
        else:
            buf.append(line)
            depth += s.count("{") - s.count("}")
            if depth <= 0:
                out_lines.extend(_flush(buf))
                buf = []
                depth = 0
    if buf:
        out_lines.extend(_flush(buf))
    return "\n".join(out_lines) + "\n"


def build_flavor_title_mapper(
    provenance_dir: Path,
    mod_dir: Path,
    reports_dir: Path,
) -> Callable[[str], str | None]:
    """Build a landed-title key mapper for flavorization `titles = { ... }` blocks."""
    titles, _ = load_all_provenance(provenance_dir)
    mpe_to_shifted: dict[str, str] = {}
    for tkey, obj in titles.items():
        mt = obj.get("mpe_title")
        if isinstance(mt, str) and mt:
            if mt not in mpe_to_shifted or obj["tier"] in ("d", "k", "e", "h"):
                mpe_to_shifted[mt] = tkey
    titular_shift_map: dict[str, str] = {}
    titular_map_path = reports_dir / "titular_title_shift_map.json"
    if titular_map_path.is_file():
        titular_shift_map = json.loads(titular_map_path.read_text(encoding="utf-8"))

    valid_keys = set(titles.keys())
    unshifted_ndj: set[str] = set(_UNSHIFTED_SPECIAL_K_TITLES)
    lt_dir = mod_dir / "common" / "landed_titles"
    if lt_dir.is_dir():
        for fname in ("03_mpe867_non_de_jure_titles.txt", "07_pam_ecclesiastical_titles.txt", "02_china.txt"):
            fp = lt_dir / fname
            if fp.is_file():
                for km in re.finditer(r"^\s*([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{", fp.read_text(encoding="utf-8-sig", errors="replace"), re.M):
                    k = km.group(1)
                    valid_keys.add(k)
                    if fname == "03_mpe867_non_de_jure_titles.txt" and (k.startswith("d_") or k in _UNSHIFTED_SPECIAL_K_TITLES):
                        unshifted_ndj.add(k)

    shift_prefix = {"b": "c", "c": "d", "d": "k", "k": "e", "e": "h", "h": "h"}

    def _map_flav_title(k: str) -> str | None:
        if k in unshifted_ndj or k.startswith(("c_nf_", "c_merchant_", "c_patrician_", "d_cd_", "d_et_")):
            return k if k in valid_keys else None
        if k in titular_shift_map:
            mk = titular_shift_map[k]
            return mk if mk in valid_keys else None
        if k in mpe_to_shifted:
            mk = mpe_to_shifted[k]
            return mk if mk in valid_keys else None
        if len(k) > 2 and k[1] == "_" and k[0] in shift_prefix:
            cand = f"{shift_prefix[k[0]]}_{k[2:]}"
            if cand in valid_keys:
                return cand
        return k if k in valid_keys else None

    return _map_flav_title


def generate_defines_modifiers_and_flavor(mod_dir: Path | None = None) -> dict[str, Any]:
    paths = get_paths()
    out_dir = mod_dir or paths.mod_output_dir

    # 1. Defines
    defines_dir = out_dir / "common" / "defines"
    defines_dir.mkdir(parents=True, exist_ok=True)
    (defines_dir / "99_mpe867_defines.txt").write_text(DEFINES_TXT, encoding="utf-8-sig")

    # 2. Modifiers
    mod_mod_dir = out_dir / "common" / "modifiers"
    mod_mod_dir.mkdir(parents=True, exist_ok=True)
    (mod_mod_dir / "mpe867_modifiers.txt").write_text(MODIFIERS_TXT, encoding="utf-8-sig")

    # 3. Flavorization (shift vanilla CK3 + all 8 MPE files + core fallback)
    flav_dir = out_dir / "common" / "flavorization"
    flav_dir.mkdir(parents=True, exist_ok=True)
    for old in flav_dir.glob("*.txt"):
        old.unlink()

    _map_flav_title = build_flavor_title_mapper(paths.provenance_dir, out_dir, paths.reports_dir)

    shifted_files: list[str] = []
    source_flav_dirs: list[tuple[str, Path]] = []
    if paths.ck3_install_dir.is_dir() and (paths.ck3_install_dir / "game" / "common" / "flavorization").is_dir():
        source_flav_dirs.append(("vanilla", paths.ck3_install_dir / "game" / "common" / "flavorization"))
    source_flav_dirs.append(("mpe", paths.mpe_base_dir / "common" / "flavorization"))
    for src_tag, src_dir in source_flav_dirs:
        if not src_dir.is_dir():
            continue
        for p in sorted(src_dir.glob("*.txt")):
            raw = p.read_text(encoding="utf-8-sig", errors="replace")
            shifted = f"# MPE 867: +1 Tier-Shifted Flavorization (source: {src_tag}/{p.name})\n" + shift_flavorization_text(raw, key_mapper=_map_flav_title)
            (flav_dir / p.name).write_text(shifted, encoding="utf-8-sig")
            shifted_files.append(f"{src_tag}:{p.name}")

    (flav_dir / "99_mpe867_core_flavorization.txt").write_text(CORE_FLAVORIZATION_TXT, encoding="utf-8-sig")
    shifted_files.append("mpe867:99_mpe867_core_flavorization.txt")

    loc_dir = out_dir / "localization" / "english"
    loc_dir.mkdir(parents=True, exist_ok=True)
    (loc_dir / "mpe867_flavorization_l_english.yml").write_text(FLAVOR_LOC_YML, encoding="utf-8-sig")

    return {
        "defines_written": ["common/defines/99_mpe867_defines.txt"],
        "modifiers_written": ["common/modifiers/mpe867_modifiers.txt"],
        "flavorization_files_written": len(shifted_files),
        "flavorization_sources": shifted_files,
    }


if __name__ == "__main__":
    print(json.dumps(generate_defines_modifiers_and_flavor(), indent=2))
