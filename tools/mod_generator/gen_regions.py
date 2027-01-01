"""Generate tier-shifted map_data/geographical_regions/*.txt and map_data/island_region.txt.

Reads all geographical_region files from Vanilla and MPE for AUH,
shifts every title reference (c_ -> d_, d_ -> k_, k_ -> e_, e_ -> h_, plus provenance
based_on.mpe_titles multi-mappings), and re-buckets titles by their actual mpe867 tier
into hegemonies/empires/kingdoms/duchies/counties.

Also tier-shifts map_data/island_region.txt (expanding shifted k_/e_ titles down to
their child d_ duchies since island_region.txt only accepts duchies/counties/provinces).
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.mod_generator.gen_landed_titles import load_all_provenance
from tools.paradox_parser import Block, parse_text

_TITLE_KEY_RE = re.compile(r"\b([hekdcb]_[A-Za-z0-9_-]+)\b")
_TIER_FIELD_ORDER = [
    ("h", "hegemonies"),
    ("e", "empires"),
    ("k", "kingdoms"),
    ("d", "duchies"),
    ("c", "counties"),
]
_TIER_FIELDS = {"hegemonies", "empires", "kingdoms", "duchies", "counties"}
_SHIFT_PREFIX = {"b": "c", "c": "d", "d": "k", "k": "e", "e": "h", "h": "h"}


def _build_mpe_to_shifted_multi(
    titles: dict[str, dict[str, Any]],
) -> dict[str, list[str]]:
    """Map each original MPE title key to all corresponding mpe867 shifted title keys."""
    mapping: dict[str, list[str]] = defaultdict(list)
    seen: dict[str, set[str]] = defaultdict(set)

    for tkey, obj in sorted(titles.items()):
        based = obj.get("based_on") or {}
        for mt in based.get("mpe_titles") or []:
            if tkey not in seen[mt]:
                seen[mt].add(tkey)
                mapping[mt].append(tkey)

    return mapping


def _resolve_shifted_titles(
    mpe_key: str,
    mpe_to_shifted: dict[str, list[str]],
    titles: dict[str, dict[str, Any]],
) -> list[str]:
    """Resolve an MPE title key into one or more valid mpe867 title keys."""
    hits = mpe_to_shifted.get(mpe_key)
    if hits:
        return list(hits)
    # Fallback +1 prefix shift (c_X -> d_X, d_X -> k_X, k_X -> e_X, e_X -> h_X)
    if len(mpe_key) > 2 and mpe_key[1] == "_" and mpe_key[0] in _SHIFT_PREFIX:
        cand = f"{_SHIFT_PREFIX[mpe_key[0]]}_{mpe_key[2:]}"
        if cand in titles:
            return [cand]
    # Direct match if already at the right key (e.g., h_china or unchanged c_)
    if mpe_key in titles:
        return [mpe_key]
    return []


def _split_top_level_blocks(text: str) -> list[tuple[str, str]]:
    """Extract top-level `key = { ... }` blocks from a Paradox region file."""
    blocks: list[tuple[str, str]] = []
    lines = text.splitlines()
    depth = 0
    cur_key: str | None = None
    buf: list[str] = []
    head_re = re.compile(r"^([^\s=\{\}#]+)\s*=\s*\{")
    for raw in lines:
        s = raw.split("#", 1)[0].strip()
        if depth == 0:
            if not s:
                continue
            m = head_re.match(s)
            if m:
                cur_key = m.group(1)
                buf = [raw]
                depth += s.count("{") - s.count("}")
                if depth <= 0:
                    blocks.append((cur_key, "\n".join(buf)))
                    cur_key = None
                    buf = []
                    depth = 0
        else:
            buf.append(raw)
            depth += s.count("{") - s.count("}")
            if depth <= 0:
                if cur_key is not None:
                    blocks.append((cur_key, "\n".join(buf)))
                cur_key = None
                buf = []
                depth = 0
    return blocks


# Prevent graphical/world region overlaps (e.g. e_nanzhao vs Thailand; k_diyarmudar vs d_edessa in Middle East)
_REGION_EXCLUSIONS: dict[str, set[str]] = {
    "world_asia_thailand": {"k_yongchang"},
    "world_middle_east_jerusalem": {"d_edessa"},
    "world_horse_buildings_in_hills_and_mountains": {"d_edessa"},
    "special_mongol_empire_conquest_region_bonus": {"d_edessa", "k_yongchang"},
    "special_mongol_empire_great_yuan_region": {"k_yongchang"},
}

# Neighboring island counties missing from shifted island_region.txt (clears map.cpp:246 warnings)
_ISLAND_REGION_EXTRA_COUNTIES: dict[str, list[str]] = {
    "island_region_britain": [
        "c_aughagower", "c_ballymote", "c_bosworth", "c_broxtowe", "c_cairbre",
        "c_castlebar", "c_corby", "c_daventry", "c_delbhna", "c_gailenga",
        "c_huntingdon", "c_hurstingstone", "c_kettering", "c_leightonstone", "c_luighne",
        "c_mansfield", "c_mayo", "c_murrisk", "c_norman_cross", "c_northampton",
        "c_nottingham", "c_ramsey2", "c_retford", "c_rugby", "c_seckington",
        "c_sligo", "c_toseland", "c_towcester", "c_warden",
        "c_achonry", "c_aran_ireland", "c_bingham", "c_breedon", "c_carra",
        "c_connemara", "c_farndon", "c_gainsborough", "c_guthlaxton", "c_harborough",
        "c_leicester", "c_newark", "c_oakham", "c_peterborough", "c_repton",
        "c_rockingham", "c_skreen", "c_tirawley", "c_tireragh", "c_upton",
    ],
    "island_region_iceland": [
        "c_akranes", "c_borgarfjardar", "c_lon",
        "c_eiriksstadir", "c_hofn", "c_hunavatn", "c_olafsvik2", "c_south_mula",
    ],
    "island_region_socotra": [
        "c_ghubbah", "c_qualnsiyah",
    ],
}

# Ensure entire de jure island realms are fully covered in island_region.txt
_ISLAND_REGION_FULL_ANCESTORS: dict[str, set[str]] = {
    "island_region_britain": {"h_britannia", "e_england", "e_scotland", "e_wales", "e_ireland"},
    "island_region_iceland": {"k_iceland", "d_vestisland", "d_austisland", "d_nordurland", "d_sudurland"},
}


def _shift_geographical_region_block(
    region_key: str,
    block_text: str,
    mpe_to_shifted: dict[str, list[str]],
    titles: dict[str, dict[str, Any]],
) -> tuple[str, int, int]:
    """Rewrite a single geographical_region block with tier-shifted title lists.

    Returns (rewritten_block, shifted_count, dropped_count).
    """
    # Parse inside the outer `{ ... }`
    first_brace = block_text.find("{")
    last_brace = block_text.rfind("}")
    if first_brace == -1 or last_brace == -1 or last_brace <= first_brace:
        return block_text, 0, 0
    inner = block_text[first_brace + 1 : last_brace]

    # Collect non-tier lines/blocks verbatim, and extract all tier-list tokens
    kept_lines: list[str] = []
    tier_buckets: dict[str, list[str]] = defaultdict(list)
    tier_seen: dict[str, set[str]] = defaultdict(set)
    shifted_cnt = 0
    dropped_cnt = 0

    lines = inner.splitlines()
    i = 0
    field_start_re = re.compile(r"^\s*(hegemonies|empires|kingdoms|duchies|counties)\s*=\s*\{")

    while i < len(lines):
        raw = lines[i]
        s = raw.split("#", 1)[0]
        fm = field_start_re.match(s)
        if fm:
            # Consume the entire `{ ... }` list block (may span multiple lines)
            sub_depth = s.count("{") - s.count("}")
            chunk_parts = [s[fm.end() :]]
            while sub_depth > 0 and i + 1 < len(lines):
                i += 1
                ns = lines[i].split("#", 1)[0]
                sub_depth += ns.count("{") - ns.count("}")
                chunk_parts.append(ns)
            chunk = " ".join(chunk_parts)
            # Strip trailing closing brace
            if "}" in chunk:
                chunk = chunk.rsplit("}", 1)[0]
            for tm in _TITLE_KEY_RE.finditer(chunk):
                mt = tm.group(1)
                resolved = _resolve_shifted_titles(mt, mpe_to_shifted, titles)
                if not resolved:
                    dropped_cnt += 1
                    continue
                for st in resolved:
                    tier = st[0]
                    if st not in tier_seen[tier]:
                        tier_seen[tier].add(st)
                        tier_buckets[tier].append(st)
                        shifted_cnt += 1
        else:
            if raw.strip() and not raw.strip().startswith("#"):
                kept_lines.append(raw)
        i += 1

    # Prune any title whose de jure ancestor is already included in this region
    # (prevents CK3 `Region 'X' has multiple entries for the province 'Y'` errors)
    all_included: set[str] = set()
    for bucket_seen in tier_seen.values():
        all_included.update(bucket_seen)

    def _has_included_ancestor(tkey: str) -> bool:
        p = (titles.get(tkey) or {}).get("parent")
        while p:
            if p in all_included:
                return True
            p = (titles.get(p) or {}).get("parent")
        return False

    excluded_for_region = _REGION_EXCLUSIONS.get(region_key, set())
    out_lines = [f"{region_key} = {{"]
    for kl in kept_lines:
        out_lines.append(kl)
    for tier_code, field_name in _TIER_FIELD_ORDER:
        items = [
            t
            for t in tier_buckets.get(tier_code, [])
            if t not in excluded_for_region and not _has_included_ancestor(t)
        ]
        if not items:
            continue
        out_lines.append(f"\t{field_name} = {{")
        # Wrap 6 titles per line for readability
        for idx in range(0, len(items), 6):
            out_lines.append("\t\t" + " ".join(items[idx : idx + 6]))
        out_lines.append("\t}")
    out_lines.append("}")
    return "\n".join(out_lines), shifted_cnt, dropped_cnt


def _collect_descendant_duchies(
    tkey: str,
    children_by_parent: dict[str | None, list[str]],
    titles: dict[str, dict[str, Any]],
) -> list[str]:
    """Expand an h_/e_/k_ title down to its de jure d_ duchies (for island_region.txt)."""
    obj = titles.get(tkey)
    if not obj:
        return []
    tier = obj["tier"]
    if tier == "d":
        return [tkey]
    if tier == "c":
        return []
    out: list[str] = []
    for ch in sorted(children_by_parent.get(tkey, [])):
        out.extend(_collect_descendant_duchies(ch, children_by_parent, titles))
    return out


def _shift_island_region_file(
    src_path: Path,
    mpe_to_shifted: dict[str, list[str]],
    titles: dict[str, dict[str, Any]],
    children_by_parent: dict[str | None, list[str]],
) -> tuple[str, int, int]:
    """Tier-shift map_data/island_region.txt (supports only duchies/counties/provinces)."""
    text = src_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = _split_top_level_blocks(text)
    out_blocks = ["# MPE 867: Tier-Shifted Island Regions", ""]
    shifted_cnt = 0
    dropped_cnt = 0
    field_start_re = re.compile(r"^\s*(duchies|counties)\s*=\s*\{")

    for rkey, btext in blocks:
        first_brace = btext.find("{")
        last_brace = btext.rfind("}")
        if first_brace == -1 or last_brace == -1:
            continue
        inner = btext[first_brace + 1 : last_brace]
        kept_lines: list[str] = []
        d_list: list[str] = []
        c_list: list[str] = []
        d_seen: set[str] = set()
        c_seen: set[str] = set()

        lines = inner.splitlines()
        i = 0
        while i < len(lines):
            raw = lines[i]
            s = raw.split("#", 1)[0]
            fm = field_start_re.match(s)
            if fm:
                sub_depth = s.count("{") - s.count("}")
                chunk_parts = [s[fm.end() :]]
                while sub_depth > 0 and i + 1 < len(lines):
                    i += 1
                    ns = lines[i].split("#", 1)[0]
                    sub_depth += ns.count("{") - ns.count("}")
                    chunk_parts.append(ns)
                chunk = " ".join(chunk_parts)
                if "}" in chunk:
                    chunk = chunk.rsplit("}", 1)[0]
                for tm in _TITLE_KEY_RE.finditer(chunk):
                    mt = tm.group(1)
                    resolved = _resolve_shifted_titles(mt, mpe_to_shifted, titles)
                    if not resolved:
                        dropped_cnt += 1
                        continue
                    for st in resolved:
                        tier = st[0]
                        if tier == "c":
                            if st not in c_seen:
                                c_seen.add(st)
                                c_list.append(st)
                                shifted_cnt += 1
                        elif tier == "d":
                            if st not in d_seen:
                                d_seen.add(st)
                                d_list.append(st)
                                shifted_cnt += 1
                        else:
                            for dk in _collect_descendant_duchies(st, children_by_parent, titles):
                                if dk not in d_seen:
                                    d_seen.add(dk)
                                    d_list.append(dk)
                                    shifted_cnt += 1
            else:
                if raw.strip() and not raw.strip().startswith("#"):
                    kept_lines.append(raw)
            i += 1

        # Inject any neighboring island counties missing from shifted island_region.txt
        for extra_c in _ISLAND_REGION_EXTRA_COUNTIES.get(rkey, []):
            if extra_c in titles and extra_c not in c_seen:
                c_seen.add(extra_c)
                c_list.append(extra_c)
                shifted_cnt += 1

        # Also ensure all d_ duchies under full-island de jure ancestors are included
        for anc in sorted(_ISLAND_REGION_FULL_ANCESTORS.get(rkey, set())):
            if anc in titles:
                for dk in _collect_descendant_duchies(anc, children_by_parent, titles):
                    if dk not in d_seen:
                        d_seen.add(dk)
                        d_list.append(dk)
                        shifted_cnt += 1
        # Prune c_ entries already covered by a d_ in d_list
        if d_seen and c_list:
            c_list = [ck for ck in c_list if (titles.get(ck) or {}).get("parent") not in d_seen]

        out_lines = [f"{rkey} = {{"]
        out_lines.extend(kept_lines)
        if d_list:
            out_lines.append("\tduchies = {")
            for idx in range(0, len(d_list), 6):
                out_lines.append("\t\t" + " ".join(d_list[idx : idx + 6]))
            out_lines.append("\t}")
        if c_list:
            out_lines.append("\tcounties = {")
            for idx in range(0, len(c_list), 6):
                out_lines.append("\t\t" + " ".join(c_list[idx : idx + 6]))
            out_lines.append("\t}")
        out_lines.append("}")
        out_blocks.append("\n".join(out_lines))
        out_blocks.append("")

    return "\n".join(out_blocks), shifted_cnt, dropped_cnt


def generate_geographical_and_island_regions(
    provenance_dir: Path | None = None,
    mod_dir: Path | None = None,
) -> dict[str, Any]:
    paths = get_paths()
    prov_dir = provenance_dir or paths.provenance_dir
    out_dir = mod_dir or paths.mod_output_dir

    titles, title_region = load_all_provenance(prov_dir)
    mpe_to_shifted = _build_mpe_to_shifted_multi(titles)
    children_by_parent: dict[str | None, list[str]] = defaultdict(list)
    for tkey, obj in titles.items():
        children_by_parent[obj.get("parent")].append(tkey)

    # Collect effective geographical_region files (Vanilla -> MPE overlay by filename)
    src_dirs: list[Path] = []
    if paths.ck3_install_dir.is_dir():
        v_reg = paths.ck3_install_dir / "game" / "map_data" / "geographical_regions"
        if v_reg.is_dir():
            src_dirs.append(v_reg)
    mpe_reg = paths.mpe_base_dir / "map_data" / "geographical_regions"
    if mpe_reg.is_dir():
        src_dirs.append(mpe_reg)

    effective_reg_files: dict[str, Path] = {}
    for d in src_dirs:
        for p in sorted(d.glob("*.txt")):
            effective_reg_files[p.name] = p

    out_reg_dir = out_dir / "map_data" / "geographical_regions"
    out_reg_dir.mkdir(parents=True, exist_ok=True)
    for old in out_reg_dir.glob("*.txt"):
        old.unlink()

    total_regions = 0
    total_shifted = 0
    total_dropped = 0
    files_written: list[str] = []

    for fname, src_path in sorted(effective_reg_files.items()):
        text = src_path.read_text(encoding="utf-8-sig", errors="replace")
        blocks = _split_top_level_blocks(text)
        out_parts = [f"# MPE 867: Tier-Shifted Geographical Regions (from {fname})", ""]
        for rkey, btext in blocks:
            rewritten, sc, dc = _shift_geographical_region_block(
                rkey, btext, mpe_to_shifted, titles
            )
            out_parts.append(rewritten)
            out_parts.append("")
            total_regions += 1
            total_shifted += sc
            total_dropped += dc
        (out_reg_dir / fname).write_text("\n".join(out_parts), encoding="utf-8-sig")
        files_written.append(fname)

    # Guarantee 100% graphical region coverage (0 uncovered landable provinces, 0 overlaps):
    # Find any c_ counties missing from all graphical_* regions and inject them into their
    # nearest ancestor/sibling's graphical_* region in geographical_region.txt.
    graphical_fallback_added = 0
    geo_main = out_reg_dir / "geographical_region.txt"
    if geo_main.is_file():
        def _provs_of(tk: str) -> set[int]:
            obj = titles.get(tk)
            if not obj:
                return set()
            if obj["tier"] == "c":
                return {int(obj["province_id"])}
            out_p: set[int] = set()
            for ch in children_by_parent.get(tk, []):
                out_p |= _provs_of(ch)
            return out_p

        parsed_regs: dict[str, Block] = {}
        for p in sorted(out_reg_dir.glob("*.txt")):
            blk = parse_text(p.read_text(encoding="utf-8-sig"), p.name)
            for ent in blk.entries:
                if ent.key and isinstance(ent.value, Block):
                    parsed_regs[ent.key] = ent.value

        memo_rp: dict[str, set[int]] = {}
        def _reg_provs(rk: str, stack: tuple[str, ...] = ()) -> set[int]:
            if rk in memo_rp:
                return memo_rp[rk]
            if rk in stack or rk not in parsed_regs:
                return set()
            b = parsed_regs[rk]
            res: set[int] = set()
            for fld in ("hegemonies", "empires", "kingdoms", "duchies", "counties"):
                fb = b.get(fld)
                if isinstance(fb, Block):
                    for e2 in fb.entries:
                        if e2.key is None and isinstance(e2.value, str):
                            res |= _provs_of(e2.value)
            pb = b.get("provinces")
            if isinstance(pb, Block):
                for e2 in pb.entries:
                    if e2.key is None and isinstance(e2.value, str) and e2.value.isdigit():
                        res.add(int(e2.value))
            rb = b.get("regions")
            if isinstance(rb, Block):
                for e2 in rb.entries:
                    if e2.key is None and isinstance(e2.value, str):
                        res |= _reg_provs(e2.value, stack + (rk,))
            memo_rp[rk] = res
            return res

        prov_to_g: dict[int, str] = {}
        for rk, b in parsed_regs.items():
            if b.get("graphical") == "yes":
                for pid in _reg_provs(rk):
                    prov_to_g.setdefault(pid, rk)

        macro_default_g = {
            "western_europe": "graphical_western",
            "central_northern_europe": "graphical_western",
            "eastern_europe_steppe": "graphical_steppe",
            "mediterranean_mena": "graphical_mena",
            "india": "graphical_india",
            "east_se_asia": "graphical_east_asia",
            "africa": "graphical_mena",
        }

        # Precompute dominant graphical region per ancestor title
        anc_g: dict[str, str] = {}
        for tk, obj in titles.items():
            if obj["tier"] == "c":
                g = prov_to_g.get(int(obj["province_id"]))
                if g:
                    p_anc = obj.get("parent")
                    while p_anc:
                        anc_g.setdefault(p_anc, g)
                        p_anc = (titles.get(p_anc) or {}).get("parent")

        add_by_g: dict[str, list[str]] = defaultdict(list)
        for tk, obj in sorted(titles.items()):
            if obj["tier"] != "c":
                continue
            pid = int(obj["province_id"])
            if pid in prov_to_g:
                continue
            chosen_g: str | None = None
            p_anc = obj.get("parent")
            while p_anc and not chosen_g:
                chosen_g = anc_g.get(p_anc)
                p_anc = (titles.get(p_anc) or {}).get("parent")
            if not chosen_g:
                chosen_g = macro_default_g.get(title_region.get(tk, ""), "graphical_western")
            add_by_g[chosen_g].append(tk)
            graphical_fallback_added += 1

        if add_by_g:
            # Also inject uncovered c_ counties into their corresponding world_* region so
            # pool_repopulate_local_flavor (which checks world_* rather than graphical_*) matches 100% of rulers.
            g_to_world = {
                "graphical_western": "world_europe_west_germania",
                "graphical_mediterranean": "world_europe_south_italy",
                "graphical_mena": "world_middle_east_arabia",
                "graphical_india": "world_india_bengal",
                "graphical_steppe": "world_steppe_central",
                "graphical_siberia": "world_siberia",
                "graphical_east_asia": "world_asia_china",
            }
            geo_txt = geo_main.read_text(encoding="utf-8-sig")
            for g_key, c_list in sorted(add_by_g.items()):
                c_lines = ["\tcounties = {"]
                for idx in range(0, len(c_list), 6):
                    c_lines.append("\t\t" + " ".join(c_list[idx : idx + 6]))
                c_lines.append("\t}")
                inject = "\n" + "\n".join(c_lines)

                # Inject into the child world_* region (which is already included by g_key),
                # covering BOTH world_* (for pool_repopulate_local_flavor) and graphical_* without duplicates.
                target_key = g_to_world.get(g_key, g_key)
                t_re = re.compile(rf"(^{re.escape(target_key)}\s*=\s*\{{.*?)(\n\}})", re.M | re.S)
                geo_txt, n_sub = t_re.subn(rf"\1{inject}\2", geo_txt, count=1)
                if n_sub == 0:
                    graphical_fallback_added -= len(c_list)
            geo_main.write_text(geo_txt, encoding="utf-8-sig")

    # Tier-shift map_data/island_region.txt
    island_src = paths.mpe_base_dir / "map_data" / "island_region.txt"
    island_shifted = 0
    island_dropped = 0
    if island_src.is_file():
        island_txt, island_shifted, island_dropped = _shift_island_region_file(
            island_src, mpe_to_shifted, titles, children_by_parent
        )
        (out_dir / "map_data" / "island_region.txt").write_text(
            island_txt, encoding="utf-8-sig"
        )

    return {
        "region_files_written": files_written,
        "regions_processed": total_regions,
        "title_refs_shifted": total_shifted,
        "title_refs_dropped": total_dropped,
        "graphical_fallback_counties_added": graphical_fallback_added,
        "island_refs_shifted": island_shifted,
        "island_refs_dropped": island_dropped,
    }


if __name__ == "__main__":
    print(json.dumps(generate_geographical_and_island_regions(), indent=2))
