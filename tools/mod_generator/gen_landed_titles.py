"""Generate mod/mpe867/ descriptor, common/landed_titles/, and title localizations.

Compiles the verified 42-file data/provenance/ graph into CK3 1.21.1 Paradox script:
  - mod/mpe867/descriptor.mod & mod/mpe867.mod
  - mod/mpe867/common/landed_titles/00_mpe867_titular_hegemonies.txt
  - mod/mpe867/common/landed_titles/01_<macro_region>.txt (7 regional files)
  - mod/mpe867/common/landed_titles/02_china.txt (de jure h_china with dynastic_cycle hooks)
  - mod/mpe867/localization/english/mpe867_titles_l_english.yml
  - mod/mpe867/localization/english/mpe867_titles_cultural_names_l_english.yml
"""

from __future__ import annotations

import glob
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.config import (
    DE_JURE_TRUE_HEGEMONIES,
    MACRO_REGIONS,
    TITULAR_SUPER_HEGEMONIES,
    get_paths,
)

_SAFE_CN_RE = re.compile(r"[^A-Za-z0-9_]+")
_NON_ASCII_STRIP = str.maketrans(
    "áàâäãåāčćďéèêëēěğíìîïīłńňñóòôöõøōřśšşťúùûüūůýÿžźżÁÀÂÄÃÅĀČĆĎÉÈÊËĒĚĞÍÌÎÏĪŁŃŇÑÓÒÔÖÕØŌŘŚŠŞŤÚÙÛÜŪŮÝŸŽŹŻðÐþÞß",
    "aaaaaaaccdeeeeeegiiiiilnnnooooooorssstuuuuuuyyzzzAAAAAAACCDEEEEEEGIIIIILNNNOOOOOOORSSSTUUUUUUYYZZZdDtTs",
)


def _escape_loc(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip()


def _make_cn_key(title_key: str, name_list: str, display_val: str) -> str:
    """Create a deterministic, valid CK3 cn_* localization key."""
    # If display_val already looks like a cn_* key, keep it as-is
    if display_val.startswith("cn_") and _SAFE_CN_RE.search(display_val) is None:
        return display_val
    stem = display_val.translate(_NON_ASCII_STRIP).lower()
    stem = _SAFE_CN_RE.sub("_", stem).strip("_")
    nl_short = name_list.removeprefix("name_list_")
    if not stem:
        stem = title_key
    return f"cn_mpe867_{title_key}_{nl_short}_{stem[:24]}".rstrip("_")


def load_all_provenance(provenance_dir: Path) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """Return (titles_by_key, title_to_macro_region) across all provenance files."""
    titles: dict[str, dict[str, Any]] = {}
    title_region: dict[str, str] = {}
    for p in sorted(provenance_dir.glob("*/*.json")):
        if p.name == "region_manifest.json":
            continue
        raw = json.loads(p.read_text(encoding="utf-8"))
        macro = raw.get("macro_region") or p.parent.name
        for tkey, tobj in (raw.get("titles") or {}).items():
            titles[tkey] = tobj
            title_region[tkey] = macro
    return titles, title_region


def _format_color(rgb: list[int] | None) -> str:
    if isinstance(rgb, list) and len(rgb) == 3:
        return f"color = {{ {int(rgb[0])} {int(rgb[1])} {int(rgb[2])} }}"
    return "color = { 128 128 128 }"


_CAPITAL_LINE_RE = re.compile(r"^(\s*capital\s*=\s*)([hekdcb]_[A-Za-z0-9_-]+)(.*)$")
_TOP_TITLE_RE = re.compile(r"^([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{")
_BARONY_CHILD_RE = re.compile(r"^\s*b_[A-Za-z0-9_-]+\s*=\s*\{", re.M)

_VANILLA_FAMILY_TITLE_FILES = [
    "01_japan_noble_family.txt",
    "01_korea_noble_family.txt",
    "01_other_noble_family.txt",
    "01_patrician_and_merchant_families.txt",
    "04_china_noble_families.txt",
    "07_starting_merchant_families.txt",
]


def _remap_non_de_jure_capitals(
    text: str,
    mpe_to_shifted: dict[str, str],
    titles: dict[str, dict[str, Any]],
) -> str:
    """Remap any `capital = c_old` inside restored non-de-jure title files to a valid mpe867 c_."""
    out_lines: list[str] = []
    for raw in text.splitlines():
        m = _CAPITAL_LINE_RE.match(raw)
        if m:
            prefix, cap_key, suffix = m.groups()
            if cap_key not in titles:
                # Look up shifted d_ county (via provenance or d_<stem>) and use its capital c_
                d_key = mpe_to_shifted.get(cap_key)
                if not d_key and cap_key.startswith("c_"):
                    cand_d = f"d_{cap_key[2:]}"
                    if cand_d in titles:
                        d_key = cand_d
                new_cap: str | None = None
                if d_key and d_key in titles:
                    cand_c = titles[d_key].get("capital")
                    if isinstance(cand_c, str) and cand_c in titles:
                        new_cap = cand_c
                if new_cap:
                    raw = f"{prefix}{new_cap}{suffix}"
        out_lines.append(raw)
    return "\n".join(out_lines) + "\n"


_NESTED_TITLE_RE = re.compile(r"^\s*([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{", re.M)


_UNSHIFTED_SPECIAL_K_TITLES = {
    "k_papal_state",
    "k_orthodox",
    "k_fashion",
    "k_chrysanthemum_throne",
    "k_yongson_throne",
    "k_sakya_trizin",
}

_LOC_KV_RE = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s*"((?:[^"\\]|\\.)*)"')


