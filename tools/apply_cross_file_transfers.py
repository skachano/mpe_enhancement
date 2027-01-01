"""Apply the 19 verified cross-file transfers requested in patches/applied/*.json.

Usage:
    PYTHONPATH=. python3 -m tools.apply_cross_file_transfers --dry-run
    PYTHONPATH=. python3 -m tools.apply_cross_file_transfers
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.validator.validate_provenance import PARENT_TIER_MAP, validate_provenance_directory


@dataclass(frozen=True)
class CrossFileTransfer:
    title_key: str
    src_file: str
    dst_file: str
    dst_parent: str
    rationale: str


# All 19 cross_file_requests from patches/applied/*.json, with 11 target_parent keys
# resolved to their actual existing parent keys in the destination provenance files
# via spatial external_neighbors adjacency.
TRANSFERS: tuple[CrossFileTransfer, ...] = (
    CrossFileTransfer(
        "c_pingzhou",
        "east_se_asia/h_andong.json",
        "east_se_asia/h_china.json",
        "d_pinzhou",
        "In 867 CE, Pingzhou belonged to the Tang Lulong Jiedushi in Hebei Circuit; borders c_anxi_2 and c_lulong in d_pinzhou.",
    ),
    CrossFileTransfer(
        "c_zlatna",
        "eastern_europe_steppe/h_carpathia.json",
        "central_northern_europe/h_west_slavia.json",
        "d_poszony",
        "c_zlatna (Žitný ostrov) has zero internal neighbors in h_carpathia and borders c_guta and c_streda in d_poszony.",
    ),
    CrossFileTransfer(
        "k_syrmia",
        "eastern_europe_steppe/h_carpathia.json",
        "mediterranean_mena/h_byzantium.json",
        "e_bulgaria",
        "In 867 CE Syrmia was under the First Bulgarian Empire and has zero internal links to e_pannonia.",
    ),
    CrossFileTransfer(
        "d_theodoro",
        "eastern_europe_steppe/h_caspian-pontic_steppe.json",
        "mediterranean_mena/h_byzantium.json",
        "k_klimata",
        "Crimean Gothia / Klimata bordered Byzantine Chersonesus and belonged to the Theme of Cherson (c. 841); k_klimata is its key in h_byzantium.",
    ),
    CrossFileTransfer(
        "d_maskut",
        "eastern_europe_steppe/h_caspian-pontic_steppe.json",
        "mediterranean_mena/h_persia.json",
        "k_shirvan",
        "Shabran and southern Maskat lay within the Shirvanshah realm (est. 861) bordering k_shirvan.",
    ),
    CrossFileTransfer(
        "d_louhans",
        "western_europe/h_france.json",
        "central_northern_europe/h_germany.json",
        "k_upper_burgundy",
        "East-of-Saône baronies have zero internal links in h_france and lie in Upper Burgundy east of the 843 Verdun boundary.",
    ),
    CrossFileTransfer(
        "d_narmada",
        "india/h_gauda.json",
        "india/h_pratihara.json",
        "k_anupa",
        "Western Narmada valley borders k_anupa (3 borders) in h_pratihara west of Dahala.",
    ),
    CrossFileTransfer(
        "d_cheb",
        "central_northern_europe/h_germany.json",
        "central_northern_europe/h_west_slavia.json",
        "k_bohemia",
        "Egerland / Ohře basin was Slavic-settled borderland aligned with Bohemia in 867 CE.",
    ),
    CrossFileTransfer(
        "d_aosta",
        "central_northern_europe/h_germany.json",
        "mediterranean_mena/h_italy.json",
        "k_piedmonte",
        "Vallis Augustana (Aosta Valley) lay in the Carolingian Kingdom of Italy in 867 CE; k_piedmonte is its key in h_italy.",
    ),
    CrossFileTransfer(
        "d_guwari",
        "africa/h_guinea.json",
        "africa/h_kanem.json",
        "k_zazzau",
        "3-barony enclave with zero internal links in h_guinea; borders k_zazzau (4 borders) in h_kanem.",
    ),
    CrossFileTransfer(
        "d_caorle",
        "mediterranean_mena/h_italy.json",
        "mediterranean_mena/h_byzantium.json",
        "k_venice",
        "Caorle and Eraclea were core lagoon territories of the Byzantine Duchy of Venice in 867 CE.",
    ),
    CrossFileTransfer(
        "d_kaduna",
        "africa/h_kanem.json",
        "africa/h_guinea.json",
        "k_nupe",
        "c_kaduna has zero internal links in h_kanem and borders h_guinea exclusively; resolves enclave cleanly.",
    ),
    CrossFileTransfer(
        "d_moks",
        "mediterranean_mena/h_persia.json",
        "mediterranean_mena/h_byzantium.json",
        "k_vaspurakan",
        "Mokk (Moks) was an Armenian highland canton directly south of Lake Van inside the Vaspurakan sphere in 867 CE.",
    ),
    CrossFileTransfer(
        "d_burhanpur",
        "india/h_pratihara.json",
        "india/h_deccan.json",
        "k_mulaka",
        "Erandavalli / Burhanpur lies south of the Satpuras in the Tapti valley bordering k_mulaka (7 borders) in Rashtrakuta Deccan.",
    ),
    CrossFileTransfer(
        "d_thalner",
        "india/h_pratihara.json",
        "india/h_deccan.json",
        "k_mulaka",
        "Thalner lies in the western Tapti valley in the Rashtrakuta Deccan sphere; paired with d_burhanpur under k_mulaka.",
    ),
    CrossFileTransfer(
        "c_jakhu",
        "east_se_asia/h_tibet.json",
        "india/h_pratihara.json",
        "d_kuninda",
        "Jakhu Hill lies south of the Himalayan divide in the Kuninda sphere bordering c_kuninda and c_solan.",
    ),
    CrossFileTransfer(
        "d_toksun",
        "eastern_europe_steppe/h_turan.json",
        "eastern_europe_steppe/h_kimakia.json",
        "k_kara_khoja",
        "Turpan depression oases belonged to the Qocho Uyghur Kingdom bordering k_kara_khoja (5 borders) in h_kimakia.",
    ),
    CrossFileTransfer(
        "d_luobupo",
        "eastern_europe_steppe/h_turan.json",
        "east_se_asia/h_china.json",
        "k_guasha",
        "Dunhuang / Yumenguan / Yangguan were administered by Zhang Yichao's Tang Guiyi Circuit bordering k_guasha (4 borders) in h_china.",
    ),
    CrossFileTransfer(
        "d_challykala",
        "eastern_europe_steppe/h_volga-ural.json",
        "eastern_europe_steppe/h_caspian-pontic_steppe.json",
        "k_levedia",
        "Upper Seversky Donets hillforts formed the northern edge of the Saltovo-Mayaki frontier bordering k_levedia (4 borders).",
    ),
)

# Empty wrapper titles to retire after transfers complete.
RETIRE_AFTER_TRANSFER: tuple[tuple[str, str], ...] = (
    ("africa/h_guinea.json", "k_guwari"),
)


def _collect_subtree(titles: dict[str, dict[str, Any]], root_key: str) -> list[str]:
    result: list[str] = []
    stack = [root_key]
    while stack:
        cur = stack.pop()
        result.append(cur)
        stack.extend(titles[cur].get("children") or [])
    return result


def _recompute_children(titles: dict[str, dict[str, Any]]) -> None:
    children_map: dict[str, list[str]] = {k: [] for k in titles}
    for tkey, obj in titles.items():
        p = obj.get("parent")
        if p is not None and p in children_map:
            children_map[p].append(tkey)
    for tkey, obj in titles.items():
        obj["children"] = children_map[tkey]


def apply_transfers(provenance_dir: Path, dry_run: bool = False) -> dict[str, Any]:
    docs: dict[str, dict[str, Any]] = {}
    for p in sorted(provenance_dir.rglob("*.json")):
        if p.name == "region_manifest.json":
            continue
        rel = str(p.relative_to(provenance_dir))
        docs[rel] = json.loads(p.read_text(encoding="utf-8"))

    modified_files: set[str] = set()
    moved_subtrees: list[dict[str, Any]] = []

    for tr in TRANSFERS:
        if tr.src_file not in docs:
            raise ValueError(f"Source file missing: {tr.src_file}")
        if tr.dst_file not in docs:
            raise ValueError(f"Destination file missing: {tr.dst_file}")

        src_titles = docs[tr.src_file]["titles"]
        dst_titles = docs[tr.dst_file]["titles"]

        if tr.title_key not in src_titles:
            raise ValueError(f"Title {tr.title_key!r} not found in {tr.src_file}")
        if tr.dst_parent not in dst_titles:
            raise ValueError(f"Destination parent {tr.dst_parent!r} not found in {tr.dst_file}")

        root_obj = src_titles[tr.title_key]
        expected_parent_tier = PARENT_TIER_MAP.get(root_obj["tier"])
        actual_parent_tier = dst_titles[tr.dst_parent]["tier"]
        if actual_parent_tier != expected_parent_tier:
            raise ValueError(
                f"Tier mismatch for {tr.title_key!r} ({root_obj['tier']}_): "
                f"dst_parent {tr.dst_parent!r} has tier {actual_parent_tier!r}, expected {expected_parent_tier!r}"
            )

        subtree_keys = _collect_subtree(src_titles, tr.title_key)
        for sk in subtree_keys:
            if sk in dst_titles:
                raise ValueError(f"Key collision: {sk!r} already exists in {tr.dst_file}")

        old_parent = root_obj.get("parent")
        # Move subtree entries out of src into dst
        for sk in subtree_keys:
            dst_titles[sk] = src_titles.pop(sk)

        # Reparent root in destination and record provenance note
        dst_titles[tr.title_key]["parent"] = tr.dst_parent
        bo = dict(dst_titles[tr.title_key].get("based_on") or {})
        existing_notes = (bo.get("notes") or "").strip()
        transfer_note = (
            f"Cross-file 867 transfer from {tr.src_file} ({old_parent}) to "
            f"{tr.dst_file} ({tr.dst_parent}): {tr.rationale}"
        )
        bo["notes"] = f"{existing_notes} {transfer_note}".strip() if existing_notes else transfer_note
        dst_titles[tr.title_key]["based_on"] = bo

        modified_files.add(tr.src_file)
        modified_files.add(tr.dst_file)
        moved_subtrees.append(
            {
                "title_key": tr.title_key,
                "from": f"{tr.src_file}:{old_parent}",
                "to": f"{tr.dst_file}:{tr.dst_parent}",
                "subtree_size": len(subtree_keys),
            }
        )

    # Recompute children in all modified files before retiring empty wrappers
    for rel in sorted(modified_files):
        _recompute_children(docs[rel]["titles"])

    retired: list[str] = []
    for rel, tkey in RETIRE_AFTER_TRANSFER:
        titles = docs[rel]["titles"]
        if tkey in titles:
            if titles[tkey].get("children"):
                raise ValueError(f"Cannot retire {tkey!r} in {rel}: still has children {titles[tkey]['children']}")
            del titles[tkey]
            _recompute_children(titles)
            modified_files.add(rel)
            retired.append(f"{rel}:{tkey}")

    # Auto-fix any ancestor capital that was moved out of its source file
    fixed_capitals: list[dict[str, str]] = []
    for rel in sorted(modified_files):
        titles = docs[rel]["titles"]
        for tkey, obj in titles.items():
            if obj["tier"] == "c" or obj.get("is_titular"):
                continue
            cap = obj.get("capital")
            if cap not in titles:
                # Pick first settled c_ descendant
                def first_c(k: str) -> str | None:
                    if titles[k]["tier"] == "c":
                        return k
                    cands: list[str] = []
                    for ch in titles[k].get("children") or []:
                        if titles[ch]["tier"] == "c":
                            cands.append(ch)
                        else:
                            sub = first_c(ch)
                            if sub:
                                cands.append(sub)
                    settled = [c for c in cands if titles[c].get("holding_867") != "unsettled_holding"]
                    return settled[0] if settled else (cands[0] if cands else None)

                new_cap = first_c(tkey)
                if new_cap:
                    obj["capital"] = new_cap
                    fixed_capitals.append({"file": rel, "title": tkey, "old": str(cap), "new": new_cap})

    today = datetime.date.today().isoformat()
    if not dry_run:
        for rel in sorted(modified_files):
            doc = docs[rel]
            doc["revision"] = int(doc.get("revision", 1)) + 1
            doc["last_updated"] = today
            (provenance_dir / rel).write_text(
                json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )

    return {
        "dry_run": dry_run,
        "transfers_applied": len(moved_subtrees),
        "retired": retired,
        "fixed_capitals": fixed_capitals,
        "modified_files": sorted(modified_files),
        "moved": moved_subtrees,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply cross-file transfers from patches/applied/*.json.")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing files")
    args = parser.parse_args(argv)

    paths = get_paths()
    result = apply_transfers(paths.provenance_dir, dry_run=args.dry_run)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if not args.dry_run:
        report = validate_provenance_directory(
            provenance_dir=paths.provenance_dir,
            definition_csv=paths.mpe_definition_csv,
            default_map=paths.mpe_default_map,
            require_full_coverage=True,
        )
        print(
            f"Validation: {report['status']} "
            f"(provinces={report['provinces_mapped']}/{report['landable_provinces_total']}, "
            f"errors={report['error_count']}, warnings={report['warning_count']})"
        )
        if report["status"] != "PASS":
            for issue in report["issues"][:20]:
                print(f"  [{issue['code']}] {issue['file']} {issue['title_key']}: {issue['message']}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
