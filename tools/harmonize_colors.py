"""Deterministic HSV color harmonization pass for data/provenance/**/*.json.

Ensures cohesive CK3-style cartographic palettes across all tiers:
- Preserves authentic MPE 1.21.2 colors for h_ / e_ / k_ / d_ where they harmonize with
  their parent tier (replacing k_audits placeholder colors such as [180, 130, 110] or
  [140, 140, 140]).
- Derives distinct, harmonious HSV variations for sibling k_ under e_, d_ under k_,
  and c_ under d_ so neighboring titles are always readable while staying in their
  parent's color family.
"""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.map_pipeline.build_map_data import _parse_color
from tools.paradox_parser import Block, parse_file

TITLE_PREFIXES = ("h_", "e_", "k_", "d_", "c_", "b_")
MIN_TITLE_LUMA = 55.0
MAX_BOOST_CHANNEL = 180.0

# Known generic/placeholder RGB triplets from legacy k_audits / migration scripts
PLACEHOLDER_COLORS: frozenset[tuple[int, int, int]] = frozenset(
    {
        (128, 128, 128),
        (140, 140, 140),
        (160, 120, 80),
        (180, 130, 110),
        (140, 90, 8),
        (140, 90, 5),
        (100, 100, 100),
    }
)


def _load_mpe_colors(landed_titles_dir: Path) -> dict[str, tuple[int, int, int]]:
    colors: dict[str, tuple[int, int, int]] = {}

    def walk(block: Block) -> None:
        for entry in block.entries:
            if entry.key is None or not isinstance(entry.value, Block):
                continue
            if not entry.key.startswith(TITLE_PREFIXES):
                continue
            if entry.value.has("color"):
                rgb = _parse_color(entry.value)
                colors[entry.key] = (rgb[0], rgb[1], rgb[2])
            walk(entry.value)

    for txt in sorted(landed_titles_dir.glob("*.txt")):
        walk(parse_file(txt))
    return colors


def _rgb_to_hsv(rgb: list[int] | tuple[int, int, int]) -> tuple[float, float, float]:
    return colorsys.rgb_to_hsv(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)


def _ensure_min_luminance(rgb: list[int] | tuple[int, int, int]) -> list[int]:
    """Lift overly dark RGB colors to at least MIN_TITLE_LUMA while preserving hue."""
    r, g, b = float(rgb[0]), float(rgb[1]), float(rgb[2])
    cur = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if cur >= MIN_TITLE_LUMA:
        return [int(rgb[0]), int(rgb[1]), int(rgb[2])]
    if cur < 1e-3:
        v = int(round(MIN_TITLE_LUMA))
        return [v, v, v]
    max_c = max(r, g, b)
    scale = min(MIN_TITLE_LUMA / cur, MAX_BOOST_CHANNEL / max_c)
    r *= scale
    g *= scale
    b *= scale
    cur2 = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if cur2 < MIN_TITLE_LUMA:
        t = (MIN_TITLE_LUMA - cur2) / (255.0 - cur2)
        r += (255.0 - r) * t
        g += (255.0 - g) * t
        b += (255.0 - b) * t
    return [int(round(r)), int(round(g)), int(round(b))]


def _hsv_to_rgb(h: float, s: float, v: float) -> list[int]:
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.08, min(0.95, s)), max(0.22, min(0.92, v)))
    return _ensure_min_luminance([int(round(r * 255)), int(round(g * 255)), int(round(b * 255))])


def _hue_distance(h1: float, h2: float) -> float:
    d = abs((h1 % 1.0) - (h2 % 1.0))
    return min(d, 1.0 - d)


def _deterministic_unit(key: str, salt: str) -> float:
    """Return a deterministic float in [-1.0, 1.0] from (key, salt)."""
    digest = hashlib.blake2b(f"{salt}:{key}".encode("utf-8"), digest_size=4).digest()
    val = int.from_bytes(digest, "big") / 0xFFFFFFFF
    return val * 2.0 - 1.0