def _load_source_title_locs(paths: Any) -> dict[str, str]:
    """Load English title display names from Vanilla and MPE for shifted titular titles."""
    locs: dict[str, str] = {}
    loc_dirs: list[Path] = []
    if paths.ck3_install_dir.is_dir():
        loc_dirs.append(paths.ck3_install_dir / "game" / "localization" / "english")
    loc_dirs.append(paths.mpe_base_dir / "localization" / "english")
    for ldir in loc_dirs:
        if not ldir.is_dir():
            continue
        for p in sorted(ldir.rglob("*title*l_english.yml")):
            for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                m = _LOC_KV_RE.match(line)
                if m:
                    locs[m.group(1)] = m.group(2)
    return locs


def _extract_non_de_jure_title_blocks(
    src_files: list[Path],
    existing_keys: set[str],
    mpe_to_shifted: dict[str, str],
    titles: dict[str, dict[str, Any]],
    shift_decision_titular: bool = False,
) -> tuple[list[str], list[str], dict[str, str]]:
    """Extract top-level non-de-jure titles (rel heads, special titular titles) from MPE files.

    When shift_decision_titular=True, shifts titular decision-formed e_* -> h_* and non-special
    k_* -> e_* so decisions (e.g. HRE, Outremer, Slavia, North Sea, Austria, Switzerland, Danelaw)
    create titles at the +1 shifted tier instead of colliding with de jure e_/k_ tiers.
    Returns (blocks_out, extracted_keys, shifted_titular_map).
    """
    blocks_out: list[str] = []
    extracted_keys: list[str] = []
    shifted_map: dict[str, str] = {}
    seen = set(existing_keys)

    def _maybe_accept(cur_key: str, block_txt: str) -> None:
        if cur_key.startswith("h_") or _BARONY_CHILD_RE.search(block_txt):
            return
        # Determine target key (shift titular e_ -> h_ and decision k_ -> e_)
        target_key = cur_key
        if shift_decision_titular:
            if cur_key.startswith("e_"):
                cand = f"h_{cur_key[2:]}"
                if cand in titles or cand in seen:
                    # Already represented (e.g., e_roman_empire -> h_roman_empire, e_india -> h_india)
                    shifted_map[cur_key] = cand
                    return
                target_key = cand
                shifted_map[cur_key] = cand
            elif cur_key.startswith("k_") and cur_key not in _UNSHIFTED_SPECIAL_K_TITLES:
                cand = f"e_{cur_key[2:]}"
                if cand in titles or cand in seen:
                    shifted_map[cur_key] = cand
                    return
                target_key = cand
                shifted_map[cur_key] = cand

        if target_key in seen:
            return
        all_keys = _NESTED_TITLE_RE.findall(block_txt)
        nested = [k for k in all_keys if k != cur_key]
        if any(k in seen or k.startswith("h_") for k in nested):
            return

        if target_key != cur_key:
            # Rewrite outer title header key to shifted tier
            block_txt = re.sub(
                rf"^(\s*){re.escape(cur_key)}(\s*=\s*\{{)",
                rf"\g<1>{target_key}\g<2>",
                block_txt,
                count=1,
            )
            # If outer e_* shifted to h_*, shift any nested k_* children to e_* (e.g. k_saxony_herzog -> e_saxony_herzog)
            if cur_key.startswith("e_") and target_key.startswith("h_"):
                new_nested: list[str] = []
                for nk in nested:
                    if nk.startswith("k_"):
                        shifted_nk = f"e_{nk[2:]}"
                        if shifted_nk in seen or shifted_nk in titles:
                            return
                        block_txt = re.sub(
                            rf"^(\s*){re.escape(nk)}(\s*=\s*\{{)",
                            rf"\g<1>{shifted_nk}\g<2>",
                            block_txt,
                            flags=re.M,
                        )
                        shifted_map[nk] = shifted_nk
                        new_nested.append(shifted_nk)
                    else:
                        new_nested.append(nk)
                nested = new_nested

        if target_key == "k_papal_state":
            # Prevent CK3 from auto-destroying The Papacy if the Pope holds a higher-tier landed
            # title (e_romagna or an h_) and loses all landed counties in a war.
            block_txt = re.sub(
                r"\bdestroy_if_invalid_heir\s*=\s*yes\b",
                "destroy_if_invalid_heir = no",
                block_txt,
            )

        seen.add(target_key)
        for k in nested:
            seen.add(k)
        extracted_keys.append(target_key)
        blocks_out.append(
            _remap_non_de_jure_capitals(block_txt, mpe_to_shifted, titles).rstrip("\n")
        )

    for src in src_files:
        if not src.is_file():
            continue
        lines = src.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        depth = 0
        cur_key: str | None = None
        buf: list[str] = []
        for raw in lines:
            s = raw.split("#", 1)[0].strip()
            if depth == 0:
                if not s:
                    continue
                m = _TOP_TITLE_RE.match(s)
                if m:
                    cur_key = m.group(1)
                    buf = [raw]
                    depth += s.count("{") - s.count("}")
                    if depth <= 0:
                        _maybe_accept(cur_key, "\n".join(buf))
                        cur_key = None
                        buf = []
                        depth = 0
            else:
                buf.append(raw)
                depth += s.count("{") - s.count("}")
                if depth <= 0:
                    if cur_key is not None:
                        _maybe_accept(cur_key, "\n".join(buf))
                    cur_key = None
                    buf = []
                    depth = 0
    return blocks_out, extracted_keys, shifted_map
