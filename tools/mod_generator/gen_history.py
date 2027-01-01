"""Generate 867 history/provinces, history/titles, generated Baron vassals, and 867 claims bridge.

Reads:
  - data/provenance/*/*.json (verified 867 hierarchy & holding_867)
  - existing_mods/3726274827/history/provinces/ (baseline MPE 867 culture & religion)
  - existing_mods/3726274827/history/titles/ (baseline MPE 867 holders, lieges, dev, gov)
  - data/867_ruler_overrides.json (optional hand-curated 867 overrides)

Writes:
  - mod/mpe867/history/provinces/z_mpe867_provinces_<macro_region>.txt
  - mod/mpe867/history/titles/01..06_*.txt
  - mod/mpe867/history/characters/mpe867_generated_barons.txt
  - mod/mpe867/common/scripted_effects/mpe867_867_claims_bridge.txt
  - mod/mpe867/common/on_action/mpe867_867_start_on_actions.txt
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.config import MACRO_REGIONS, get_paths
from tools.mod_generator.gen_landed_titles import load_all_provenance

_DATE_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)\s*=\s*\{")
_PROV_HEAD_RE = re.compile(r"^(\d+)\s*=\s*\{")
_TITLE_HEAD_RE = re.compile(r"^([hekdcb]_[A-Za-z0-9_-]+)\s*=\s*\{")
_KV_RE = re.compile(r"^([a-zA-Z0-9_]+)\s*=\s*([^\s#\{\}]+)")
_INLINE_TITLE_KV_RE = re.compile(
    r"\b(holder|liege|government|change_government|change_development_level|name)\s*=\s*([^\s#\{\}]+)"
)
_SUCC_LAWS_RE = re.compile(r"\bsuccession_laws\s*=\s*\{([^\}]*)\}")
_CHAR_CLAIM_RE = re.compile(
    r"\b(add_pressed_claim|add_unpressed_claim)\s*=\s*title:([hekdcb]_[A-Za-z0-9_-]+)"
)
_TIER_RANK = {"b": 0, "c": 1, "d": 2, "k": 3, "e": 4, "h": 5}
_CHAR_HEAD_RE = re.compile(r"^([A-Za-z0-9_.-]+)\s*=\s*\{")
_BIRTH_RE = re.compile(r"\bbirth\s*=")


def load_effective_character_ids(char_dirs: list[Path]) -> set[str]:
    """Return character IDs alive/born by 867.1.1 after simulating CK3 filename overrides (vanilla -> MPE)."""
    effective_files: dict[str, Path] = {}
    for d in char_dirs:
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.txt")):
            effective_files[p.relative_to(d).as_posix()] = p
    valid_ids: set[str] = set()
    for p in effective_files.values():
        depth = 0
        cur_cid: str | None = None
        cur_date: tuple[int, int, int] = (0, 0, 0)
        birth_date: tuple[int, int, int] | None = None
        for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            s = line.split("#", 1)[0].strip()
            if not s:
                continue
            if depth == 0:
                m = _CHAR_HEAD_RE.match(s)
                if m:
                    cur_cid = m.group(1)
                    cur_date = (0, 0, 0)
                    birth_date = None
            elif cur_cid is not None:
                if depth == 1:
                    dm = _DATE_RE.match(s)
                    if dm:
                        cur_date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
                        if _BIRTH_RE.search(s[dm.end():]):
                            birth_date = cur_date
                elif depth == 2 and _BIRTH_RE.search(s):
                    birth_date = cur_date
            depth += s.count("{") - s.count("}")
            if depth <= 0:
                if cur_cid is not None and (birth_date is None or _date_le_867(*birth_date)):
                    valid_ids.add(cur_cid)
                depth = 0
                cur_cid = None
                birth_date = None
    return valid_ids


def _date_le_867(y: int, m: int, d: int) -> bool:
    return (y, m, d) <= (867, 1, 1)


def parse_mpe_province_history(prov_dirs: list[Path]) -> dict[int, dict[str, Any]]:
    """Extract effective 867.1.1 culture, religion, and CK3 1.21 rites per province ID."""
    result: dict[int, dict[str, Any]] = {}
    for prov_dir in prov_dirs:
        if not prov_dir.is_dir():
            continue
        for p in sorted(prov_dir.glob("*.txt")):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            cur_pid: int | None = None
            depth = 0
            in_future_date = False
            future_depth = 0
            for raw_line in text.splitlines():
                s = raw_line.split("#", 1)[0].strip()
                if not s:
                    continue
                if depth == 0:
                    m = _PROV_HEAD_RE.match(s)
                    if m:
                        cur_pid = int(m.group(1))
                        result.setdefault(cur_pid, {})
                elif cur_pid is not None:
                    if depth == 1:
                        dm = _DATE_RE.match(s)
                        if dm:
                            y, mo, da = int(dm.group(1)), int(dm.group(2)), int(dm.group(3))
                            if not _date_le_867(y, mo, da):
                                in_future_date = True
                                future_depth = depth
                    if not in_future_date:
                        km = _KV_RE.match(s)
                        if km:
                            k, v = km.group(1), km.group(2).strip('"')
                            if k in ("culture", "religion"):
                                result[cur_pid][k] = v
                            elif k == "rite":
                                rites = result[cur_pid].setdefault("rites", [])
                                if v not in rites:
                                    rites.append(v)
                depth += s.count("{") - s.count("}")
                if in_future_date and depth <= future_depth:
                    in_future_date = False
                if depth <= 0:
                    depth = 0
                    cur_pid = None
                    in_future_date = False
    return result


def parse_mpe_title_history(titles_dirs: list[Path]) -> dict[str, dict[str, str]]:
    """Extract effective 867.1.1 holder, liege, government, and development per MPE title."""
    state: dict[str, dict[str, tuple[tuple[int, int, int], str]]] = {}
    for tdir in titles_dirs:
        if not tdir.is_dir():
            continue
        for p in sorted(tdir.glob("*.txt")):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            cur_title: str | None = None
            depth = 0
            cur_date = (0, 0, 0)
            in_future = False
            future_depth = 0
            for raw_line in text.splitlines():
                s = raw_line.split("#", 1)[0].strip()
                if not s:
                    continue
                if depth == 0:
                    m = _TITLE_HEAD_RE.match(s)
                    if m:
                        cur_title = m.group(1)
                        state.setdefault(cur_title, {})
                        cur_date = (0, 0, 0)
                elif cur_title is not None:
                    if depth == 1:
                        dm = _DATE_RE.match(s)
                        if dm:
                            cur_date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
                            if not _date_le_867(*cur_date):
                                in_future = True
                                future_depth = depth
                            else:
                                # Handle single-line date blocks like:
                                # 858.10.7 = { holder = japanese_fujiwara_530 }
                                inline_body = s[dm.end():].split("}", 1)[0]
                                for ikm in _INLINE_TITLE_KV_RE.finditer(inline_body):
                                    k, v = ikm.group(1), ikm.group(2).strip('"')
                                    if k == "name":
                                        continue
                                    if k == "change_government":
                                        k = "government"
                                    prev = state[cur_title].get(k)
                                    if prev is None or cur_date >= prev[0]:
                                        state[cur_title][k] = (cur_date, v)
                    elif not in_future and depth == 2:
                        km = _KV_RE.match(s)
                        if km and km.group(1) in ("holder", "liege", "government", "change_government", "change_development_level"):
                            k, v = km.group(1), km.group(2).strip('"')
                            if k == "change_government":
                                k = "government"
                            prev = state[cur_title].get(k)
                            if prev is None or cur_date >= prev[0]:
                                state[cur_title][k] = (cur_date, v)
                depth += s.count("{") - s.count("}")
                if in_future and depth <= future_depth:
                    in_future = False
                if depth <= 0:
                    depth = 0
                    cur_title = None
                    in_future = False

    out: dict[str, dict[str, str]] = {}
    for tkey, fields in state.items():
        out[tkey] = {k: v for k, (_, v) in fields.items()}
    return out


def parse_mpe_title_pre867_timeline(
    titles_dirs: list[Path],
) -> dict[str, dict[tuple[int, int, int], dict[str, Any]]]:
    """Extract chronological pre-867.1.1 holder, name, and succession_laws per MPE title.

    Preserving pre-867 historical holders allows CK3 to generate inherited claims at 867.1.1
    (e.g., the Karling claim web from Charlemagne / Louis the Pious / Lothair I).
    """
    # Simulate CK3 filename overlay (Vanilla -> MPE) per title key
    timeline: dict[str, dict[tuple[int, int, int], dict[str, Any]]] = {}
    for tdir in titles_dirs:
        if not tdir.is_dir():
            continue
        for p in sorted(tdir.glob("*.txt")):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            cur_title: str | None = None
            depth = 0
            cur_date = (0, 0, 0)
            in_future = False
            future_depth = 0
            in_succ_laws = False
            succ_depth = 0
            for raw_line in text.splitlines():
                s = raw_line.split("#", 1)[0].strip()
                if not s:
                    continue
                if depth == 0:
                    m = _TITLE_HEAD_RE.match(s)
                    if m:
                        cur_title = m.group(1)
                        # If a later mod redefines this title, reset its pre-867 timeline
                        timeline[cur_title] = {}
                        cur_date = (0, 0, 0)
                elif cur_title is not None:
                    if depth == 1:
                        dm = _DATE_RE.match(s)
                        if dm:
                            cur_date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
                            if cur_date >= (867, 1, 1):
                                in_future = True
                                future_depth = depth
                            else:
                                inline_body = s[dm.end():].split("}", 1)[0]
                                for ikm in _INLINE_TITLE_KV_RE.finditer(inline_body):
                                    k, v = ikm.group(1), ikm.group(2).strip('"')
                                    if k in ("holder", "name"):
                                        timeline[cur_title].setdefault(cur_date, {})[k] = v
                                sm = _SUCC_LAWS_RE.search(s[dm.end():])
                                if sm:
                                    laws = [w for w in sm.group(1).split() if w]
                                    if laws:
                                        timeline[cur_title].setdefault(cur_date, {})["succession_laws"] = laws
                    elif not in_future:
                        if in_succ_laws:
                            laws = [w for w in s.replace("}", " ").split() if w]
                            if laws:
                                timeline[cur_title].setdefault(cur_date, {}).setdefault("succession_laws", []).extend(laws)
                        elif depth == 2:
                            sm = _SUCC_LAWS_RE.search(s)
                            if sm:
                                laws = [w for w in sm.group(1).split() if w]
                                if laws:
                                    timeline[cur_title].setdefault(cur_date, {})["succession_laws"] = laws
                            elif s.startswith("succession_laws") and "{" in s:
                                in_succ_laws = True
                                succ_depth = depth
                            else:
                                km = _KV_RE.match(s)
                                if km and km.group(1) in ("holder", "name"):
                                    k, v = km.group(1), km.group(2).strip('"')
                                    timeline[cur_title].setdefault(cur_date, {})[k] = v
                depth += s.count("{") - s.count("}")
                if in_succ_laws and depth <= succ_depth:
                    in_succ_laws = False
                if in_future and depth <= future_depth:
                    in_future = False
                if depth <= 0:
                    depth = 0
                    cur_title = None
                    in_future = False
                    in_succ_laws = False
    return timeline


def parse_character_867_claims(char_dirs: list[Path]) -> list[tuple[str, str, str]]:
    """Extract (char_id, claim_effect, mpe_title_key) for characters with <= 867.1.1 claims."""
    effective_files: dict[str, Path] = {}
    for d in char_dirs:
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.txt")):
            effective_files[p.relative_to(d).as_posix()] = p
    claims: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    for p in effective_files.values():
        depth = 0
        cur_cid: str | None = None
        cur_date = (0, 0, 0)
        in_future = False
        future_depth = 0
        for raw_line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            s = raw_line.split("#", 1)[0].strip()
            if not s:
                continue
            if depth == 0:
                m = _CHAR_HEAD_RE.match(s)
                if m:
                    cur_cid = m.group(1)
                    cur_date = (0, 0, 0)
                    in_future = False
            elif cur_cid is not None:
                if depth == 1:
                    dm = _DATE_RE.match(s)
                    if dm:
                        cur_date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
                        if not _date_le_867(*cur_date):
                            in_future = True
                            future_depth = depth
                if not in_future:
                    for cm in _CHAR_CLAIM_RE.finditer(s):
                        rec = (cur_cid, cm.group(1), cm.group(2))
                        if rec not in seen:
                            seen.add(rec)
                            claims.append(rec)
            depth += s.count("{") - s.count("}")
            if in_future and depth <= future_depth:
                in_future = False
            if depth <= 0:
                depth = 0
                cur_cid = None
                in_future = False
    return claims


_SPECIAL_LIEGE_MAP = {
    "k_papal_state": "e_romagna",
    "e_byzantium": "h_byzantium",
}


def load_culture_male_names(roots: list[Path]) -> dict[str, list[str]]:
    """Build {culture_key: [localized_male_name_keys]} from common/culture/cultures & name_lists."""
    # 1. Parse name_list_X -> [male names]
    nl_names: dict[str, list[str]] = {}
    nl_head_re = re.compile(r"^(name_list_[A-Za-z0-9_-]+)\s*=\s*\{")
    for root in roots:
        nldir = root / "common" / "culture" / "name_lists"
        if not nldir.is_dir():
            continue
        for p in sorted(nldir.glob("*.txt")):
            txt = p.read_text(encoding="utf-8-sig", errors="replace")
            cur_nl: str | None = None
            depth = 0
            in_male = False
            male_depth = 0
            for raw in txt.splitlines():
                s = raw.split("#", 1)[0].strip()
                if not s:
                    continue
                if depth == 0:
                    m = nl_head_re.match(s)
                    if m:
                        cur_nl = m.group(1)
                        nl_names[cur_nl] = []
                elif cur_nl is not None:
                    if not in_male and re.match(r"^male_names\s*=\s*\{", s):
                        in_male = True
                        male_depth = depth
                        # check inline tokens after {
                        after = s.split("{", 1)[1]
                        if "}" in after:
                            after = after.split("}", 1)[0]
                        for tok in re.findall(r"[A-Za-z][A-Za-z0-9_-]{1,24}", after):
                            if not tok.isdigit() and tok not in ("male_names",):
                                nl_names[cur_nl].append(tok)
                    elif in_male:
                        chunk = s.split("}", 1)[0] if "}" in s else s
                        # Ignore numeric weight prefixes like `10 = { ... }`
                        chunk = re.sub(r"\b\d+\s*=\s*\{?", " ", chunk)
                        for tok in re.findall(r"[A-Za-z][A-Za-z0-9_-]{1,24}", chunk):
                            nl_names[cur_nl].append(tok)
                depth += s.count("{") - s.count("}")
                if in_male and depth <= male_depth:
                    in_male = False
                if depth <= 0:
                    depth = 0
                    cur_nl = None
                    in_male = False

    # 2. Parse culture_key -> name_list_X
    cul_to_names: dict[str, list[str]] = {}
    cul_head_re = re.compile(r"^([a-z0-9_-]+)\s*=\s*\{")
    nl_ref_re = re.compile(r"\b(name_list_[A-Za-z0-9_-]+)\b")
    for root in roots:
        cdir = root / "common" / "culture" / "cultures"
        if not cdir.is_dir():
            continue
        for p in sorted(cdir.glob("*.txt")):
            txt = p.read_text(encoding="utf-8-sig", errors="replace")
            cur_c: str | None = None
            depth = 0
            for raw in txt.splitlines():
                s = raw.split("#", 1)[0].strip()
                if not s:
                    continue
                if depth == 0:
                    m = cul_head_re.match(s)
                    if m:
                        cur_c = m.group(1)
                elif cur_c is not None and cur_c not in cul_to_names:
                    nm = nl_ref_re.search(s)
                    if nm and nl_names.get(nm.group(1)):
                        cul_to_names[cur_c] = nl_names[nm.group(1)]
                depth += s.count("{") - s.count("}")
                if depth <= 0:
                    depth = 0
                    cur_c = None
    return cul_to_names


def _shift_mpe_liege_key(
    mpe_liege: str,
    mpe_to_shifted: dict[str, str],
    shifted_titles: dict[str, Any],
    titular_shift_map: dict[str, str] | None = None,
) -> str | None:
    if not mpe_liege or mpe_liege == "0":
        return None
    if mpe_liege in _SPECIAL_LIEGE_MAP:
        cand = _SPECIAL_LIEGE_MAP[mpe_liege]
        if cand in shifted_titles:
            return cand
    if titular_shift_map and mpe_liege in titular_shift_map:
        return titular_shift_map[mpe_liege]
    if mpe_liege in mpe_to_shifted:
        return mpe_to_shifted[mpe_liege]
    # Fallback tier-shift rule: c_ -> d_, d_ -> k_, k_ -> e_, e_ -> h_
    shift_prefix = {"c": "d", "d": "k", "k": "e", "e": "h", "h": "h"}
    if len(mpe_liege) > 2 and mpe_liege[1] == "_" and mpe_liege[0] in shift_prefix:
        cand = f"{shift_prefix[mpe_liege[0]]}_{mpe_liege[2:]}"
        if cand in shifted_titles:
            return cand
    return None


def generate_history(
    provenance_dir: Path | None = None,
    mod_dir: Path | None = None,
) -> dict[str, Any]:
    paths = get_paths()
    prov_dir = provenance_dir or paths.provenance_dir
    out_dir = mod_dir or paths.mod_output_dir

    titles, title_region = load_all_provenance(prov_dir)
    prov_hist_dirs = [paths.mpe_base_dir / "history" / "provinces"]
    if paths.ck3_install_dir.is_dir() and (paths.ck3_install_dir / "game" / "history" / "provinces").is_dir():
        prov_hist_dirs.insert(0, paths.ck3_install_dir / "game" / "history" / "provinces")
    mpe_provs = parse_mpe_province_history(prov_hist_dirs)

    title_hist_dirs = [paths.mpe_base_dir / "history" / "titles"]
    if paths.ck3_install_dir.is_dir() and (paths.ck3_install_dir / "game" / "history" / "titles").is_dir():
        # Vanilla first, MPE overlays on top
        title_hist_dirs.insert(0, paths.ck3_install_dir / "game" / "history" / "titles")
    mpe_titles_hist = parse_mpe_title_history(title_hist_dirs)
    mpe_pre867_timeline = parse_mpe_title_pre867_timeline(title_hist_dirs)

    char_hist_dirs: list[Path] = []
    if paths.ck3_install_dir.is_dir() and (paths.ck3_install_dir / "game" / "history" / "characters").is_dir():
        char_hist_dirs.append(paths.ck3_install_dir / "game" / "history" / "characters")
    if (paths.mpe_base_dir / "history" / "characters").is_dir():
        char_hist_dirs.append(paths.mpe_base_dir / "history" / "characters")
    valid_char_ids = load_effective_character_ids(char_hist_dirs)
    char_867_claims = parse_character_867_claims(char_hist_dirs)

    # Track explicit MPE governments per holder and their actual highest MPE title rank
    mpe_holder_all_govs: dict[str, set[str]] = defaultdict(set)
    mpe_holder_top_gov: dict[str, tuple[int, str]] = {}
    mpe_holder_max_rank: dict[str, int] = defaultdict(lambda: -1)
    for mt, info in mpe_titles_hist.items():
        h = info.get("holder")
        if h and h != "0":
            r = _TIER_RANK.get(mt[0], -1)
            if r > mpe_holder_max_rank[h]:
                mpe_holder_max_rank[h] = r
            g = info.get("government")
            if g:
                mpe_holder_all_govs[h].add(g)
                prev_top = mpe_holder_top_gov.get(h)
                if prev_top is None or r > prev_top[0]:
                    mpe_holder_top_gov[h] = (r, g)

    # Load real localized cultural male names for generated baron vassals (avoids place-name characters)
    name_roots: list[Path] = []
    if paths.ck3_install_dir.is_dir():
        name_roots.append(paths.ck3_install_dir / "game")
    if paths.mpe_base_dir.is_dir():
        name_roots.append(paths.mpe_base_dir)
    culture_male_names = load_culture_male_names(name_roots)

    # Optional curated 867 ruler overrides
    overrides_path = paths.workspace_root / "data" / "867_ruler_overrides.json"
    ruler_overrides: dict[str, dict[str, Any]] = {}
    if overrides_path.is_file():
        ruler_overrides = json.loads(overrides_path.read_text(encoding="utf-8"))

    # Load shifted titular title map (e.g., e_great_liao -> h_great_liao, e_jin -> h_jin)
    titular_map_path = paths.reports_dir / "titular_title_shift_map.json"
    titular_shift_map: dict[str, str] = {}
    if titular_map_path.is_file():
        titular_shift_map = json.loads(titular_map_path.read_text(encoding="utf-8"))

    # Build reverse index: mpe_title -> shifted_title (preferring matching tier shift)
    mpe_to_shifted: dict[str, str] = {}
    for tkey, obj in titles.items():
        based = obj.get("based_on") or {}
        for mt in based.get("mpe_titles") or []:
            if mt not in mpe_to_shifted:
                mpe_to_shifted[mt] = tkey

    # Group children by parent
    children_by_parent: dict[str | None, list[str]] = defaultdict(list)
    for tkey, obj in titles.items():
        children_by_parent[obj.get("parent")].append(tkey)

    # Precompute inherited culture, religion, and CK3 1.21 rites per d_ / k_ / e_
    d_cul_rel: dict[str, tuple[str | None, str | None, list[str]]] = {}
    for dkey, dobj in titles.items():
        if dobj["tier"] != "d":
            continue
        cap_c = dobj.get("capital")
        cand_cs = ([cap_c] if cap_c in titles else []) + [
            ck for ck in children_by_parent.get(dkey, []) if ck != cap_c
        ]
        found_cul: str | None = None
        found_rel: str | None = None
        found_rites: list[str] = []
        for ck in cand_cs:
            pid = int(titles[ck]["province_id"])
            info = mpe_provs.get(pid, {})
            if not found_cul and info.get("culture"):
                found_cul = info["culture"]
            if not found_rel and info.get("religion"):
                found_rel = info["religion"]
            if not found_rites and info.get("rites"):
                found_rites = list(info["rites"])
            if found_cul and (found_rel or found_rites):
                break
        d_cul_rel[dkey] = (found_cul, found_rel, found_rites)

    k_cul_rel: dict[str, tuple[str | None, str | None, list[str]]] = {}
    for kkey, kobj in titles.items():
        if kobj["tier"] != "k":
            continue
        found_cul, found_rel, found_rites = None, None, []
        for dk in children_by_parent.get(kkey, []):
            dc, dr, drt = d_cul_rel.get(dk, (None, None, []))
            if not found_cul and dc:
                found_cul = dc
            if not found_rel and dr:
                found_rel = dr
            if not found_rites and drt:
                found_rites = list(drt)
            if found_cul and (found_rel or found_rites):
                break
        k_cul_rel[kkey] = (found_cul, found_rel, found_rites)

    e_cul_rel: dict[str, tuple[str | None, str | None, list[str]]] = {}
    for ekey, eobj in titles.items():
        if eobj["tier"] != "e":
            continue
        found_cul, found_rel, found_rites = None, None, []
        for kk in children_by_parent.get(ekey, []):
            kc, kr, krt = k_cul_rel.get(kk, (None, None, []))
            if not found_cul and kc:
                found_cul = kc
            if not found_rel and kr:
                found_rel = kr
            if not found_rites and krt:
                found_rites = list(krt)
            if found_cul and (found_rel or found_rites):
                break
        e_cul_rel[ekey] = (found_cul, found_rel, found_rites)

    # 1. Emit history/provinces/ (all 24,709 landable provinces with Vanilla/MPE culture + rites/religion + holding_867)
    hist_prov_dir = out_dir / "history" / "provinces"
    hist_prov_dir.mkdir(parents=True, exist_ok=True)
    for old in hist_prov_dir.glob("*.txt"):
        old.unlink()

    provs_by_region: dict[str, list[tuple[int, str, str, str | None, list[str], str]]] = defaultdict(list)
    c_culture_religion: dict[str, tuple[str, str | None, str | None]] = {}

    for tkey, obj in sorted(titles.items()):
        if obj["tier"] != "c":
            continue
        pid = int(obj["province_id"])
        parent_d = obj.get("parent") or ""
        parent_k = (titles.get(parent_d) or {}).get("parent") or ""
        parent_e = (titles.get(parent_k) or {}).get("parent") or ""
        base_info = mpe_provs.get(pid, {})
        d_c, d_r, d_rt = d_cul_rel.get(parent_d, (None, None, []))
        k_c, k_r, k_rt = k_cul_rel.get(parent_k, (None, None, []))
        e_c, e_r, e_rt = e_cul_rel.get(parent_e, (None, None, []))

        culture = base_info.get("culture") or d_c or k_c or e_c or "french"
        religion = base_info.get("religion") or d_r or k_r or e_r
        rites = base_info.get("rites") or d_rt or k_rt or e_rt or []
        if not religion and not rites:
            religion = "catholic"
        holding = obj.get("holding_867") or "unsettled_holding"
        c_culture_religion[tkey] = (culture, religion, rites[0] if rites else None)
        region = title_region.get(tkey, "western_europe")
        provs_by_region[region].append((pid, tkey, culture, religion, rites, holding))

    for region in MACRO_REGIONS:
        rows = sorted(provs_by_region.get(region, []), key=lambda x: x[0])
        if not rows:
            continue
        lines = [f"# MPE 867: Province History (867.1.1) — {region}", ""]
        for pid, ckey, cul, rel, rites, hold in rows:
            lines.append(f"{pid} = {{ # {ckey}")
            lines.append(f"\tculture = {cul}")
            if rel:
                lines.append(f"\treligion = {rel}")
            for rt in rites:
                lines.append(f"\trite = {rt}")
            lines.append(f"\tholding = {hold}")
            lines.append("}")
        (hist_prov_dir / f"z_mpe867_provinces_{region}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8-sig")

    # 2. Emit history/titles/ + generated Republic/Theocratic Baron characters for non-capital cities/churches
    hist_title_dir = out_dir / "history" / "titles"
    hist_title_dir.mkdir(parents=True, exist_ok=True)
    for old in hist_title_dir.glob("*.txt"):
        old.unlink()

    hist_char_dir = out_dir / "history" / "characters"
    hist_char_dir.mkdir(parents=True, exist_ok=True)

    # Resolve 867 holder/liege for d_, k_, e_, h_ first
    resolved_holder: dict[str, str] = {}
    fallback_holder: dict[str, str] = {}
    resolved_liege: dict[str, str | None] = {}
    fallback_liege: dict[str, str | None] = {}
    raw_mpe_liege: dict[str, str] = {}
    resolved_gov: dict[str, str | None] = {}
    resolved_dev: dict[str, str | None] = {}
    resolved_src_mpe: dict[str, str | None] = {}

    def _is_valid_holder(cid: str | None) -> bool:
        if not cid or cid == "0":
            return False
        if valid_char_ids and cid not in valid_char_ids:
            return False
        return True

    for tier in ("h", "e", "k", "d"):
        for tkey, obj in sorted(titles.items()):
            if obj["tier"] != tier:
                continue
            based = obj.get("based_on") or {}

            # Look up effective 867 holder/liege from MPE source title(s)
            src_hist: dict[str, str] = {}
            src_mpe_key: str | None = None
            for mt in based.get("mpe_titles") or []:
                if mt in mpe_titles_hist and _is_valid_holder(mpe_titles_hist[mt].get("holder")):
                    src_hist = mpe_titles_hist[mt]
                    src_mpe_key = mt
                    break
            if not src_mpe_key:
                for mt in based.get("mpe_titles") or []:
                    if mt in mpe_pre867_timeline and mpe_pre867_timeline[mt]:
                        src_mpe_key = mt
                        break
            if not src_hist:
                # Try direct unshifted stem lookup (d_X <- c_X, k_X <- d_X, e_X <- k_X, h_X <- e_X)
                unshift = {"d": "c", "k": "d", "e": "k", "h": "e"}
                cand = f"{unshift[tier]}_{tkey[2:]}"
                if cand in mpe_titles_hist:
                    src_hist = mpe_titles_hist[cand]
                    src_mpe_key = src_mpe_key or cand
                elif not src_mpe_key and cand in mpe_pre867_timeline:
                    src_mpe_key = cand

            raw_holder = src_hist.get("holder", "0")
            if not _is_valid_holder(raw_holder):
                raw_holder = "0"
            raw_mpe_liege[tkey] = src_hist.get("liege", "")
            shifted_src_liege = _shift_mpe_liege_key(raw_mpe_liege[tkey], mpe_to_shifted, titles, titular_shift_map)
            fallback_holder[tkey] = raw_holder
            fallback_liege[tkey] = shifted_src_liege

            # Post-867 continuity subdivisions stay uncreated (holder = 0) at 867.1.1,
            # but we keep fallback_holder & fallback_liege so their c_ baronies and vassals
            # still belong to the right 867 ruler/realm instead of spawning independent.
            if based.get("continuity_parent"):
                resolved_holder[tkey] = "0"
                continue
            if obj.get("is_titular") is True:
                resolved_holder[tkey] = "0"
                continue

            resolved_src_mpe[tkey] = src_mpe_key
            holder = raw_holder
            liege = shifted_src_liege
            gov = src_hist.get("government")
            dev = src_hist.get("change_development_level")

            if tkey in ruler_overrides:
                ov = ruler_overrides[tkey]
                ov_h = str(ov.get("holder", holder))
                holder = ov_h if (ov_h == "0" or _is_valid_holder(ov_h)) else holder
                liege = ov.get("liege", liege)
                gov = ov.get("government", gov)

            resolved_holder[tkey] = holder
            resolved_liege[tkey] = liege
            resolved_gov[tkey] = gov
            resolved_dev[tkey] = dev

    # Build holder -> highest held mpe867 title (for resolving renamed/merged/titular MPE lieges)
    holder_best_title: dict[str, tuple[int, str]] = {}
    for tk, h in resolved_holder.items():
        if h and h != "0":
            r = _TIER_RANK.get(tk[0], -1)
            prev = holder_best_title.get(h)
            if prev is None or r > prev[0]:
                holder_best_title[h] = (r, tk)

    # Post-pass: ensure every liege points to an existing, held title of strictly higher tier.
    # Walks up through unheld continuity_parent / uncreated titles, MPE liege holders,
    # MPE liege chains, and (when an MPE liege was uncreated like d_osterreich) de jure ancestors.
    def _resolve_valid_liege(tkey: str, initial_liege: str | None) -> str | None:
        t_rank = _TIER_RANK.get(tkey[0], -1)
        t_holder = resolved_holder.get(tkey, "0")
        cand: str | None = initial_liege
        visited = {tkey}
        while cand and cand != "0":
            if cand in visited:
                break
            visited.add(cand)
            if cand in titles:
                c_rank = _TIER_RANK.get(cand[0], -1)
                c_held = resolved_holder.get(cand, "0") not in ("", "0")
                if c_rank > t_rank and c_held:
                    return None if resolved_holder.get(cand) == t_holder else cand
                next_cand = (
                    resolved_liege.get(cand)
                    or fallback_liege.get(cand)
                    or (titles[cand].get("based_on") or {}).get("continuity_parent")
                )
                cand = next_cand
            else:
                break

        # Fallback: original MPE title had a non-zero liege `ml` that was renamed, merged,
        # titular, or uncreated (e.g. d_osterreich, k_wessex, k_mercia, e_kirghiz_khanate).
        ml = raw_mpe_liege.get(tkey, "")
        if not ml or ml == "0":
            return None
        visited_ml: set[str] = set()
        cur_ml: str | None = ml
        while cur_ml and cur_ml != "0" and cur_ml not in visited_ml:
            visited_ml.add(cur_ml)
            # 1) If cur_ml has a valid 867 holder in MPE, bind to that holder's highest mpe867 title
            ml_info = mpe_titles_hist.get(cur_ml, {})
            ml_holder = ml_info.get("holder", "0")
            if ml_holder and ml_holder != "0" and ml_holder != t_holder and ml_holder in holder_best_title:
                br, btk = holder_best_title[ml_holder]
                if br > t_rank:
                    return btk
            # 2) Try shifting cur_ml directly
            shifted_ml = _shift_mpe_liege_key(cur_ml, mpe_to_shifted, titles)
            if shifted_ml and shifted_ml in titles:
                sr = _TIER_RANK.get(shifted_ml[0], -1)
                if sr > t_rank and resolved_holder.get(shifted_ml, "0") not in ("", "0"):
                    return None if resolved_holder.get(shifted_ml) == t_holder else shifted_ml
            # 3) Walk up cur_ml's own MPE liege
            cur_ml = ml_info.get("liege")

        # 4) Last resort when the MPE liege was uncreated (e.g. d_osterreich): walk tkey's de jure ancestors
        anc = (titles.get(tkey) or {}).get("parent")
        while anc and anc in titles:
            ar = _TIER_RANK.get(anc[0], -1)
            ah = resolved_holder.get(anc, "0")
            if ar > t_rank and ah not in ("", "0"):
                return None if ah == t_holder else anc
            anc = (titles.get(anc) or {}).get("parent")
        return None

    for tkey in list(resolved_liege.keys()):
        resolved_liege[tkey] = _resolve_valid_liege(tkey, resolved_liege[tkey])

    # Track which characters hold at least one d_/k_/e_/h_ title (so we know whether a
    # fallback c_ holder needs an explicit liege = ... to stay inside their realm).
    chars_with_higher_title = {
        h for h in resolved_holder.values() if h and h != "0"
    }

    def _resolve_c_owner(parent_d: str) -> tuple[str, str | None, str | None]:
        """Return (holder_id, baron_liege_title, direct_c_liege_title) for c_ baronies under parent_d."""
        dh = resolved_holder.get(parent_d, "0")
        if dh and dh != "0":
            return dh, parent_d, None

        # 1) Uncreated continuity_parent d_ whose source MPE county had a valid 867 holder
        fb_h = fallback_holder.get(parent_d, "0")
        fb_l = _resolve_valid_liege(parent_d, fallback_liege.get(parent_d))
        if fb_h and fb_h != "0":
            # If this character doesn't hold any d_/k_/e_/h_ title, bind their c_ to fb_l
            c_liege = None if fb_h in chars_with_higher_title else fb_l
            return fb_h, fb_l, c_liege

        # 2) Walk continuity_parent chain (e.g. d_belasa -> d_begemder)
        cp = (titles.get(parent_d, {}).get("based_on") or {}).get("continuity_parent")
        visited_cp = {parent_d}
        while cp and cp not in visited_cp and cp in titles:
            visited_cp.add(cp)
            cph = resolved_holder.get(cp, "0")
            if cph and cph != "0":
                return cph, cp, None
            cp = (titles[cp].get("based_on") or {}).get("continuity_parent")

        # 3) Walk de jure ancestors (k_ -> e_ -> h_)
        anc = titles.get(parent_d, {}).get("parent")
        while anc and anc in titles:
            ah = resolved_holder.get(anc, "0")
            if ah and ah != "0":
                return ah, anc, None
            anc = titles[anc].get("parent")

        # 4) Fallback to a held sibling d_ under the same k_
        parent_k = titles.get(parent_d, {}).get("parent")
        if parent_k:
            for sib in sorted(children_by_parent.get(parent_k, [])):
                sh = resolved_holder.get(sib, "0")
                if sh and sh != "0":
                    return sh, sib, None

        # 5) Fallback to a held k_ or d_ within the same e_ empire (or h_ hegemony)
        parent_e = titles.get(parent_k, {}).get("parent") if parent_k else None
        for scope_root in (parent_e, titles.get(parent_e, {}).get("parent") if parent_e else None):
            if not scope_root:
                continue
            # Check held k_ under scope_root (or under e_ children if scope_root is h_)
            e_list = [scope_root] if titles.get(scope_root, {}).get("tier") == "e" else sorted(children_by_parent.get(scope_root, []))
            for ek in e_list:
                eh = resolved_holder.get(ek, "0")
                if eh and eh != "0":
                    return eh, ek, None
                for kk in sorted(children_by_parent.get(ek, [])):
                    kh = resolved_holder.get(kk, "0")
                    if kh and kh != "0":
                        return kh, kk, None
                    for dk in sorted(children_by_parent.get(kk, [])):
                        dh2 = resolved_holder.get(dk, "0")
                        if dh2 and dh2 != "0":
                            return dh2, dk, None

        return "0", None, None

    # Precompute each ruler's settled holding profile & highest held tier so tribal/nomad/herder
    # rulers do not flip to feudal_government when they hold unsettled_holding slots or lose
    # government = tribal_government on an uncreated continuity_parent d_ title.
    holder_max_rank: dict[str, int] = defaultdict(lambda: -1)
    holder_top_explicit_gov: dict[str, str] = {}
    holder_settled_holdings: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for tkey, h in resolved_holder.items():
        if h and h != "0":
            r = _TIER_RANK.get(tkey[0], -1)
            if r > holder_max_rank[h]:
                holder_max_rank[h] = r
    for tkey, h in resolved_holder.items():
        if h and h != "0" and _TIER_RANK.get(tkey[0], -1) == holder_max_rank[h]:
            g = resolved_gov.get(tkey)
            if g and h not in holder_top_explicit_gov:
                holder_top_explicit_gov[h] = g

    for tkey, obj in titles.items():
        if obj["tier"] != "c":
            continue
        parent_d = obj.get("parent") or ""
        parent_obj = titles.get(parent_d, {})
        d_holder, baron_liege, _ = _resolve_c_owner(parent_d)
        holding = obj.get("holding_867") or "unsettled_holding"
        is_d_capital = parent_obj.get("capital") == tkey
        if not is_d_capital and holding in ("city_holding", "church_holding") and d_holder != "0" and baron_liege:
            continue
        if d_holder and d_holder != "0":
            if holder_max_rank[d_holder] < 1:
                holder_max_rank[d_holder] = 1
            if holding != "unsettled_holding":
                holder_settled_holdings[d_holder][holding] += 1

    inferred_ruler_gov: dict[str, str] = {}
    for cid, max_r in holder_max_rank.items():
        if cid in holder_top_explicit_gov:
            continue
        sh = holder_settled_holdings.get(cid, {})
        has_castle = sh.get("castle_holding", 0) > 0
        has_tribal = sh.get("tribal_holding", 0) > 0
        has_nomad = sh.get("nomad_holding", 0) > 0
        has_herder = sh.get("herder_holding", 0) > 0
        mpe_govs = mpe_holder_all_govs.get(cid, set())

        # Only propagate tribal/nomad/herder when the ruler is genuinely tribal/nomad/herder
        # (never override feudal rulers who merely hold 1 outlying tribal province alongside castles).
        if not has_castle:
            if "tribal_government" in mpe_govs or (has_tribal and not has_nomad and not has_herder):
                inferred_ruler_gov[cid] = "tribal_government"
            elif "nomad_government" in mpe_govs or (has_nomad and not has_tribal):
                inferred_ruler_gov[cid] = "nomad_government"
            elif "herder_government" in mpe_govs or (has_herder and not has_tribal and not has_nomad):
                inferred_ruler_gov[cid] = "herder_government"
        elif mpe_govs == {"tribal_government"}:
            # Explicit all-tribal in MPE even if a holding was classified as castle
            inferred_ruler_gov[cid] = "tribal_government"
        elif cid in mpe_holder_top_gov and mpe_holder_top_gov[cid][0] == mpe_holder_max_rank.get(cid, -1):
            # Only propagate explicit non-tribal government when it comes from the ruler's
            # highest-tier MPE title (prevents e.g. c_verdun's ecclesiastical_government from
            # flipping King Lothaire II of e_lotharingia or c_frankfurt from flipping Franconia).
            top_mpe_g = mpe_holder_top_gov[cid][1]
            if top_mpe_g not in ("tribal_government", "nomad_government", "herder_government"):
                inferred_ruler_gov[cid] = top_mpe_g

    # Propagate inferred government onto each ruler's top-tier d_/k_/e_/h_ titles
    gov_propagated_count = 0
    for tkey, h in resolved_holder.items():
        if h and h != "0" and h in inferred_ruler_gov and not resolved_gov.get(tkey):
            if _TIER_RANK.get(tkey[0], -1) == holder_max_rank[h]:
                resolved_gov[tkey] = inferred_ruler_gov[h]
                gov_propagated_count += 1

    # CK3 1.21 forbids landed herders from being vassals; promote vassal herders (e.g. d_azov) to nomad_government
    for tkey in list(resolved_gov.keys()):
        if resolved_gov.get(tkey) == "herder_government" and resolved_liege.get(tkey):
            resolved_gov[tkey] = "nomad_government"

    # Generate deterministic Republic/Theocratic Baron vassals for non-capital city/church c_ baronies
    gen_char_lines = [
        "# MPE 867: Generated 867.1.1 Republic & Theocratic Baron Vassals (non-capital cities & churches)",
        "",
    ]
    next_char_id = 986700001
    generated_barons = 0
    pre867_titles_emitted = 0

    # Emit history/titles/ in strict top-down tier order (h -> e -> k -> d -> c) across
    # numbered files so CK3 ALWAYS assigns higher-tier liege holders before any lower-tier
    # vassal executes `liege = ...` on the same 867.1.1 date (even across macro-regions).
    titles_by_tier: dict[str, list[str]] = defaultdict(list)
    for tkey in sorted(titles.keys()):
        titles_by_tier[titles[tkey]["tier"]].append(tkey)

    tier_files = [
        ("h", "01_mpe867_titles_h.txt", "Hegemonies"),
        ("e", "02_mpe867_titles_e.txt", "Empires"),
        ("k", "03_mpe867_titles_k.txt", "Kingdoms"),
        ("d", "04_mpe867_titles_d.txt", "Duchies"),
        ("c", "05_mpe867_titles_c.txt", "Counties (Baronies-as-Counties)"),
    ]

    for tier_code, fname, tier_label in tier_files:
        t_keys = titles_by_tier.get(tier_code, [])
        if not t_keys:
            continue
        if tier_code == "c":
            # Emit settled c_ titles BEFORE unsettled_holding c_ titles so c_-only tribal/nomad/herder/wanua
            # rulers always receive a settled holding as their capital instead of defaulting to feudal_government.
            t_keys = sorted(
                t_keys,
                key=lambda tk: (
                    (titles[tk].get("holding_867") or "unsettled_holding") == "unsettled_holding",
                    tk,
                ),
            )
        tlines = [f"# MPE 867: Title History (867.1.1) — {tier_label}", ""]
        for tkey in t_keys:
            obj = titles[tkey]
            if tier_code != "c":
                holder = resolved_holder.get(tkey, "0")
                liege = resolved_liege.get(tkey)
                gov = resolved_gov.get(tkey)
                dev = resolved_dev.get(tkey)

                # Collect valid pre-867 historical blocks (for inherited claims like Karlings)
                src_mt = resolved_src_mpe.get(tkey)
                pre_blocks: list[tuple[tuple[int, int, int], dict[str, Any]]] = []
                if src_mt and src_mt in mpe_pre867_timeline:
                    for dt in sorted(mpe_pre867_timeline[src_mt].keys()):
                        if dt[0] <= 0 or dt[1] <= 0 or dt[2] <= 0:
                            continue
                        ev = mpe_pre867_timeline[src_mt][dt]
                        clean_ev: dict[str, Any] = {}
                        if "holder" in ev:
                            ev_h = ev["holder"]
                            if ev_h == "0" or _is_valid_holder(ev_h):
                                clean_ev["holder"] = ev_h
                        if "name" in ev:
                            ev_name = ev["name"]
                            # Prevent duplicate EAST_FRANCIA / WEST_FRANCIA dynamic names on sibling e_ titles
                            if ev_name == "EAST_FRANCIA" and tkey != "e_franconia":
                                pass
                            elif ev_name == "WEST_FRANCIA" and tkey != "e_france":
                                pass
                            else:
                                clean_ev["name"] = ev_name
                        if "succession_laws" in ev:
                            clean_ev["succession_laws"] = ev["succession_laws"]
                        if clean_ev:
                            pre_blocks.append((dt, clean_ev))

                if not pre_blocks and holder == "0" and not liege and not gov and not dev:
                    continue
                if pre_blocks:
                    pre867_titles_emitted += 1
                tlines.append(f"{tkey} = {{")
                for (yy, mm, dd), cev in pre_blocks:
                    tlines.append(f"\t{yy}.{mm}.{dd} = {{")
                    if "holder" in cev:
                        tlines.append(f"\t\tholder = {cev['holder']}")
                    if "name" in cev:
                        tlines.append(f"\t\tname = {cev['name']}")
                    if "succession_laws" in cev:
                        laws_str = " ".join(cev["succession_laws"])
                        tlines.append(f"\t\tsuccession_laws = {{ {laws_str} }}")
                    tlines.append("\t}")
                # Leave k_valois uncreated in 867 so Charles the Bald holds d_valois/d_soissons
                # directly (and d_vermandois, d_laon, d_noyon, d_amiens remain direct vassals of e_france).
                if tkey == "k_valois":
                    holder = "0"
                    liege = None

                tlines.append("\t867.1.1 = {")
                if holder and holder != "0":
                    tlines.append(f"\t\tholder = {holder}")
                else:
                    tlines.append("\t\tholder = 0")
                if liege and liege != tkey:
                    tlines.append(f"\t\tliege = {liege}")
                if gov:
                    tlines.append(f"\t\tgovernment = {gov}")
                if dev:
                    tlines.append(f"\t\tchange_development_level = {dev}")
                if tkey == "h_japan":
                    tlines.extend([
                        "\t\teffect = {",
                        "\t\t\tif = {",
                        "\t\t\t\tlimit = { exists = holder has_dlc_feature = royal_court }",
                        "\t\t\t\tholder = { set_court_language = language_chinese }",
                        "\t\t\t}",
                        "\t\t\tif = {",
                        "\t\t\t\tlimit = { has_tgp_dlc_trigger = yes }",
                        "\t\t\t\tset_variable = { name = administrative_ui_special_title value = title:k_chrysanthemum_throne }",
                        "\t\t\t}",
                        "\t\t}",
                    ])
                tlines.append("\t}")
                tlines.append("}")
            else:
                parent_d = obj.get("parent") or ""
                parent_obj = titles.get(parent_d, {})
                d_holder, baron_liege, direct_c_liege = _resolve_c_owner(parent_d)
                holding = obj.get("holding_867") or "unsettled_holding"
                is_d_capital = parent_obj.get("capital") == tkey

                c_holder = d_holder
                c_liege: str | None = direct_c_liege
                c_gov: str | None = None
                if c_holder != "0" and holder_max_rank.get(c_holder, -1) == 1 and c_holder in inferred_ruler_gov:
                    c_gov = inferred_ruler_gov[c_holder]

                # Non-capital city_holding / church_holding -> generated Republic / Theocratic Baron vassal
                if not is_d_capital and holding in ("city_holding", "church_holding") and d_holder != "0" and baron_liege:
                    char_id = str(next_char_id)
                    next_char_id += 1
                    generated_barons += 1
                    cul, rel, rite = c_culture_religion.get(tkey, ("french", "catholic", None))
                    # Guard against non-rite umbrella keys (e.g. christian_faith) in rite slot
                    if rite == "christian_faith":
                        rite = "roman_rite"
                    role_name = "Mayor" if holding == "city_holding" else "Bishop"
                    c_names = culture_male_names.get(cul) or ["John", "Peter", "Paul", "Thomas", "Martin"]
                    chosen_name = c_names[generated_barons % len(c_names)]
                    char_block = [
                        f"{char_id} = {{ # {role_name} of {tkey}",
                        f'\tname = "{chosen_name}"',
                    ]
                    if rel:
                        char_block.append(f"\treligion = {rel}")
                    if rite:
                        char_block.append(f"\trite = {rite}")
                    if not rel and not rite:
                        char_block.append("\treligion = catholic")
                    char_block.extend([
                        f"\tculture = {cul}",
                        "\t835.1.1 = { birth = yes }",
                        "\t895.1.1 = { death = yes }",
                        "}",
                    ])
                    gen_char_lines.extend(char_block)
                    c_holder = char_id
                    c_liege = baron_liege
                    c_gov = "republic_government" if holding == "city_holding" else "theocracy_government"

                if c_holder != "0" or c_liege:
                    tlines.append(f"{tkey} = {{")
                    tlines.append("\t867.1.1 = {")
                    if c_holder != "0":
                        tlines.append(f"\t\tholder = {c_holder}")
                    if c_liege:
                        tlines.append(f"\t\tliege = {c_liege}")
                    if c_gov:
                        tlines.append(f"\t\tgovernment = {c_gov}")
                    tlines.append("\t}")
                    tlines.append("}")
        (hist_title_dir / fname).write_text("\n".join(tlines) + "\n", encoding="utf-8-sig")

    (hist_char_dir / "mpe867_generated_barons.txt").write_text("\n".join(gen_char_lines) + "\n", encoding="utf-8-sig")

    # 2b. Restore non-de-jure title history files dropped by replace_path="history/titles"
    # (k_papal_state, k_orthodox, d_sunni, k_chrysanthemum_throne, noble & merchant families).
    # Prefixed with 06_ so higher-tier shifted lieges (01_h..05_c) are already loaded first.
    ndj_hist_files = [
        "00_other_titles.txt",
        "02_japan_noble_family.txt",
        "02_korea_noble_family.txt",
        "02_other_noble_family.txt",
        "02_merchant_and_patrician_family.txt",
        "03_starting_merchant_families.txt",
    ]
    liege_line_re = re.compile(r'^(\s*liege\s*=\s*"?)([hekdcb]_[A-Za-z0-9_-]+)("?.*)$')
    ndj_hist_restored = 0
    if paths.ck3_install_dir.is_dir():
        v_th_dir = paths.ck3_install_dir / "game" / "history" / "titles"
        mpe_th_dir = paths.mpe_base_dir / "history" / "titles"
        for fname in ndj_hist_files:
            src_p = mpe_th_dir / fname if (mpe_th_dir / fname).is_file() else v_th_dir / fname
            if not src_p.is_file():
                continue
            raw_lines = src_p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            out_ndj_lines: list[str] = [f"# MPE 867: Restored non-de-jure title history from {fname}", ""]
            depth = 0
            cur_tk: str | None = None
            buf: list[str] = []
            for raw in raw_lines:
                s = raw.split("#", 1)[0].strip()
                if depth == 0:
                    if not s:
                        continue
                    tm = _TITLE_HEAD_RE.match(s)
                    if tm:
                        cur_tk = tm.group(1)
                        buf = [raw]
                        depth += s.count("{") - s.count("}")
                        if depth <= 0:
                            if cur_tk not in titles:
                                out_ndj_lines.extend(buf)
                                out_ndj_lines.append("")
                                ndj_hist_restored += 1
                            cur_tk = None
                            buf = []
                            depth = 0
                else:
                    lm = liege_line_re.match(raw)
                    if lm:
                        shifted_l = _shift_mpe_liege_key(lm.group(2), mpe_to_shifted, titles, titular_shift_map)
                        if shifted_l:
                            raw = f"{lm.group(1)}{shifted_l}{lm.group(3)}"
                    buf.append(raw)
                    depth += s.count("{") - s.count("}")
                    if depth <= 0:
                        if cur_tk is not None and cur_tk not in titles:
                            out_ndj_lines.extend(buf)
                            out_ndj_lines.append("")
                            ndj_hist_restored += 1
                        cur_tk = None
                        buf = []
                        depth = 0
            (hist_title_dir / f"06_{fname}").write_text("\n".join(out_ndj_lines), encoding="utf-8-sig")

        # Restore ceremonial thrones whose history lives in regional MPE/Vanilla files
        # (k_chrysanthemum_throne in e_japan.txt, k_yongson_throne in e_goryeo.txt)
        ceremonial_sources = [
            ("e_japan.txt", "k_chrysanthemum_throne", "e_japan", "h_japan"),
            ("e_goryeo.txt", "k_yongson_throne", "e_goryeo", "h_samhan"),
        ]
        ceremonial_lines = ["# MPE 867: Restored Ceremonial Throne History (Japan & Korea)", ""]
        for src_fname, target_tk, old_emp, new_heg in ceremonial_sources:
            src_p = mpe_th_dir / src_fname if (mpe_th_dir / src_fname).is_file() else v_th_dir / src_fname
            if not src_p.is_file():
                continue
            raw_lines = src_p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            depth = 0
            capturing = False
            buf = []
            for raw in raw_lines:
                s = raw.split("#", 1)[0].strip()
                if depth == 0:
                    tm = _TITLE_HEAD_RE.match(s)
                    if tm:
                        capturing = tm.group(1) == target_tk
                        buf = [raw] if capturing else []
                        depth += s.count("{") - s.count("}")
                        if depth <= 0:
                            if capturing and buf:
                                ceremonial_lines.extend(buf)
                                ceremonial_lines.append("")
                                ndj_hist_restored += 1
                            capturing = False
                            buf = []
                            depth = 0
                else:
                    if capturing:
                        fixed = re.sub(rf"\b{re.escape(old_emp)}\b", new_heg, raw)
                        buf.append(fixed)
                    depth += s.count("{") - s.count("}")
                    if depth <= 0:
                        if capturing and buf:
                            ceremonial_lines.extend(buf)
                            ceremonial_lines.append("")
                            ndj_hist_restored += 1
                        capturing = False
                        buf = []
                        depth = 0
        if len(ceremonial_lines) > 2:
            (hist_title_dir / "06_mpe867_ceremonial_thrones.txt").write_text(
                "\n".join(ceremonial_lines) + "\n", encoding="utf-8-sig"
            )

    # 3. Emit tier-shifted 867 character claims bridge (shifts Vanilla/MPE history/characters claims)
    se_dir = out_dir / "common" / "scripted_effects"
    se_dir.mkdir(parents=True, exist_ok=True)
    oa_dir = out_dir / "common" / "on_action"
    oa_dir.mkdir(parents=True, exist_ok=True)

    claim_lines = [
        "# MPE 867: Tier-Shifted 867.1.1 Character Claims Bridge",
        "# Restores explicit history/characters claims onto their tier-shifted landed titles.",
        "",
        "mpe867_apply_867_claims_effect = {",
    ]
    claims_bridged = 0
    seen_bridged: set[tuple[str, str, str]] = set()
    for cid, claim_eff, mpe_tkey in char_867_claims:
        if not _is_valid_holder(cid):
            continue
        shifted = _shift_mpe_liege_key(mpe_tkey, mpe_to_shifted, titles)
        if not shifted or shifted not in titles:
            continue
        rec = (cid, claim_eff, shifted)
        if rec in seen_bridged:
            continue
        seen_bridged.add(rec)
        claims_bridged += 1
        claim_lines.extend([
            f"\tcharacter:{cid} = {{",
            f"\t\tif = {{",
            f"\t\t\tlimit = {{ is_alive = yes exists = title:{shifted} NOT = {{ has_title = title:{shifted} }} }}",
            f"\t\t\t{claim_eff} = title:{shifted}",
            f"\t\t}}",
            f"\t}}",
        ])
    claim_lines.append("}")
    (se_dir / "mpe867_867_claims_bridge.txt").write_text("\n".join(claim_lines) + "\n", encoding="utf-8-sig")

    oa_lines = [
        "on_game_start = {",
        "\ton_actions = {",
        "\t\tmpe867_867_claims_bridge_on_action",
        "\t}",
        "}",
        "",
        "mpe867_867_claims_bridge_on_action = {",
        "\ttrigger = { game_start_date = 867.1.1 }",
        "\teffect = {",
        "\t\tmpe867_apply_867_claims_effect = yes",
        "\t}",
        "}",
    ]
    (oa_dir / "mpe867_867_start_on_actions.txt").write_text("\n".join(oa_lines) + "\n", encoding="utf-8-sig")

    # 4. Neutralize unshifted de jure on_actions from MPE for AUH
    # (MarketConsolidation, MEP_ireland) which otherwise run `set_de_jure_liege_title`
    # on unshifted title keys at game start.
    mep_oa_override = """# MPE 867 override of MPE for AUH MEP_on_actions.txt
# Disables unshifted MarketConsolidation / regional de jure mutations while preserving mpe_mod_is_loaded.
on_game_start = {
\ton_actions = {
\t\ton_rus_mod_mpe_cultures_867_setup_start
\t\tmpe_mod_start
\t}
}

mpe_mod_start = {
\teffect = {
\t\tset_global_variable = {
\t\t\tname = mpe_mod_is_loaded
\t\t\tvalue = yes
\t\t}
\t\tif = {
\t\t\tlimit = { exists = global_var:mpe_mod_is_loaded }
\t\t}
\t}
}
"""
    (oa_dir / "MEP_on_actions.txt").write_text(mep_oa_override, encoding="utf-8-sig")

    return {
        "provinces_emitted": len(c_culture_religion),
        "generated_baron_vassals": generated_barons,
        "pre867_titles_with_history": pre867_titles_emitted,
        "governments_propagated": gov_propagated_count,
        "character_claims_bridged": claims_bridged,
        "non_de_jure_history_restored": ndj_hist_restored,
    }


if __name__ == "__main__":
    print(json.dumps(generate_history(), indent=2))