def _derive_child_color(
    parent_rgb: list[int] | tuple[int, int, int],
    child_key: str,
    sibling_index: int,
    sibling_count: int,
    hue_spread: float,
    sat_spread: float,
    val_spread: float,
) -> list[int]:
    ph, ps, pv = _rgb_to_hsv(parent_rgb)
    # Spread siblings evenly using golden ratio phase + deterministic jitter
    phi = 0.61803398875
    phase = ((sibling_index * phi) % 1.0) * 2.0 - 1.0 if sibling_count > 1 else 0.0
    h_off = phase * hue_spread + _deterministic_unit(child_key, "h") * (hue_spread * 0.25)
    s_off = _deterministic_unit(child_key, "s") * sat_spread
    v_off = _deterministic_unit(child_key, "v") * val_spread
    return _hsv_to_rgb(ph + h_off, ps + s_off, pv + v_off)


def _rgb_dist_sq(a: list[int] | tuple[int, int, int], b: list[int] | tuple[int, int, int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def _pick_contrasting_color(
    parent_rgb: list[int] | tuple[int, int, int],
    child_key: str,
    used_colors: list[list[int]],
    hue_spread: float,
    sat_spread: float,
    val_spread: float,
) -> list[int]:
    """Choose a harmonious HSV variation of parent_rgb that maximizes contrast against used_colors."""
    ph, ps, pv = _rgb_to_hsv(parent_rgb)
    # Deterministic candidate offsets staying within parent's color family
    candidates: list[list[int]] = []
    h_steps = (-1.0, -0.5, 0.0, 0.5, 1.0)
    s_steps = (-1.0, -0.35, 0.35, 1.0)
    v_steps = (-1.0, -0.45, 0.0, 0.45, 1.0)
    jitter = _deterministic_unit(child_key, "ring") * 0.15
    for hs in h_steps:
        for ss in s_steps:
            for vs in v_steps:
                candidates.append(
                    _hsv_to_rgb(
                        ph + (hs + jitter) * hue_spread,
                        ps + ss * sat_spread,
                        pv + vs * val_spread,
                    )
                )

    best = candidates[0]
    best_min_dist = -1
    for cand in candidates:
        min_d = min((_rgb_dist_sq(cand, u) for u in used_colors), default=999999)
        if min_d > best_min_dist:
            best_min_dist = min_d
            best = cand
    return best


def harmonize_provenance_colors(provenance_dir: Path, mpe_landed_titles_dir: Path) -> dict[str, int]:
    mpe_colors = _load_mpe_colors(mpe_landed_titles_dir)

    # Load all regional provenance files into memory so cross-file parent lookups work
    file_docs: dict[Path, dict[str, Any]] = {}
    all_titles: dict[str, tuple[Path, dict[str, Any]]] = {}

    for json_path in sorted(provenance_dir.rglob("*.json")):
        if json_path.name == "region_manifest.json":
            continue
        doc = json.loads(json_path.read_text(encoding="utf-8"))
        file_docs[json_path] = doc
        for tkey, tobj in (doc.get("titles") or {}).items():
            all_titles[tkey] = (json_path, tobj)

    # Build sibling index map by parent
    children_by_parent: dict[str | None, list[str]] = {}
    for tkey, (_, tobj) in all_titles.items():
        children_by_parent.setdefault(tobj.get("parent"), []).append(tkey)
    for sibs in children_by_parent.values():
        sibs.sort()

    changed_by_tier = {"h": 0, "e": 0, "k": 0, "d": 0, "c": 0}

    def get_mpe_source_color(tobj: dict[str, Any]) -> tuple[int, int, int] | None:
        mpe_list = (tobj.get("based_on") or {}).get("mpe_titles") or []
        for mk in mpe_list:
            if mk in mpe_colors and mpe_colors[mk] not in PLACEHOLDER_COLORS:
                return mpe_colors[mk]
        return None

    # Process top-down: h -> e -> k -> d -> c
    for tier in ("h", "e", "k", "d", "c"):
        for tkey, (_, tobj) in all_titles.items():
            if tobj.get("tier") != tier:
                continue

            old_color = list(tobj.get("color") or [140, 140, 140])
            old_tuple = (old_color[0], old_color[1], old_color[2])
            parent_key = tobj.get("parent")
            parent_rgb = (
                all_titles[parent_key][1]["color"]
                if parent_key and parent_key in all_titles
                else None
            )
            mpe_src = get_mpe_source_color(tobj)
            sibs = children_by_parent.get(parent_key, [tkey])
            sib_idx = sibs.index(tkey)
            sib_cnt = len(sibs)

            new_color: list[int]

            if tier == "h":
                if mpe_src is not None:
                    new_color = list(mpe_src)
                elif old_tuple not in PLACEHOLDER_COLORS:
                    new_color = old_color
                else:
                    new_color = _derive_child_color([140, 110, 80], tkey, sib_idx, sib_cnt, 0.45, 0.25, 0.15)

            elif tier == "e":
                if mpe_src is not None:
                    new_color = list(mpe_src)
                elif old_tuple not in PLACEHOLDER_COLORS:
                    new_color = old_color
                elif parent_rgb is not None:
                    new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.06, 0.12, 0.12)
                else:
                    new_color = old_color

            elif tier == "k":
                if mpe_src is not None and parent_rgb is not None:
                    mh, ms, _ = _rgb_to_hsv(mpe_src)
                    ph, ps, _ = _rgb_to_hsv(parent_rgb)
                    if ms < 0.18 or ps < 0.18 or _hue_distance(mh, ph) <= 0.14:
                        new_color = list(mpe_src)
                    else:
                        new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.045, 0.12, 0.14)
                elif mpe_src is not None:
                    new_color = list(mpe_src)
                elif parent_rgb is not None:
                    new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.045, 0.12, 0.14)
                else:
                    new_color = old_color

            elif tier == "d":
                # Prefer authentic MPE color ONLY if it harmonizes with parent k_ (fixes d_boussac!)
                if mpe_src is not None and parent_rgb is not None:
                    mh, ms, _ = _rgb_to_hsv(mpe_src)
                    ph, ps, _ = _rgb_to_hsv(parent_rgb)
                    if ms < 0.18 or ps < 0.18 or _hue_distance(mh, ph) <= 0.11:
                        new_color = list(mpe_src)
                    else:
                        new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.035, 0.12, 0.15)
                elif parent_rgb is not None:
                    new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.035, 0.12, 0.15)
                elif mpe_src is not None:
                    new_color = list(mpe_src)
                else:
                    new_color = old_color

            else:  # tier == "c"
                if parent_rgb is not None:
                    new_color = _derive_child_color(parent_rgb, tkey, sib_idx, sib_cnt, 0.02, 0.09, 0.12)
                else:
                    new_color = old_color

            new_color = _ensure_min_luminance(new_color)

            if new_color != old_color:
                tobj["color"] = new_color
                changed_by_tier[tier] += 1

        # Sibling contrast pass: ensure no two siblings under the same parent share identical/near-identical RGB
        min_dist_by_tier = {"h": 36, "e": 34, "k": 32, "d": 28, "c": 22}
        spreads_by_tier = {
            "h": (0.12, 0.20, 0.20),
            "e": (0.07, 0.18, 0.18),
            "k": (0.055, 0.18, 0.20),
            "d": (0.045, 0.18, 0.22),
            "c": (0.03, 0.14, 0.18),
        }
        min_dist_sq = min_dist_by_tier[tier] ** 2
        h_sp, s_sp, v_sp = spreads_by_tier[tier]

        for parent_key, sibs in children_by_parent.items():
            tier_sibs = [sk for sk in sibs if all_titles[sk][1].get("tier") == tier]
            if len(tier_sibs) <= 1:
                continue
            parent_rgb = (
                all_titles[parent_key][1]["color"]
                if parent_key and parent_key in all_titles
                else all_titles[tier_sibs[0]][1]["color"]
            )
            used: list[list[int]] = []
            for sk in tier_sibs:
                sobj = all_titles[sk][1]
                cur = list(sobj["color"])
                too_close = any(_rgb_dist_sq(cur, u) < min_dist_sq for u in used)
                if too_close:
                    cur = _pick_contrasting_color(parent_rgb, sk, used, h_sp, s_sp, v_sp)
                    if cur != sobj["color"]:
                        sobj["color"] = cur
                        changed_by_tier[tier] += 1
                used.append(cur)

    # Write updated files back cleanly
    for json_path, doc in file_docs.items():
        json_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return changed_by_tier


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Harmonize title colors across data/provenance/.")
    parser.add_argument("--provenance-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    paths = get_paths()
    prov_dir = args.provenance_dir or paths.provenance_dir
    stats = harmonize_provenance_colors(prov_dir, paths.mpe_landed_titles_dir)
    print(f"Color harmonization complete: {json.dumps(stats)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
