"""Tier-shift Vanilla/MPE decisions, companion scripted effects, and holy site types.

1. Decisions & companion scripted_effects:
   - Remaps `title:<old>` references to shifted mpe867 de jure titles or shifted titular
     titles (e.g. `e_hre` -> `h_hre`, `k_austria` -> `e_austria`, `k_east_francia` -> `e_east_francia`).
   - Preserves unshifted religious head, rite, cardinal, ceremonial, and noble/merchant family keys.
   - Shifts `tier_duchy`/`tier_kingdom`/`tier_empire` and `tier = duchy`/`kingdom`/`empire` up +1.

2. Holy Sites (`common/religion/holy_site_types/00_holy_site_types.txt`):
   - If a holy site has `barony = b_<stem>` and `c_<stem>` exists in mpe867, sets
     `county = c_<stem>` so the barony is a valid de jure vassal of its county.
   - Otherwise maps `county = c_<old>` -> shifted `d_<old>`'s de jure capital `c_`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.mod_generator.gen_landed_titles import (
    _UNSHIFTED_SPECIAL_K_TITLES,
    load_all_provenance,
)

_TITLE_REF_RE = re.compile(r"\btitle:([hekdcb]_[A-Za-z0-9_-]+)\b")
_SHIFT_PREFIX = {"b": "c", "c": "d", "d": "k", "k": "e", "e": "h", "h": "h"}

# High-impact Vanilla/MPE gameplay scripts with unshifted `title:` references
_TARGET_EXTRA_SCRIPTS: list[tuple[str, str]] = [
    ("common/scripted_triggers", "10_tgp_japan_triggers.txt"),
    ("common/scripted_modifiers", "10_tgp_japan_modifiers.txt"),
    ("common/on_action", "game_start.txt"),
    ("events/religion_events", "great_holy_war_events.txt"),
    ("events/factions", "faction_demands.txt"),
    ("common/holy_orders", "00_christian_holy_orders.txt"),
    ("common/scripted_effects", "00_tributary_setup_effects.txt"),
    ("events/dlc/tgp", "tgp_silk_road_events.txt"),
    ("events/dlc/ep3", "ep3_emperor_yearly_3.txt"),
    ("events/dlc/tgp", "tgp_japan_yearly_events_ariana.txt"),
    ("common/scripted_effects", "07_frankokratia_scripted_effects.txt"),
    ("events/dlc/ep3", "ep3_frankokratia_events.txt"),
    ("common/scripted_triggers", "07_frankokratia_triggers.txt"),
    ("common/scripted_effects", "gdp_republic_effects.txt"),
]

_BARE_TITLE_KEY_RE = re.compile(r"\b([hekdcb]_[A-Za-z0-9_-]+)\b")

# Companion scripted_effect files invoked by major/regional decisions across Vanilla & MPE
_TARGET_SCRIPTED_EFFECT_FILES = [
    "00_major_decisions_scripted_effects.txt",
    "00_decisions_effects.txt",
    "00_mongol_invasion_effects.txt",
    "00_gdp_guelph_ghibelline_scripted_effects.txt",
    "MEP_england.txt",
    "MEP_danelaw_scripted_effects.txt",
    "MPE_empire_kingdoms.txt",
    "create_duchy_titles_scripted_effects.txt",
    "create_kingdom_titles_scripted_effects.txt",
]

# Tier replacements applied in descending order (empire -> hegemony first so nothing double-shifts)
_TIER_TOKEN_REPLACEMENTS = [
    (re.compile(r"\btier_empire\b"), "tier_hegemony"),
    (re.compile(r"\btier_kingdom\b"), "tier_empire"),
    (re.compile(r"\btier_duchy\b"), "tier_kingdom"),
    (re.compile(r"(\btier\s*=\s*)empire\b"), r"\1hegemony"),
    (re.compile(r"(\btier\s*=\s*)kingdom\b"), r"\1empire"),
    (re.compile(r"(\btier\s*=\s*)duchy\b"), r"\1kingdom"),
]

# Scale numeric sub_realm_size / realm_size thresholds in decisions for the 24,709-county map (~6x Vanilla)
_REALM_SIZE_SCALE = 6
_REALM_SIZE_NUM_RE = re.compile(r"\b((?:sub_)?realm_size\s*(?:>=|<=|>|<|=)\s*)(\d+)\b")

_REALM_SIZE_SCRIPT_VALUES_TXT = """# MPE 867: 6x Scaled Realm-Size Script Values for Baronies-as-Counties Map (24,709 counties)

