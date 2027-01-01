"""Synchronize reports/global_867_h_e_audit.json 1:1 with data/provenance/ after patch waves.

Updates counts, capitals, e_children, k_children, parent, english_name, and any newly added
or retired e_ titles so pytest's 1:1 audit parity checks always stay in sync after patches.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from tools.config import MACRO_REGIONS, TRUE_HEGEMONIES, get_paths


def _render_audit_markdown(
    audit: dict[str, Any],
    all_t: dict[str, tuple[str, str, dict[str, Any]]],
) -> str:
    """Render reports/global_867_h_e_audit.md 1:1 from global_867_h_e_audit.json + provenance."""
    bsnap = audit["baseline_snapshot"]
    summary = audit["post_audit_summary"]
    baseline_titles: list[dict[str, Any]] = audit["baseline_titles"]
    revised_titles: list[dict[str, Any]] = audit["revised_titles"]

    # Live per-region counts across all tiers
    reg_counts: dict[str, Counter[str]] = {mr: Counter() for mr in MACRO_REGIONS}
    reg_h_landed: Counter[str] = Counter()
    reg_h_titular: Counter[str] = Counter()
    continuity_total = 0
    for _, (mr, _, v) in all_t.items():
        tier = v.get("tier")
        reg_counts[mr][tier] += 1
        if tier == "h":
            if v.get("is_titular"):
                reg_h_titular[mr] += 1
            else:
                reg_h_landed[mr] += 1
        if (v.get("based_on") or {}).get("continuity_parent"):
            continuity_total += 1

    base_h_reg = Counter(b["baseline_macro_region"] for b in baseline_titles if b["tier"] == "h")
    base_e_reg = Counter(b["baseline_macro_region"] for b in baseline_titles if b["tier"] == "e")

    tot_h = summary["total_h"]
    tot_e = summary["total_e"]
    tot_h_landed = sum(reg_h_landed.values())
    tot_h_titular = sum(reg_h_titular.values())
    tot_k = sum(reg_counts[mr]["k"] for mr in MACRO_REGIONS)
    tot_d = sum(reg_counts[mr]["d"] for mr in MACRO_REGIONS)
    tot_c = sum(reg_counts[mr]["c"] for mr in MACRO_REGIONS)

    lines: list[str] = [
        "# Global 867 CE `h_` / `e_` Historical Audit & Provenance Report",
        "",
        f"- **Start Date Horizon:** `{audit.get('start_date', '867-01-01')}` (1 January 867 CE)",
        f"- **Baseline Source:** `{bsnap.get('source', 'patches/macro_h_e_skeleton.json')}` (`{bsnap['total_h']}` `h_` + `{bsnap['total_e']}` `e_` = `{bsnap['total_h'] + bsnap['total_e']}` baseline titles, `{bsnap['landable_provinces_total']:,}` landable `c_` provinces)",
        f"- **Post-Audit Totals:** `{tot_h}` `h_` (`{tot_h_landed}` landed + `{tot_h_titular}` titular, `{len(TRUE_HEGEMONIES)}` true hegemonies) + `{tot_e}` `e_` (`{summary.get('orphan_e', 0)}` orphan `e_`), `{tot_k:,}` `k_`, `{tot_d:,}` `d_`, `{tot_c:,}` landable `c_` provinces (`{continuity_total}` titles with `continuity_parent`)",
        "",
        "## 1. Executive Summary",
        "",
        "### 1.1 Macro-Region Reconciliation Summary",
        "",
        "| Macro-Region | Baseline `h_` | Baseline `e_` | Post-Audit `h_` (Landed / Titular) | Post-Audit `e_` | Post-Audit `k_` | Post-Audit `d_` | Post-Audit `c_` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for mr in MACRO_REGIONS:
        h_tot = reg_counts[mr]["h"]
        lines.append(
            f"| `{mr}` | {base_h_reg[mr]} | {base_e_reg[mr]} | "
            f"{h_tot} ({reg_h_landed[mr]} / {reg_h_titular[mr]}) | "
            f"{reg_counts[mr]['e']} | {reg_counts[mr]['k']} | {reg_counts[mr]['d']} | {reg_counts[mr]['c']} |"
        )
    lines.append(
        f"| **Global Total** | **{bsnap['total_h']}** | **{bsnap['total_e']}** | "
        f"**{tot_h} ({tot_h_landed} / {tot_h_titular})** | **{tot_e}** | **{tot_k}** | **{tot_d}** | **{tot_c}** |"
    )

    # 1.2 Baseline Disposition Breakdown
    disp_h = Counter(b["disposition"] for b in baseline_titles if b["tier"] == "h")
    disp_e = Counter(b["disposition"] for b in baseline_titles if b["tier"] == "e")
    all_disps = sorted(set(disp_h.keys()) | set(disp_e.keys()))
    lines += [
        "",
        f"### 1.2 Baseline Disposition Breakdown (`{bsnap['total_h']} h_` + `{bsnap['total_e']} e_` = `{len(baseline_titles)}`)",
        "",
        "| Disposition | `h_` Count | `e_` Count | Total |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for dname in all_disps:
        lines.append(f"| `{dname}` | {disp_h[dname]} | {disp_e[dname]} | {disp_h[dname] + disp_e[dname]} |")
    lines.append(f"| **Total** | **{bsnap['total_h']}** | **{bsnap['total_e']}** | **{len(baseline_titles)}** |")

    # 2. R3 Locked-In Hegemony Verification
    rev_by_key = {r["key"]: r for r in revised_titles}
    locked_keys = sorted(TRUE_HEGEMONIES) + [
        "h_zhongyuan",
        "h_yongliang",
        "h_jingyang",
        "h_liangyi",
        "h_lingnan",
    ]
    lines += [
        "",
        "## 2. R3 Locked-In Hegemony Verification",
        "",
        "| Key | Macro-Region | `is_titular` | `is_true_hegemony` | Children | Status |",
        "| :--- | :--- | :---: | :---: | :---: | :--- |",
    ]
    for lk in locked_keys:
        r = rev_by_key.get(lk)
        if not r:
            continue
        if lk == "h_china":
            cnt = r["counts"]
            ch_str = f"`{len(r['e_children'])}` `e_`"
            st_str = f"Locked de jure flattened true hegemony (`k_={cnt['k']}`, `d_={cnt['d']}`, `c_={cnt['c']}`)"
        elif r["is_true_hegemony"]:
            ch_str = "`0`"
            st_str = "Locked titular super-hegemony"
        else:
            ch_str = "`0`"
            st_str = "Locked Chinese division-era titular `h_`"
        lines.append(
            f"| `{lk}` | `{r['macro_region']}` | `{r['is_titular']}` | `{r['is_true_hegemony']}` | {ch_str} | {st_str} |"
        )

    # 3. Complete Baseline Disposition Register
    lines += [
        "",
        f"## 3. Complete Baseline Disposition Register (`{bsnap['total_h']} h_` + `{bsnap['total_e']} e_` = `{len(baseline_titles)}`)",
        "",
        "| # | Baseline Key | Tier | Baseline Region | Disposition | Target Key(s) | Target Region(s) | 867 Rationale |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |",
    ]
    for idx, b in enumerate(baseline_titles, 1):
        tkeys = ", ".join(f"`{k}`" for k in (b.get("target_keys") or [])) or "—"
        tregs = ", ".join(f"`{m}`" for m in (b.get("target_macro_regions") or [])) or "—"
        rat = str(b.get("rationale_867") or "").replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| {idx} | `{b['baseline_key']}` | `{b['tier']}` | `{b['baseline_macro_region']}` | "
            f"`{b['disposition']}` | {tkeys} | {tregs} | {rat} |"
        )

    # 4. Complete Post-Audit Revised Titles Register
    lines += [
        "",
        f"## 4. Complete Post-Audit Revised Titles Register (`{tot_h} h_` + `{tot_e} e_` = `{tot_h + tot_e}`)",
    ]
    h_by_mr: dict[str, list[dict[str, Any]]] = {mr: [] for mr in MACRO_REGIONS}
    for r in revised_titles:
        if r["tier"] == "h":
            h_by_mr[r["macro_region"]].append(r)

    for mr in MACRO_REGIONS:
        lines += ["", f"### 4.{MACRO_REGIONS.index(mr) + 1} `{mr}`", ""]
        for hr in sorted(h_by_mr[mr], key=lambda x: x["key"]):
            hc = hr["counts"]
            if hr["is_titular"]:
                lines.append(
                    f"- **`{hr['key']}`** — {hr['english_name']} (`{hr['file']}`, titular, `is_true_hegemony={hr['is_true_hegemony']}`)"
                )
            else:
                lines.append(
                    f"- **`{hr['key']}`** — {hr['english_name']} (`{hr['file']}`, origin=`{hr['origin']}`, capital=`{hr['capital']}`, `e_={len(hr['e_children'])}`, `k_={hc['k']}`, `d_={hc['d']}`, `c_={hc['c']}`)"
                )
                for ek in sorted(hr["e_children"]):
                    er = rev_by_key.get(ek)
                    if not er:
                        continue
                    ec = er["counts"]
                    klist = ", ".join(f"`{kk}`" for kk in er["k_children"])
                    lines.append(
                        f"  - **`{ek}`** — {er['english_name']} (origin=`{er['origin']}`, capital=`{er['capital']}`, `k_={ec['k']}`, `d_={ec['d']}`, `c_={ec['c']}`): {klist}"
                    )
        # Standalone titular e_ titles (e.g. e_chrysanthemum_throne) in this macro-region
        for er in sorted(
            (r for r in revised_titles if r["tier"] == "e" and r["macro_region"] == mr and r.get("parent") is None),
            key=lambda x: x["key"],
        ):
            lines.append(
                f"- **`{er['key']}`** — {er['english_name']} (`{er['file']}`, titular `e_`, capital=`{er['capital']}`)"
            )

    return "\n".join(lines) + "\n"


def sync_global_audit() -> dict[str, int]:
    paths = get_paths()
    prov_root = paths.provenance_dir
    audit_path = paths.reports_dir / "global_867_h_e_audit.json"

    all_t: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for p in sorted(prov_root.rglob("*.json")):
        if p.name == "region_manifest.json":
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        mr = doc["macro_region"]
        rel = str(p.relative_to(prov_root))
        for k, v in (doc.get("titles") or {}).items():
            all_t[k] = (mr, rel, v)

    def count_desc(tkey: str) -> dict[str, int]:
        k_c = d_c = c_c = 0
        stack = list(all_t[tkey][2].get("children") or [])
        while stack:
            cur = stack.pop()
            if cur not in all_t:
                continue
            ct = all_t[cur][2].get("tier")
            if ct == "k":
                k_c += 1
            elif ct == "d":
                d_c += 1
            elif ct == "c":
                c_c += 1
            stack.extend(all_t[cur][2].get("children") or [])
        return {"k": k_c, "d": d_c, "c": c_c}

    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    prov_he = {k: v for k, v in all_t.items() if v[2].get("tier") in ("h", "e")}
    rev_map: dict[str, dict[str, Any]] = {
        r["key"]: r for r in audit["revised_titles"] if r["key"] in prov_he
    }

    # Index baseline entries by their current target_keys for linking new e_ titles
    baseline_by_target: dict[str, dict[str, Any]] = {}
    for b in audit["baseline_titles"]:
        b["target_keys"] = [tk for tk in (b.get("target_keys") or []) if tk in prov_he]
        for tk in b["target_keys"]:
            baseline_by_target.setdefault(tk, b)

    added = 0
    for k, (mr, rel, v) in sorted(prov_he.items()):
        tier = v["tier"]
        if k in rev_map:
            r = rev_map[k]
            r["macro_region"] = mr
            r["file"] = rel
            r["parent"] = v.get("parent")
            r["capital"] = v.get("capital")
            r["english_name"] = v.get("english_name")
            r["is_titular"] = bool(v.get("is_titular", False))
            r["is_true_hegemony"] = bool(v.get("is_true_hegemony", False))
            r["counts"] = count_desc(k)
            if tier == "h":
                r["e_children"] = list(v.get("children") or [])
                r["k_children"] = []
            else:
                r["e_children"] = []
                r["k_children"] = list(v.get("children") or [])
        else:
            bo = v.get("based_on") or {}
            cp = bo.get("continuity_parent")
            parent_b = baseline_by_target.get(cp) if isinstance(cp, str) else None
            if parent_b is None:
                parent_b = baseline_by_target.get(v.get("parent") or "")
            derived = [parent_b["baseline_key"]] if parent_b else [k]
            if parent_b and k not in parent_b["target_keys"]:
                parent_b["target_keys"].append(k)
            rev_map[k] = {
                "key": k,
                "tier": tier,
                "macro_region": mr,
                "file": rel,
                "parent": v.get("parent"),
                "capital": v.get("capital"),
                "english_name": v.get("english_name"),
                "is_titular": bool(v.get("is_titular", False)),
                "is_true_hegemony": bool(v.get("is_true_hegemony", False)),
                "origin": "newly_composed",
                "derived_from_baseline": derived,
                "e_children": list(v.get("children") or []) if tier == "h" else [],
                "k_children": list(v.get("children") or []) if tier == "e" else [],
                "counts": count_desc(k),
                "rationale_867": bo.get("notes") or bo.get("historical_entity") or f"867 {k}",
            }
            added += 1

    audit["revised_titles"] = sorted(
        rev_map.values(), key=lambda r: (0 if r["tier"] == "h" else 1, r["key"])
    )
    audit["post_audit_summary"]["total_h"] = sum(
        1 for r in audit["revised_titles"] if r["tier"] == "h"
    )
    audit["post_audit_summary"]["total_e"] = sum(
        1 for r in audit["revised_titles"] if r["tier"] == "e"
    )
    audit["post_audit_summary"]["dispositions_h"] = dict(
        Counter(b["disposition"] for b in audit["baseline_titles"] if b["tier"] == "h")
    )
    audit["post_audit_summary"]["dispositions_e"] = dict(
        Counter(b["disposition"] for b in audit["baseline_titles"] if b["tier"] == "e")
    )
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = paths.reports_dir / "global_867_h_e_audit.md"
    md_path.write_text(_render_audit_markdown(audit, all_t), encoding="utf-8")

    return {
        "total_h": audit["post_audit_summary"]["total_h"],
        "total_e": audit["post_audit_summary"]["total_e"],
        "newly_added": added,
    }


if __name__ == "__main__":
    print(json.dumps(sync_global_audit(), indent=2))
    sys.exit(0)
