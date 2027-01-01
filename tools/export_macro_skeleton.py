"""Export the global top-down h_ -> e_ skeleton from data/provenance/ for 867 macro review.

Generates:
- patches/macro_h_e_skeleton.json (compact machine-readable summary for Gemini Web or local review)
- patches/macro_h_e_skeleton.md   (human-readable table grouped by macro-region)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from tools.config import MACRO_REGIONS, get_paths


def export_macro_skeleton(provenance_dir: Path, out_json: Path, out_md: Path) -> dict[str, Any]:
    all_titles: dict[str, tuple[str, str, dict[str, Any]]] = {}  # key -> (macro_region, rel_file, obj)

    for json_path in sorted(provenance_dir.rglob("*.json")):
        if json_path.name == "region_manifest.json":
            continue
        doc = json.loads(json_path.read_text(encoding="utf-8"))
        mr = doc.get("macro_region", "unknown")
        rel = str(json_path.relative_to(provenance_dir))
        for tkey, tobj in (doc.get("titles") or {}).items():
            all_titles[tkey] = (mr, rel, tobj)

    # Precompute descendant counts (k, d, c)
    def count_desc(tkey: str) -> tuple[int, int, int]:
        _, _, obj = all_titles[tkey]
        k_cnt = d_cnt = c_cnt = 0
        stack = list(obj.get("children") or [])
        while stack:
            cur = stack.pop()
            if cur not in all_titles:
                continue
            tier = all_titles[cur][2].get("tier")
            if tier == "k":
                k_cnt += 1
            elif tier == "d":
                d_cnt += 1
            elif tier == "c":
                c_cnt += 1
            stack.extend(all_titles[cur][2].get("children") or [])
        return k_cnt, d_cnt, c_cnt

    # Collect e_ titles grouped by parent h_
    e_by_h: dict[str | None, list[str]] = {}
    for tkey, (_, _, obj) in all_titles.items():
        if obj.get("tier") == "e":
            e_by_h.setdefault(obj.get("parent"), []).append(tkey)
    for lst in e_by_h.values():
        lst.sort()

    by_region: dict[str, list[dict[str, Any]]] = {mr: [] for mr in MACRO_REGIONS}
    total_h = 0
    total_e = 0

    for tkey in sorted(all_titles):
        mr, rel, obj = all_titles[tkey]
        if obj.get("tier") != "h":
            continue
        total_h += 1
        hk, hd, hc = count_desc(tkey)
        e_entries: list[dict[str, Any]] = []
        for ekey in e_by_h.get(tkey, []):
            total_e += 1
            _, _, eobj = all_titles[ekey]
            ek, ed, ec = count_desc(ekey)
            e_entries.append(
                {
                    "key": ekey,
                    "english_name": eobj.get("english_name"),
                    "capital": eobj.get("capital"),
                    "is_titular": bool(eobj.get("is_titular", False)),
                    "counts": {"k": ek, "d": ed, "c": ec},
                    "k_children": list(eobj.get("children") or []),
                    "based_on_mpe": (eobj.get("based_on") or {}).get("mpe_titles", []),
                    "historical_entity": (eobj.get("based_on") or {}).get("historical_entity", ""),
                }
            )

        by_region.setdefault(mr, []).append(
            {
                "key": tkey,
                "file": rel,
                "english_name": obj.get("english_name"),
                "capital": obj.get("capital"),
                "is_titular": bool(obj.get("is_titular", False)),
                "is_true_hegemony": bool(obj.get("is_true_hegemony", False)),
                "counts": {"e": len(e_entries), "k": hk, "d": hd, "c": hc},
                "based_on_mpe": (obj.get("based_on") or {}).get("mpe_titles", []),
                "historical_entity": (obj.get("based_on") or {}).get("historical_entity", ""),
                "kingdoms": e_entries,
            }
        )

    # Catch any non-titular orphan e_ with parent=None (titular figureheads like e_chrysanthemum_throne are not orphans)
    orphan_e = []
    titular_e = []
    for ekey in e_by_h.get(None, []):
        total_e += 1
        mr, rel, eobj = all_titles[ekey]
        ek, ed, ec = count_desc(ekey)
        entry = {
            "key": ekey,
            "macro_region": mr,
            "file": rel,
            "english_name": eobj.get("english_name"),
            "is_titular": bool(eobj.get("is_titular", False)),
            "counts": {"k": ek, "d": ed, "c": ec},
            "k_children": list(eobj.get("children") or []),
        }
        if eobj.get("is_titular"):
            titular_e.append(entry)
        else:
            orphan_e.append(entry)

    payload = {
        "schema_version": "1.0",
        "start_date": "867-01-01",
        "summary": {"total_h": total_h, "total_e": total_e, "orphan_e": len(orphan_e), "titular_e": len(titular_e)},
        "macro_regions": by_region,
        "titular_e_titles": titular_e,
        "orphan_e_titles": orphan_e,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build readable Markdown overview
    lines = [
        "# Global Top-Down 867 Skeleton (`h_` → `e_`)",
        "",
        f"- **Total `h_` (Empires / Hegemonies):** {total_h}",
        f"- **Total `e_` (Shifted Kingdoms):** {total_e}",
        f"- **Orphan / Titular `e_` (no parent `h_`):** {len(orphan_e)}",
        "",
    ]
    for mr, h_list in by_region.items():
        lines.append(f"## {mr} ({len(h_list)} `h_` titles)")
        lines.append("")
        for h in h_list:
            flags = []
            if h["is_true_hegemony"]:
                flags.append("TRUE HEGEMONY")
            if h["is_titular"]:
                flags.append("TITULAR")
            flag_str = f" `{' | '.join(flags)}`" if flags else ""
            c = h["counts"]
            lines.append(
                f"### `{h['key']}` — {h['english_name']}{flag_str} "
                f"({c['e']} `e_`, {c['k']} `k_`, {c['d']} `d_`, {c['c']} `c_`)"
            )
            if h["kingdoms"]:
                lines.append("")
                lines.append("| `e_` Key | Name | `k_` | `d_` | `c_` | Capital | Constituent `k_` |")
                lines.append("| :--- | :--- | :---: | :---: | :---: | :--- | :--- |")
                for e in h["kingdoms"]:
                    ec = e["counts"]
                    k_list = ", ".join(e["k_children"][:8]) + ("…" if len(e["k_children"]) > 8 else "")
                    lines.append(
                        f"| `{e['key']}` | {e['english_name']} | {ec['k']} | {ec['d']} | {ec['c']} | `{e['capital'] or '—'}` | {k_list} |"
                    )
            lines.append("")

    if orphan_e:
        lines.append(f"## Orphan / Titular `e_` Titles ({len(orphan_e)})")
        lines.append("")
        for e in orphan_e:
            lines.append(f"- `{e['key']}` ({e['english_name']}, `{e['macro_region']}`, titular={e['is_titular']}, c={e['counts']['c']})")
        lines.append("")

    out_md.write_text("\n".join(lines), encoding="utf-8")
    return payload["summary"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export global h_ -> e_ skeleton for top-down 867 review.")
    parser.add_argument("--out-json", type=Path, default=Path("patches/macro_h_e_skeleton.json"))
    parser.add_argument("--out-md", type=Path, default=Path("patches/macro_h_e_skeleton.md"))
    args = parser.parse_args(argv)

    paths = get_paths()
    summary = export_macro_skeleton(paths.provenance_dir, args.out_json, args.out_md)
    print(f"Exported macro skeleton: {json.dumps(summary)} -> {args.out_json}, {args.out_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