_NAME_LIST_REMAP = {
    "name_list_latin": "name_list_roman",
    "name_list_pomeranian": "name_list_pommeranian",
    "name_list_bai": "name_list_yi",
}


def _emit_cultural_names(
    tkey: str,
    cultural_names: dict[str, str] | None,
    indent: str,
    cn_loc: dict[str, str],
) -> list[str]:
    if not cultural_names:
        return []
    lines = [f"{indent}cultural_names = {{"]
    seen_nl: set[str] = set()
    for nl in sorted(cultural_names.keys()):
        raw_val = str(cultural_names[nl]).strip()
        if not raw_val:
            continue
        eff_nl = _NAME_LIST_REMAP.get(nl, nl)
        if eff_nl in seen_nl:
            continue
        seen_nl.add(eff_nl)
        cn_key = _make_cn_key(tkey, eff_nl, raw_val)
        # If raw_val was already a cn_* key without display text, humanize fallback
        display = raw_val[3:].replace("_", " ").title() if raw_val.startswith("cn_") and "_" in raw_val else raw_val
        cn_loc[cn_key] = display
        lines.append(f"{indent}\t{eff_nl} = {cn_key}")
    if len(lines) == 1:
        return []
    lines.append(f"{indent}}}")
    return lines


def _emit_title_recursive(
    tkey: str,
    titles: dict[str, dict[str, Any]],
    children_by_parent: dict[str | None, list[str]],
    indent_level: int,
    loc_titles: dict[str, str],
    cn_loc: dict[str, str],
) -> list[str]:
    obj = titles[tkey]
    tier = obj["tier"]
    ind = "\t" * indent_level
    inner = "\t" * (indent_level + 1)

    en_name = str(obj.get("english_name") or tkey).strip()
    loc_titles[tkey] = en_name

    lines = [f"{ind}{tkey} = {{"]
    lines.append(f"{inner}{_format_color(obj.get('color'))}")

    if tier != "c":
        cap = obj.get("capital")
        if isinstance(cap, str) and cap in titles:
            lines.append(f"{inner}capital = {cap}")

    # Special h_china Dynastic Cycle hooks
    if tkey == "h_china":
        lines.extend([
            f"{inner}definite_form = yes",
            f"{inner}can_create = {{",
            f"{inner}\ttrigger_if = {{",
            f"{inner}\t\tlimit = {{ exists = situation:dynastic_cycle }}",
            f"{inner}\t\tsituation:dynastic_cycle = {{ NOT = {{ situation_current_phase = situation_dynastic_cycle_phase_chaos }} }}",
            f"{inner}\t}}",
            f"{inner}}}",
            f"{inner}can_create_on_partition = {{ always = no }}",
            f"{inner}can_destroy = {{ always = no }}",
        ])
    elif tkey in TITULAR_SUPER_HEGEMONIES:
        lines.extend([
            f"{inner}definite_form = yes",
            f"{inner}can_create = {{ always = no }}",
            f"{inner}can_create_on_partition = {{ always = no }}",
        ])
    elif obj.get("is_titular") is True and tier == "h":
        lines.append(f"{inner}can_create = {{ always = no }}")

    lines.extend(_emit_cultural_names(tkey, obj.get("cultural_names"), inner, cn_loc))

    if tier == "c":
        # ABAC 1-barony-per-county invariant: emit matching b_<stem> with province = <id>
        bkey = f"b_{tkey[2:]}"
        prov_id = int(obj["province_id"])
        loc_titles[bkey] = en_name
        lines.append(f"{inner}{bkey} = {{")
        lines.append(f"{inner}\tprovince = {prov_id}")
        lines.append(f"{inner}\t{_format_color(obj.get('color'))}")
        lines.append(f"{inner}}}")
    else:
        for child_key in sorted(children_by_parent.get(tkey, [])):
            lines.extend(
                _emit_title_recursive(
                    child_key, titles, children_by_parent, indent_level + 1, loc_titles, cn_loc
                )
            )

    lines.append(f"{ind}}}")
    return lines