minor_realm_size = 72
medium_realm_size = 144
massive_realm_size = 504
small_empire_size_value = 450
greatest_of_khans_target_counties = 600

mpo_greatest_of_khans_target_counties = {
\tvalue = 300
}
mpo_greatest_of_khans_target_counties_tributaries = {
\tvalue = 600
}
mpo_gok_world_conquest_target_counties = {
\tvalue = 9000
}
mpo_gok_world_conquest_target_counties_tributaries = {
\tvalue = 12000
}
"""


def _scale_realm_size_thresholds(text: str, scale: int = _REALM_SIZE_SCALE) -> tuple[str, int]:
    scaled = 0

    def _sub_num(m: re.Match[str]) -> str:
        nonlocal scaled
        val = int(m.group(2))
        if val <= 0:
            return m.group(0)
        scaled += 1
        return f"{m.group(1)}{val * scale}"

    out_lines: list[str] = []
    for raw in text.splitlines():
        code, sep, comment = raw.partition("#")
        new_code = _REALM_SIZE_NUM_RE.sub(_sub_num, code)
        out_lines.append(new_code + sep + comment)
    return "\n".join(out_lines) + "\n", scaled


def _is_unshifted_special_key(tkey: str, unshifted_set: set[str]) -> bool:
    if tkey in unshifted_set or tkey in _UNSHIFTED_SPECIAL_K_TITLES:
        return True
    if tkey.startswith(("c_nf_", "c_merchant_", "c_patrician_", "d_cd_", "d_et_")):
        return True
    return False


def _collect_all_valid_title_keys(titles: dict[str, dict[str, Any]], mod_dir: Path) -> set[str]:
    """Collect all valid landed title keys in mpe867 (de jure + restored non-de-jure + ecclesiastical)."""
    valid = set(titles.keys())
    lt_dir = mod_dir / "common" / "landed_titles"
    if lt_dir.is_dir():
        for fname in (
            "03_mpe867_non_de_jure_titles.txt",
            "07_pam_ecclesiastical_titles.txt",
            "02_china.txt",
        ):
            fp = lt_dir / fname
            if fp.is_file():
                txt = fp.read_text(encoding="utf-8-sig", errors="replace")
                for m in re.finditer(r"^\s*([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{", txt, re.M):
                    valid.add(m.group(1))
    return valid


def _map_bare_title_key(
    key: str,
    mpe_to_shifted: dict[str, str],
    titular_shift_map: dict[str, str],
    unshifted_set: set[str],
    valid_keys: set[str],
) -> str | None:
    if _is_unshifted_special_key(key, unshifted_set):
        return key if key in valid_keys else None
    if key in titular_shift_map:
        mapped = titular_shift_map[key]
        return mapped if mapped in valid_keys else None
    if key in mpe_to_shifted:
        mapped = mpe_to_shifted[key]
        return mapped if mapped in valid_keys else None
    if len(key) > 2 and key[1] == "_" and key[0] in _SHIFT_PREFIX:
        cand = f"{_SHIFT_PREFIX[key[0]]}_{key[2:]}"
        if cand in valid_keys:
            return cand
    if key in valid_keys:
        return key
    return None


def _split_top_level_blocks_generic(text: str) -> list[tuple[str | None, str]]:
    """Split text into (top_level_key_or_None, raw_block_text) chunks."""
    out: list[tuple[str | None, str]] = []
    lines = text.splitlines()
    depth = 0
    buf: list[str] = []
    cur_key: str | None = None
    header_re = re.compile(r"^\s*([A-Za-z0-9_-]+)\s*=\s*\{")
    for line in lines:
        code = line.split("#", 1)[0]
        if depth == 0:
            m = header_re.match(code)
            if m and "{" in code:
                cur_key = m.group(1)
                buf = [line]
                depth += code.count("{") - code.count("}")
                if depth <= 0:
                    out.append((cur_key, "\n".join(buf)))
                    buf = []
                    cur_key = None
                    depth = 0
            else:
                out.append((None, line))
        else:
            buf.append(line)
            depth += code.count("{") - code.count("}")
            if depth <= 0:
                out.append((cur_key, "\n".join(buf)))
                buf = []
                cur_key = None
                depth = 0
    if buf:
        out.append((cur_key, "\n".join(buf)))
    return out


def _collect_unshifted_ndj_keys(mod_dir: Path) -> set[str]:
    """Collect keys in restored non-de-jure title files that intentionally stayed unshifted (HoFs/etc.)."""
    keys: set[str] = set()
    ndj_path = mod_dir / "common" / "landed_titles" / "03_mpe867_non_de_jure_titles.txt"
    if ndj_path.is_file():
        txt = ndj_path.read_text(encoding="utf-8-sig", errors="replace")
        for m in re.finditer(r"^([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{", txt, re.M):
            k = m.group(1)
            # Only d_* and special k_* stayed unshifted; h_* and e_* in this file are shifted titulars
            if k.startswith("d_") or k in _UNSHIFTED_SPECIAL_K_TITLES:
                keys.add(k)
    return keys


def _rewrite_script_text(
    text: str,
    mpe_to_shifted: dict[str, str],
    titular_shift_map: dict[str, str],
    titles: dict[str, dict[str, Any]],
    unshifted_set: set[str],
    shift_tiers: bool = True,
) -> tuple[str, int]:
    """Rewrite `title:<key>` references and tier keywords in a Paradox script file."""
    replaced = 0

    def _sub_title(m: re.Match[str]) -> str:
        nonlocal replaced
        key = m.group(1)
        if _is_unshifted_special_key(key, unshifted_set):
            return m.group(0)
        if key in titular_shift_map:
            replaced += 1
            return f"title:{titular_shift_map[key]}"
        if key in mpe_to_shifted:
            replaced += 1
            return f"title:{mpe_to_shifted[key]}"
        if len(key) > 2 and key[1] == "_" and key[0] in _SHIFT_PREFIX:
            cand = f"{_SHIFT_PREFIX[key[0]]}_{key[2:]}"
            if cand in titles:
                replaced += 1
                return f"title:{cand}"
        return m.group(0)

    out_lines: list[str] = []
    for raw in text.splitlines():
        code, sep, comment = raw.partition("#")
        new_code = _TITLE_REF_RE.sub(_sub_title, code)
        if shift_tiers:
            for pat, repl in _TIER_TOKEN_REPLACEMENTS:
                new_code = pat.sub(repl, new_code)
        out_lines.append(new_code + sep + comment)
    return "\n".join(out_lines) + "\n", replaced


def _generate_shifted_holy_sites(
    paths: Any,
    out_dir: Path,
    mpe_to_shifted: dict[str, str],
    titles: dict[str, dict[str, Any]],
) -> dict[str, int]:
    """Tier-shift common/religion/holy_site_types/00_holy_site_types.txt."""
    src = paths.mpe_base_dir / "common" / "religion" / "holy_site_types" / "00_holy_site_types.txt"
    if not src.is_file() and paths.ck3_install_dir.is_dir():
        src = paths.ck3_install_dir / "game" / "common" / "religion" / "holy_site_types" / "00_holy_site_types.txt"
    if not src.is_file():
        return {"holy_sites_rewritten": 0, "holy_sites_unresolved": 0}

    text = src.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()

    # Walk top-level holy site blocks so we can inspect both `county = ...` and `barony = ...` together
    head_re = re.compile(r"^([A-Za-z0-9_-]+)\s*=\s*\{")
    county_re = re.compile(r"^(\s*county\s*=\s*)(c_[A-Za-z0-9_-]+)(.*)$")
    barony_re = re.compile(r"^(\s*barony\s*=\s*)(b_[A-Za-z0-9_-]+)(.*)$")

    out_lines: list[str] = []
    rewritten = 0
    unresolved = 0

    depth = 0
    cur_block: list[str] = []

    def _flush_block(blk_lines: list[str]) -> list[str]:
        nonlocal rewritten, unresolved
        barony_key: str | None = None
        county_key: str | None = None
        for ln in blk_lines:
            s = ln.split("#", 1)[0]
            bm = barony_re.match(s)
            if bm:
                barony_key = bm.group(2)
            cm = county_re.match(s)
            if cm:
                county_key = cm.group(2)

        if not county_key:
            return blk_lines

        new_county: str | None = None
        # 1) If barony = b_<stem> is specified, c_<stem> is its 1-barony county in mpe867
        if barony_key and barony_key.startswith("b_"):
            cand_c = f"c_{barony_key[2:]}"
            if cand_c in titles and titles[cand_c]["tier"] == "c":
                new_county = cand_c

        # 2) Otherwise resolve c_<old> -> shifted d_<old> -> its capital c_
        if not new_county:
            d_key = mpe_to_shifted.get(county_key)
            if not d_key and county_key.startswith("c_"):
                cand_d = f"d_{county_key[2:]}"
                if cand_d in titles:
                    d_key = cand_d
            if d_key and d_key in titles:
                cap = titles[d_key].get("capital")
                if isinstance(cap, str) and cap in titles:
                    new_county = cap

        # 3) Direct match if c_<old> itself exists as a c_ barony-county in mpe867
        if not new_county and county_key in titles and titles[county_key]["tier"] == "c":
            new_county = county_key

        if not new_county:
            unresolved += 1
            return blk_lines

        rewritten += 1
        updated: list[str] = []
        for ln in blk_lines:
            cm = county_re.match(ln)
            if cm:
                updated.append(f"{cm.group(1)}{new_county}{cm.group(3)}")
                continue
            bm = barony_re.match(ln)
            if bm:
                # Keep barony override ONLY if it matches the county's 1 barony
                expected_b = f"b_{new_county[2:]}"
                if bm.group(2) == expected_b:
                    updated.append(ln)
                else:
                    updated.append(f"\t# mpe867: barony override {bm.group(2)} superseded by county = {new_county}")
                continue
            updated.append(ln)
        return updated

    for raw in lines:
        s = raw.split("#", 1)[0].strip()
        if depth == 0:
            m = head_re.match(s)
            if m:
                cur_block = [raw]
                depth += s.count("{") - s.count("}")
                if depth <= 0:
                    out_lines.extend(_flush_block(cur_block))
                    cur_block = []
                    depth = 0
            else:
                out_lines.append(raw)
        else:
            cur_block.append(raw)
            depth += s.count("{") - s.count("}")
            if depth <= 0:
                out_lines.extend(_flush_block(cur_block))
                cur_block = []
                depth = 0

    out_hs = out_dir / "common" / "religion" / "holy_site_types"
    out_hs.mkdir(parents=True, exist_ok=True)
    (out_hs / "00_holy_site_types.txt").write_text("\n".join(out_lines) + "\n", encoding="utf-8-sig")
    return {"holy_sites_rewritten": rewritten, "holy_sites_unresolved": unresolved}


def generate_decisions_effects_and_holy_sites(
    provenance_dir: Path | None = None,
    mod_dir: Path | None = None,
) -> dict[str, Any]:
    paths = get_paths()
    prov_dir = provenance_dir or paths.provenance_dir
    out_dir = mod_dir or paths.mod_output_dir

    titles, _ = load_all_provenance(prov_dir)
    mpe_to_shifted: dict[str, str] = {}
    for tkey, obj in titles.items():
        for mt in (obj.get("based_on") or {}).get("mpe_titles") or []:
            if mt not in mpe_to_shifted:
                mpe_to_shifted[mt] = tkey

    titular_map_path = paths.reports_dir / "titular_title_shift_map.json"
    titular_shift_map: dict[str, str] = {}
    if titular_map_path.is_file():
        titular_shift_map = json.loads(titular_map_path.read_text(encoding="utf-8"))

    unshifted_set = _collect_unshifted_ndj_keys(out_dir)

    src_roots: list[Path] = []
    if paths.ck3_install_dir.is_dir():
        src_roots.append(paths.ck3_install_dir / "game")
    if paths.mpe_base_dir.is_dir():
        src_roots.append(paths.mpe_base_dir)

    # 1. Rewrite all effective decision files that reference `title:` (excluding mpe867_decisions.txt)
    eff_decisions: dict[str, Path] = {}
    for root in src_roots:
        ddir = root / "common" / "decisions"
        if not ddir.is_dir():
            continue
        for p in sorted(ddir.rglob("*.txt")):
            rel = p.relative_to(ddir).as_posix()
            eff_decisions[rel] = p

    dec_files_written = 0
    dec_titles_rewritten = 0
    dec_realm_sizes_scaled = 0
    for rel, src_p in sorted(eff_decisions.items()):
        if Path(rel).name == "mpe867_decisions.txt":
            continue
        txt = src_p.read_text(encoding="utf-8-sig", errors="replace")
        has_title = bool(_TITLE_REF_RE.search(txt))
        has_rs = bool(_REALM_SIZE_NUM_RE.search(txt))
        if not has_title and not has_rs:
            continue
        rewritten, cnt = _rewrite_script_text(
            txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=True
        )
        rewritten, rs_cnt = _scale_realm_size_thresholds(rewritten)
        if cnt == 0 and rs_cnt == 0:
            continue
        dest = out_dir / "common" / "decisions" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rewritten, encoding="utf-8-sig")
        dec_files_written += 1
        dec_titles_rewritten += cnt
        dec_realm_sizes_scaled += rs_cnt

    # 1b. Emit 6x scaled realm-size script values (minor/medium/massive_realm_size, GOK targets)
    sv_dir = out_dir / "common" / "script_values"
    sv_dir.mkdir(parents=True, exist_ok=True)
    (sv_dir / "zz_mpe867_realm_size_values.txt").write_text(
        _REALM_SIZE_SCRIPT_VALUES_TXT, encoding="utf-8-sig"
    )

    # 1c. Tier-shift HRE Princely Elective title succession law & election rules (e_hre -> h_hre)
    laws_rewritten = 0
    if paths.ck3_install_dir.is_dir():
        law_src = paths.ck3_install_dir / "game" / "common" / "laws" / "01_title_succession_laws.txt"
        if law_src.is_file():
            law_txt = law_src.read_text(encoding="utf-8-sig", errors="replace")
            rewritten_law, lcnt = _rewrite_script_text(
                law_txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=True
            )
            if lcnt > 0:
                law_dst = out_dir / "common" / "laws" / "01_title_succession_laws.txt"
                law_dst.parent.mkdir(parents=True, exist_ok=True)
                law_dst.write_text(rewritten_law, encoding="utf-8-sig")
                laws_rewritten += 1

        elec_src = paths.ck3_install_dir / "game" / "common" / "succession_election" / "01_princely_elective.txt"
        if elec_src.is_file():
            elec_txt = elec_src.read_text(encoding="utf-8-sig", errors="replace")
            rewritten_elec, _ = _rewrite_script_text(
                elec_txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=True
            )
            # Shift numeric tier checks for Imperial/Royal dignity vote strength (5->6, 4->5)
            rewritten_elec = re.sub(
                r"(highest_held_title_tier\s*=\s*)5\b", r"\g<1>6", rewritten_elec
            )
            rewritten_elec = re.sub(
                r"(highest_held_title_tier\s*=\s*)4\b", r"\g<1>5", rewritten_elec
            )
            elec_dst = out_dir / "common" / "succession_election" / "01_princely_elective.txt"
            elec_dst.parent.mkdir(parents=True, exist_ok=True)
            elec_dst.write_text(rewritten_elec, encoding="utf-8-sig")
            laws_rewritten += 1

    # 2. Rewrite companion scripted_effect files for major/regional decisions
    eff_se: dict[str, Path] = {}
    for root in src_roots:
        sdir = root / "common" / "scripted_effects"
        if not sdir.is_dir():
            continue
        for p in sorted(sdir.rglob("*.txt")):
            rel = p.relative_to(sdir).as_posix()
            eff_se[rel] = p

    se_files_written = 0
    se_titles_rewritten = 0
    for rel in _TARGET_SCRIPTED_EFFECT_FILES:
        src_p = eff_se.get(rel)
        if not src_p or not src_p.is_file():
            continue
        txt = src_p.read_text(encoding="utf-8-sig", errors="replace")
        rewritten, cnt = _rewrite_script_text(
            txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=True
        )
        if cnt == 0:
            continue
        dest = out_dir / "common" / "scripted_effects" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rewritten, encoding="utf-8-sig")
        se_files_written += 1
        se_titles_rewritten += cnt

    # 3. Tier-shift culture creation_names (00_names.txt, 00_names_hybrid.txt) to clear ~25k runtime errors
    cn_files_written = 0
    cn_titles_rewritten = 0
    eff_cn: dict[str, Path] = {}
    for root in src_roots:
        cndir = root / "common" / "culture" / "creation_names"
        if not cndir.is_dir():
            continue
        for p in sorted(cndir.glob("*.txt")):
            eff_cn[p.name] = p
    for fname, src_p in sorted(eff_cn.items()):
        txt = src_p.read_text(encoding="utf-8-sig", errors="replace")
        if not _TITLE_REF_RE.search(txt):
            continue
        rewritten, cnt = _rewrite_script_text(
            txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=False
        )
        if cnt == 0:
            continue
        dest = out_dir / "common" / "culture" / "creation_names" / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rewritten, encoding="utf-8-sig")
        cn_files_written += 1
        cn_titles_rewritten += cnt

    # 3b. Tier-shift Vanilla clothing scripted_triggers (00_clothing_triggers.txt)
    cloth_files_written = 0
    cloth_titles_rewritten = 0
    cloth_candidates: list[tuple[str, Path]] = []
    if paths.ck3_install_dir.is_dir():
        v_cloth = paths.ck3_install_dir / "game" / "common" / "scripted_triggers" / "00_clothing_triggers.txt"
        if v_cloth.is_file():
            cloth_candidates.append(("00_clothing_triggers.txt", v_cloth))
    for fname, src_p in cloth_candidates:
        txt = src_p.read_text(encoding="utf-8-sig", errors="replace")
        rewritten, cnt = _rewrite_script_text(
            txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=False
        )
        if cnt > 0:
            dest = out_dir / "common" / "scripted_triggers" / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rewritten, encoding="utf-8-sig")
            cloth_files_written += 1
            cloth_titles_rewritten += cnt

    # 4. Tier-shift Silk & Silver county_potential_trade_goods.txt (c_old -> shifted d_old capital c_)
    tg_rewritten = 0
    tg_unresolved = 0
    tg_src = paths.mpe_base_dir / "common" / "trade" / "county_potential_trade_goods" / "county_potential_trade_goods.txt"
    if not tg_src.is_file() and paths.ck3_install_dir.is_dir():
        tg_src = paths.ck3_install_dir / "game" / "common" / "trade" / "county_potential_trade_goods" / "county_potential_trade_goods.txt"
    if tg_src.is_file():
        tg_text = tg_src.read_text(encoding="utf-8-sig", errors="replace")
        c_tok_re = re.compile(r"\bc_[A-Za-z0-9_-]+\b")

        def _shift_trade_counties(m: re.Match[str]) -> str:
            nonlocal tg_rewritten, tg_unresolved
            body = m.group(1)
            new_cs: list[str] = []
            seen_c: set[str] = set()
            for cm in c_tok_re.finditer(body):
                old_c = cm.group(0)
                d_key = mpe_to_shifted.get(old_c)
                if not d_key:
                    cand_d = f"d_{old_c[2:]}"
                    if cand_d in titles:
                        d_key = cand_d
                new_c: str | None = None
                if d_key and d_key in titles:
                    cap = titles[d_key].get("capital")
                    if isinstance(cap, str) and cap in titles:
                        new_c = cap
                if not new_c and old_c in titles and titles[old_c]["tier"] == "c":
                    new_c = old_c
                if new_c:
                    if new_c not in seen_c:
                        seen_c.add(new_c)
                        new_cs.append(new_c)
                        tg_rewritten += 1
                else:
                    tg_unresolved += 1
            return "counties = { " + " ".join(new_cs) + " }"

        shifted_tg = re.sub(r"counties\s*=\s*\{([^\}]*)\}", _shift_trade_counties, tg_text)
        out_tg = out_dir / "common" / "trade" / "county_potential_trade_goods"
        out_tg.mkdir(parents=True, exist_ok=True)
        (out_tg / "county_potential_trade_goods.txt").write_text(shifted_tg, encoding="utf-8-sig")

    # 5. Tier-shift holy sites (00_holy_site_types.txt)
    hs_res = _generate_shifted_holy_sites(paths, out_dir, mpe_to_shifted, titles)

    valid_keys = _collect_all_valid_title_keys(titles, out_dir)

    # 6. Tier-shift high-impact Vanilla/MPE gameplay scripts (Japan, GHW, game_start, factions, holy orders, etc.)
    extra_files_written = 0
    extra_titles_rewritten = 0
    for subdir, fname in _TARGET_EXTRA_SCRIPTS:
        src_p: Path | None = None
        for root in src_roots:
            cand = root / subdir / fname
            if cand.is_file():
                src_p = cand
        if not src_p:
            continue
        txt = src_p.read_text(encoding="utf-8-sig", errors="replace")
        if fname in ("tgp_silk_road_events.txt", "ep3_emperor_yearly_3.txt"):
            # These events call `any_county_situation` / `has_county_modifier`, which require a c_ county scope
            # (map old c_<stem> -> shifted d_<stem>'s de jure capital c_ county).
            cnt = 0

            def _sub_sr_title(m: re.Match[str]) -> str:
                nonlocal cnt
                key = m.group(1)
                if key.startswith("c_"):
                    dk = mpe_to_shifted.get(key) or (f"d_{key[2:]}" if f"d_{key[2:]}" in titles else None)
                    if dk and dk in titles:
                        cap = titles[dk].get("capital")
                        if isinstance(cap, str) and cap in titles:
                            cnt += 1
                            return f"title:{cap}"
                mapped = _map_bare_title_key(key, mpe_to_shifted, titular_shift_map, unshifted_set, valid_keys)
                if mapped and mapped != key:
                    cnt += 1
                    return f"title:{mapped}"
                return m.group(0)

            rewritten = "\n".join(
                _TITLE_REF_RE.sub(_sub_sr_title, raw.partition("#")[0]) + raw.partition("#")[1] + raw.partition("#")[2]
                for raw in txt.splitlines()
            ) + "\n"
        else:
            rewritten, cnt = _rewrite_script_text(
                txt, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=False
            )
        if cnt > 0:
            dest = out_dir / subdir / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rewritten, encoding="utf-8-sig")
            extra_files_written += 1
            extra_titles_rewritten += cnt

    # 7. Tier-shift 867 starting wars (history/wars/00_wars.txt)
    wars_titles_rewritten = 0
    wars_src: Path | None = None
    for root in src_roots:
        cand = root / "history" / "wars" / "00_wars.txt"
        if cand.is_file():
            wars_src = cand
    if wars_src:
        wtxt = wars_src.read_text(encoding="utf-8-sig", errors="replace")

        def _shift_targeted_titles(m: re.Match[str]) -> str:
            nonlocal wars_titles_rewritten
            body = m.group(1)
            mapped_list: list[str] = []
            seen_t: set[str] = set()
            for km in _BARE_TITLE_KEY_RE.finditer(body):
                old_k = km.group(1)
                new_k = _map_bare_title_key(old_k, mpe_to_shifted, titular_shift_map, unshifted_set, valid_keys)
                if new_k and new_k not in seen_t:
                    seen_t.add(new_k)
                    mapped_list.append(new_k)
                    wars_titles_rewritten += 1
            return "targeted_titles = { " + " ".join(mapped_list) + " }"

        shifted_wars = re.sub(r"targeted_titles\s*=\s*\{([^\}]*)\}", _shift_targeted_titles, wtxt)
        wars_dst = out_dir / "history" / "wars" / "00_wars.txt"
        wars_dst.parent.mkdir(parents=True, exist_ok=True)
        wars_dst.write_text(shifted_wars, encoding="utf-8-sig")

    # 8. Tier-shift dynamic Coat of Arms definitions (common/coat_of_arms/dynamic_definitions/*.txt)
    coa_files_written = 0
    coa_blocks_shifted = 0
    coa_blocks_dropped = 0
    eff_coa: dict[str, Path] = {}
    for root in src_roots:
        cdir = root / "common" / "coat_of_arms" / "dynamic_definitions"
        if not cdir.is_dir():
            continue
        for p in sorted(cdir.glob("*.txt")):
            eff_coa[p.name] = p

    coa_out_dir = out_dir / "common" / "coat_of_arms" / "dynamic_definitions"
    coa_out_dir.mkdir(parents=True, exist_ok=True)
    for fname, src_p in sorted(eff_coa.items()):
        raw = src_p.read_text(encoding="utf-8-sig", errors="replace")
        out_chunks: list[str] = []
        for top_key, chunk in _split_top_level_blocks_generic(raw):
            if top_key is None:
                out_chunks.append(chunk)
                continue
            if _BARE_TITLE_KEY_RE.fullmatch(top_key):
                new_key = _map_bare_title_key(top_key, mpe_to_shifted, titular_shift_map, unshifted_set, valid_keys)
                if not new_key:
                    coa_blocks_dropped += 1
                    continue
                # Replace header key and rewrite `title:` refs inside block
                chunk_renamed = re.sub(
                    rf"^(\s*){re.escape(top_key)}(\s*=\s*\{{)",
                    rf"\g<1>{new_key}\g<2>",
                    chunk,
                    count=1,
                )
                chunk_rewritten, _ = _rewrite_script_text(
                    chunk_renamed, mpe_to_shifted, titular_shift_map, titles, unshifted_set, shift_tiers=False
                )
                out_chunks.append(chunk_rewritten.rstrip("\n"))
                coa_blocks_shifted += 1
            else:
                out_chunks.append(chunk)
        (coa_out_dir / fname).write_text("\n".join(out_chunks) + "\n", encoding="utf-8-sig")
        coa_files_written += 1

    # 9. Tier-shift bookmarks & challenge characters (common/bookmarks/)
    bm_files_written = 0
    bm_titles_shifted = 0
    bm_line_re = re.compile(r"^(\s*(?:title|target_title)\s*=\s*)([hekdcb]_[A-Za-z0-9_-]+)(.*)$")
    for subdir, fname in (
        ("common/bookmarks/bookmarks", "00_bookmarks.txt"),
        ("common/bookmarks/challenge_characters", "00_challenge_characters.txt"),
    ):
        src_p = None
        for root in src_roots:
            cand = root / subdir / fname
            if cand.is_file():
                src_p = cand
        if not src_p:
            continue
        raw = src_p.read_text(encoding="utf-8-sig", errors="replace")
        out_lines: list[str] = []
        changed = False
        for line in raw.splitlines():
            code, sep, comment = line.partition("#")
            m = bm_line_re.match(code)
            if m:
                old_k = m.group(2)
                new_k = _map_bare_title_key(old_k, mpe_to_shifted, titular_shift_map, unshifted_set, valid_keys)
                if new_k:
                    if new_k != old_k:
                        changed = True
                        bm_titles_shifted += 1
                    out_lines.append(f"{m.group(1)}{new_k}{m.group(3)}{sep}{comment}")
                else:
                    # Keep valid fallback or comment out invalid post-867 challenge title
                    changed = True
                    out_lines.append(f"# mpe867_unmapped: {line}")
            else:
                out_lines.append(line)
        if changed:
            dest = out_dir / subdir / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text("\n".join(out_lines) + "\n", encoding="utf-8-sig")
            bm_files_written += 1

    return {
        "decision_files_rewritten": dec_files_written,
        "decision_title_refs_shifted": dec_titles_rewritten,
        "decision_realm_sizes_scaled": dec_realm_sizes_scaled,
        "title_law_files_rewritten": laws_rewritten,
        "scripted_effect_files_rewritten": se_files_written,
        "scripted_effect_title_refs_shifted": se_titles_rewritten,
        "extra_script_files_rewritten": extra_files_written,
        "extra_script_title_refs_shifted": extra_titles_rewritten,
        "wars_titles_rewritten": wars_titles_rewritten,
        "coa_files_written": coa_files_written,
        "coa_blocks_shifted": coa_blocks_shifted,
        "coa_blocks_dropped": coa_blocks_dropped,
        "bookmark_files_written": bm_files_written,
        "bookmark_titles_shifted": bm_titles_shifted,
        "creation_name_files_rewritten": cn_files_written,
        "creation_name_title_refs_shifted": cn_titles_rewritten,
        "trade_good_counties_shifted": tg_rewritten,
        "trade_good_counties_unresolved": tg_unresolved,
        **hs_res,
    }


if __name__ == "__main__":
    print(json.dumps(generate_decisions_effects_and_holy_sites(), indent=2))