def generate_descriptors(mod_dir: Path) -> None:
    """Write mod/mpe867/descriptor.mod and mod/mpe867.mod."""
    descriptor_body = """version="0.1.0"
tags={
\t"Historical"
\t"Map"
\t"Gameplay"
\t"Total Conversion"
}
name="MPE 867: Baronies as Counties"
supported_version="1.21.*"
replace_path="common/landed_titles"
replace_path="history/titles"
replace_path="history/titles/ce3"
"""
    mod_dir.mkdir(parents=True, exist_ok=True)
    (mod_dir / "descriptor.mod").write_text(descriptor_body, encoding="utf-8")

    outer_mod = descriptor_body + 'path="mod/mpe867"\n'
    (mod_dir.parent / "mpe867.mod").write_text(outer_mod, encoding="utf-8")


def generate_landed_titles_and_loc(
    provenance_dir: Path | None = None,
    mod_dir: Path | None = None,
) -> dict[str, Any]:
    paths = get_paths()
    prov_dir = provenance_dir or paths.provenance_dir
    out_dir = mod_dir or paths.mod_output_dir

    generate_descriptors(out_dir)

    titles, title_region = load_all_provenance(prov_dir)
    children_by_parent: dict[str | None, list[str]] = defaultdict(list)
    for tkey, obj in titles.items():
        children_by_parent[obj.get("parent")].append(tkey)

    landed_dir = out_dir / "common" / "landed_titles"
    landed_dir.mkdir(parents=True, exist_ok=True)
    # Clean stale .txt files
    for old in landed_dir.glob("*.txt"):
        old.unlink()

    loc_titles: dict[str, str] = {}
    cn_loc: dict[str, str] = {}

    # Partition top-level h_ titles into:
    # 1) titular hegemonies (00_mpe867_titular_hegemonies.txt)
    # 2) h_china (02_china.txt)
    # 3) regional landed h_ titles (01_<macro_region>.txt)
    titular_h: list[str] = []
    regional_h: dict[str, list[str]] = defaultdict(list)

    for hkey in sorted(children_by_parent.get(None, [])):
        obj = titles[hkey]
        if hkey == "h_china":
            continue
        if obj.get("is_titular") is True or hkey in TITULAR_SUPER_HEGEMONIES:
            titular_h.append(hkey)
        else:
            regional_h[title_region.get(hkey, "misc")].append(hkey)

    files_written: list[str] = []

    # 00_mpe867_titular_hegemonies.txt
    tit_lines = ["# MPE 867: Titular Super-Hegemonies & Regional Claimant Hegemonies", ""]
    for hkey in sorted(titular_h):
        tit_lines.extend(_emit_title_recursive(hkey, titles, children_by_parent, 0, loc_titles, cn_loc))
        tit_lines.append("")
    (landed_dir / "00_mpe867_titular_hegemonies.txt").write_text("\n".join(tit_lines), encoding="utf-8-sig")
    files_written.append("00_mpe867_titular_hegemonies.txt")

    # 01_<macro_region>.txt
    for region in MACRO_REGIONS:
        h_list = sorted(regional_h.get(region, []))
        if not h_list:
            continue
        reg_lines = [f"# MPE 867: Landed Titles — {region}", ""]
        for hkey in h_list:
            reg_lines.extend(_emit_title_recursive(hkey, titles, children_by_parent, 0, loc_titles, cn_loc))
            reg_lines.append("")
        fname = f"01_{region}.txt"
        (landed_dir / fname).write_text("\n".join(reg_lines), encoding="utf-8-sig")
        files_written.append(fname)

    # 02_china.txt (with landless e_minister_* titles restored inside h_china)
    if "h_china" in titles:
        china_lines = ["# MPE 867: Flattened De Jure h_china (Direct e_ Circuits)", ""]
        china_lines.extend(_emit_title_recursive("h_china", titles, children_by_parent, 0, loc_titles, cn_loc))
        # Extract indented e_minister_* blocks from MPE/Vanilla 02_china.txt and inject inside h_china
        mpe_china_src = paths.mpe_base_dir / "common" / "landed_titles" / "02_china.txt"
        if not mpe_china_src.is_file() and paths.ck3_install_dir.is_dir():
            mpe_china_src = paths.ck3_install_dir / "game" / "common" / "landed_titles" / "02_china.txt"
        if mpe_china_src.is_file():
            mpe_to_shifted_tmp: dict[str, str] = {}
            for tk, obj in titles.items():
                for mt in (obj.get("based_on") or {}).get("mpe_titles") or []:
                    if mt not in mpe_to_shifted_tmp:
                        mpe_to_shifted_tmp[mt] = tk
            c_raw = mpe_china_src.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            min_blocks: list[str] = []
            in_min = False
            m_depth = 0
            mbuf: list[str] = []
            for raw in c_raw:
                s = raw.split("#", 1)[0].strip()
                if not in_min:
                    if re.match(r"^e_minister_[A-Za-z0-9_]+\s*=\s*\{", s):
                        in_min = True
                        mbuf = [raw]
                        m_depth = s.count("{") - s.count("}")
                        if m_depth <= 0:
                            min_blocks.append(_remap_non_de_jure_capitals("\n".join(mbuf), mpe_to_shifted_tmp, titles).rstrip("\n"))
                            in_min = False
                else:
                    mbuf.append(raw)
                    m_depth += s.count("{") - s.count("}")
                    if m_depth <= 0:
                        min_blocks.append(_remap_non_de_jure_capitals("\n".join(mbuf), mpe_to_shifted_tmp, titles).rstrip("\n"))
                        in_min = False
            if min_blocks and china_lines and china_lines[-1] == "}":
                china_lines.pop()
                china_lines.append("")
                for mb in min_blocks:
                    china_lines.append(mb)
                    china_lines.append("")
                china_lines.append("}")
        china_lines.append("")
        (landed_dir / "02_china.txt").write_text("\n".join(china_lines), encoding="utf-8-sig")
        files_written.append("02_china.txt")

    # Restore non-de-jure title files dropped by replace_path="common/landed_titles":
    # - Religious heads, special titular titles (k_papal_state, k_orthodox, d_sunni, k_chrysanthemum_throne, etc.)
    # - Ecclesiastical / Cardinal / Rite titles (07_pam_ecclesiastical_titles.txt)
    # - Noble, Patrician & Merchant Family titles (AUH / Silk & Silver)
    mpe_to_shifted: dict[str, str] = {}
    for tkey, obj in titles.items():
        for mt in (obj.get("based_on") or {}).get("mpe_titles") or []:
            if mt not in mpe_to_shifted:
                mpe_to_shifted[mt] = tkey

    existing_keys = set(titles.keys())
    restored_non_de_jure_count = 0

    # 1) Ecclesiastical / Cardinal / Rite titles from MPE (or Vanilla), deduplicated
    eccl_src = paths.mpe_base_dir / "common" / "landed_titles" / "07_pam_ecclesiastical_titles.txt"
    if not eccl_src.is_file() and paths.ck3_install_dir.is_dir():
        eccl_src = paths.ck3_install_dir / "game" / "common" / "landed_titles" / "07_pam_ecclesiastical_titles.txt"
    if eccl_src.is_file():
        eccl_blocks, eccl_keys, _ = _extract_non_de_jure_title_blocks(
            [eccl_src], existing_keys, mpe_to_shifted, titles, shift_decision_titular=False
        )
        for k in eccl_keys:
            existing_keys.add(k)
        restored_non_de_jure_count += len(eccl_keys)
        eccl_header = ["@never_primary_score = -1000", ""]
        (landed_dir / "07_pam_ecclesiastical_titles.txt").write_text(
            "\n".join(eccl_header) + "\n\n".join(eccl_blocks) + "\n",
            encoding="utf-8-sig",
        )
        files_written.append("07_pam_ecclesiastical_titles.txt")

    # 2) Vanilla noble/patrician/merchant family title files
    if paths.ck3_install_dir.is_dir():
        v_lt_dir = paths.ck3_install_dir / "game" / "common" / "landed_titles"
        for fam_fname in _VANILLA_FAMILY_TITLE_FILES:
            fam_src = v_lt_dir / fam_fname
            if fam_src.is_file():
                fam_txt = _remap_non_de_jure_capitals(
                    fam_src.read_text(encoding="utf-8-sig", errors="replace"),
                    mpe_to_shifted,
                    titles,
                )
                for m in re.finditer(r"^([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{", fam_txt, re.M):
                    existing_keys.add(m.group(1))
                    restored_non_de_jure_count += 1
                (landed_dir / fam_fname).write_text(fam_txt, encoding="utf-8-sig")
                files_written.append(fam_fname)

    # 3) Top-level titular / religious-head titles from MPE landed_titles
    # Decision-formed titular e_* -> h_* and non-special k_* -> e_* are shifted up +1 tier
    mpe_lt_dir = paths.mpe_base_dir / "common" / "landed_titles"
    mpe_ndj_sources = [
        mpe_lt_dir / "00_landed_titles.txt",
        mpe_lt_dir / "01_japan.txt",
        mpe_lt_dir / "05_goryeo.txt",
        mpe_lt_dir / "00_mpe_extra_titles.txt",
    ]
    ndj_blocks, ndj_keys, titular_shift_map = _extract_non_de_jure_title_blocks(
        mpe_ndj_sources, existing_keys, mpe_to_shifted, titles, shift_decision_titular=True
    )
    if ndj_blocks:
        ndj_header = [
            "# MPE 867: Restored Non-De-Jure Titles (Religious Heads, Tier-Shifted Decision Titular Titles)",
            "@correct_culture_primary_score = 100",
            "@correct_government_primary_score = 200",
            "@better_than_the_alternatives_score = 50",
            "@always_primary_score = 1000",
            "@never_primary_score = -1000",
            "",
        ]
        (landed_dir / "03_mpe867_non_de_jure_titles.txt").write_text(
            "\n".join(ndj_header) + "\n\n".join(ndj_blocks) + "\n",
            encoding="utf-8-sig",
        )
        files_written.append("03_mpe867_non_de_jure_titles.txt")
        restored_non_de_jure_count += len(ndj_keys)

        # Copy English localization for shifted titular titles (e.g. h_hre <- e_hre, e_austria <- k_austria)
        src_locs = _load_source_title_locs(paths)
        for orig_k, shifted_k in titular_shift_map.items():
            if shifted_k not in loc_titles:
                loc_titles[shifted_k] = src_locs.get(orig_k) or orig_k[2:].replace("_", " ").title()

    # Persist titular shift map for gen_decisions_and_effects.py
    paths.reports_dir.mkdir(parents=True, exist_ok=True)
    (paths.reports_dir / "titular_title_shift_map.json").write_text(
        json.dumps(titular_shift_map, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    # Localization (UTF-8 with BOM per CK3 V-SYNTAX) placed in replace/ to avoid duplicate-key errors
    loc_dir = out_dir / "localization" / "english"
    replace_loc_dir = loc_dir / "replace"
    replace_loc_dir.mkdir(parents=True, exist_ok=True)
    for stale_name in ("mpe867_titles_l_english.yml", "mpe867_titles_cultural_names_l_english.yml"):
        stale_p = loc_dir / stale_name
        if stale_p.is_file():
            stale_p.unlink()

    # Skip _adj keys whose 32-bit FNV/DJB hash collides with Vanilla UI/event/other title loc keys
    # (CK3 falls back cleanly to the base <title> loc key when <title>_adj is omitted)
    _COLLIDING_ADJ_KEYS = {
        "c_phalia_adj",        # collides with ACHIEVEMENT_the_succession_is_safe_achievement
        "c_rudan_adj",         # collides with host_dinner_3120_gift_refused
        "c_rashka_adj",        # collides with c_vikeyjar_adj
        "d_BOR_banjar_adj",    # collides with humble_quirk_adverb_1
        "d_sefrou_adj",        # collides with DECREASE_GAME_SPEED_TO
        "d_tumbesi_adj",       # collides with d_zhengzhou
    }

    # Disambiguate k_valois ("Valois") from its child d_vermandois ("Vermandois")
    if "k_valois" in loc_titles:
        loc_titles["k_valois"] = "Valois"

    title_yml = ["l_english:"]
    for tkey in sorted(loc_titles.keys()):
        val = _escape_loc(loc_titles[tkey])
        title_yml.append(f' {tkey}:0 "{val}"')
        if not tkey.startswith("b_") and f"{tkey}_adj" not in _COLLIDING_ADJ_KEYS:
            title_yml.append(f' {tkey}_adj:0 "{val}"')
    (replace_loc_dir / "mpe867_titles_l_english.yml").write_text("\n".join(title_yml) + "\n", encoding="utf-8-sig")

    cn_yml = ["l_english:"]
    for cn_key in sorted(cn_loc.keys()):
        val = _escape_loc(cn_loc[cn_key])
        cn_yml.append(f' {cn_key}:0 "{val}"')
    (replace_loc_dir / "mpe867_titles_cultural_names_l_english.yml").write_text(
        "\n".join(cn_yml) + "\n", encoding="utf-8-sig"
    )

    return {
        "landed_titles_files": files_written,
        "titles_emitted": len(loc_titles),
        "cultural_names_emitted": len(cn_loc),
        "non_de_jure_titles_restored": restored_non_de_jure_count,
    }


if __name__ == "__main__":
    print(json.dumps(generate_landed_titles_and_loc(), indent=2))
