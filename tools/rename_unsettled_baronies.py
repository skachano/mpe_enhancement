"""Rename matched post-867 unsettled_holding c_ baronies to pre-867 natural/hydronym names.

Resolves all 295 c_ titles where:
  - historicity_867.is_historical_at_867 is False
  - holding_867 == "unsettled_holding"
  - historicity_867.replacement_applied is None
  - historicity_867.exception_reason is None

Strategy:
  1. West Slavia entries matched in tarraconian_hre natural_tribal_replacements (140):
     pick the best non-colliding hydronym / topographic_feature / oronym / choronym
     candidate (falling back to tribe only if needed, disambiguating on sibling collisions).
  2. Curated non-indigenous post-867 and European high-medieval castle/town entries (~58):
     rename to clean pre-867 local hydronyms, landforms, or attested pre-867 names.
  3. Authentic pre-867 indigenous / regional / hydronymic names (~97):
     retain authentic name and record historicity_867.exception_reason.
  4. Scrub cultural_names whenever english_name changes to a new stem.
"""

from __future__ import annotations

import argparse
import glob
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from tools.validator.tarraconian_join import (
    TARRACONIAN_PHONOLOGY_RE,
    is_clean_pre_867_candidate,
)

CIRCUMFLEX_RE = re.compile(r"[âêîôûÂÊÎÔÛ]")

CATEGORY_PRIORITY = {
    "hydronym": 0,
    "topographic_feature": 1,
    "oronym": 2,
    "choronym": 3,
    "tribe": 4,
}

# Curated pre-867 hydronym / landform / regional renames for non-West-Slavia-rep post-867 entries.
# Tuple: (new_english_name, historical_entity, historical_type, note)
CURATED_RENAMES: dict[str, tuple[str, str, str, str]] = {
    # Group B: 23 non-indigenous post-867 entries
    "c_bartenstein": ("Lyna", "Lyna (Alle) River", "hydronym", "Pre-867 Prussian/Baltic hydronym (Lyna River) for unsettled barony slot."),
    "c_nancy": ("Meurthe", "Meurthe River", "hydronym", "Pre-867 hydronym (Meurthe River) replacing 11th-century Nancy."),
    "c_dinant": ("Lesse", "Lesse River", "hydronym", "Pre-867 Ardennes hydronym (Lesse River) for unsettled barony slot."),
    "c_landser": ("Hardt", "Hardt Forest", "unsettled_slot", "Pre-867 Upper Rhine woodland (Hardt) replacing high-medieval Landser."),
    "c_marburg": ("Lahn", "Lahn River", "hydronym", "Pre-867 hydronym (Lahn River) replacing 12th-century Marburg."),
    "c_skara": ("Lidan", "Lidan River", "hydronym", "Pre-867 Vastergotland hydronym (Lidan River) replacing medieval Skara."),
    "c_espoo": ("Espoonjoki", "Espoonjoki River", "hydronym", "Pre-867 Nyland hydronym (Espoonjoki) replacing late-medieval Espoo."),
    "c_colditz": ("Zwickauer Mulde", "Zwickauer Mulde River", "hydronym", "Pre-867 hydronym (Zwickauer Mulde) replacing 11th-century Colditz."),
    "c_wittenberg": ("Flaming", "Flaming Heath", "unsettled_slot", "Pre-867 natural ridge/heath (Flaming) replacing 12th-century Wittenberg."),
    "c_beeskow": ("Upper Spree", "Upper Spree River", "hydronym", "Pre-867 hydronym (Upper Spree) replacing 13th-century Beeskow."),
    "c_spreewald": ("Spreewald", "Spreewald Forest and Wetlands", "unsettled_slot", "Natural pre-867 wetland/forest name (Spreewald) for unsettled barony slot."),
    "c_kolodiazhen": ("Khomora", "Khomora River", "hydronym", "Pre-867 Volhynian hydronym (Khomora River) replacing 12th-century Kolodiazhen."),
    "c_galich_mersky": ("Veksa", "Veksa River", "hydronym", "Pre-867 Merya hydronym (Veksa River) replacing post-867 Galich Mersky."),
    "c_khuttal": ("Khuttal", "Khuttal Region", "unsettled_slot", "Pre-867 attested region name (Khuttal) retained for unsettled barony slot."),
    "c_penugonda": ("Chitravati", "Chitravati River", "hydronym", "Pre-867 Deccan hydronym (Chitravati River) replacing medieval Penugonda."),
    "c_muluvagil": ("Palar", "Palar River", "hydronym", "Pre-867 South Indian hydronym (Palar River) replacing medieval Muluvagil."),
    "c_racakonda": ("Musi", "Musi River", "hydronym", "Pre-867 Telangana hydronym (Musi River) replacing 14th-century Racakonda."),
    "c_dantan": ("Subarnarekha", "Subarnarekha River", "hydronym", "Pre-867 Bengal/Odisha hydronym (Subarnarekha River) replacing early-modern Dantan."),
    "c_bhitagarh": ("Talma", "Talma River", "hydronym", "Pre-867 North Bengal hydronym (Talma River) replacing medieval Bhitagarh."),
    "c_usora": ("Usora", "Usora River", "hydronym", "Pre-867 Bosnian hydronym (Usora River) for unsettled barony slot."),
    "c_krusevac": ("Rasina", "Rasina River", "hydronym", "Pre-867 Serbian hydronym (Rasina River) replacing 14th-century Krusevac."),
    "c_cadyou": ("Avon Water", "Avon Water", "hydronym", "Pre-867 Strathclyde hydronym (Avon Water) replacing medieval Cadyou."),
    "c_guines": ("Gisna", "Gisna (Hem River)", "hydronym", "Pre-867 attested name (Gisna, 807 AD) replacing later Guines."),

    # Group C1: High-medieval European castles/towns & modern/circumflex names misclassified as unattested_indigenous_or_minor
    "c_puttlingen": ("Rossel", "Rossel River", "hydronym", "Pre-867 Lorraine hydronym (Rossel River) replacing medieval Puttlingen."),
    "c_neufchateau": ("Mouzon", "Mouzon River", "hydronym", "Pre-867 Lorraine hydronym (Mouzon River) replacing 11th-century Neufchateau."),
    "c_briey": ("Woigot", "Woigot River", "hydronym", "Pre-867 Lorraine hydronym (Woigot River) replacing medieval Briey."),
    "c_den_haag": ("Vliet", "Vliet Waterway", "hydronym", "Pre-867 Holland waterway (Vliet / Fossa Corbulonis) replacing 13th-century Den Haag."),
    "c_delfzijl": ("Fivel", "Fivel River", "hydronym", "Pre-867 Frisian hydronym (Fivel River) replacing 14th-century Delfzijl."),
    "c_klingenberg": ("Elsava", "Elsava River", "hydronym", "Pre-867 Franconian hydronym (Elsava River) replacing 12th-century Klingenberg."),
    "c_gleichenstein": ("Eichsfeld", "Eichsfeld Region", "unsettled_slot", "Pre-867 Thuringian/Saxon borderland (Eichsfeld) replacing 12th-century Gleichenstein."),
    "c_hohenberg": ("Schlichem", "Schlichem River", "hydronym", "Pre-867 Swabian hydronym (Schlichem River) replacing medieval Hohenberg."),
    "c_furstenberg": ("Baar", "Baar Plateau", "unsettled_slot", "Pre-867 Swabian region (Baar, attested 8th c.) replacing 12th-century Furstenberg."),
    "c_geisenhausen": ("Kleine Vils", "Kleine Vils River", "hydronym", "Pre-867 Bavarian hydronym (Kleine Vils) replacing medieval Geisenhausen."),
    "c_leuchtenburg": ("Luhe", "Luhe River", "hydronym", "Pre-867 Upper Palatinate hydronym (Luhe River) replacing medieval Leuchtenburg."),
    "c_parsberg": ("Schwarze Laber", "Schwarze Laber River", "hydronym", "Pre-867 Bavarian hydronym (Schwarze Laber) replacing medieval Parsberg."),
    "c_freistadt": ("Feldaist", "Feldaist River", "hydronym", "Pre-867 Upper Austrian hydronym (Feldaist River) replacing 13th-century Freistadt."),
    "c_klagenfurt": ("Glan", "Glan River", "hydronym", "Pre-867 Carinthian hydronym (Glan River) replacing 12th-century Klagenfurt."),
    "c_tecklenburg": ("Osning", "Osning Ridge", "unsettled_slot", "Pre-867 Westphalian ridge (Osning, attested 8th c.) replacing 12th-century Tecklenburg."),
    "c_wolpe": ("Steinhude", "Steinhude Moor and Lake", "hydronym", "Pre-867 Lower Saxon landform (Steinhude) replacing medieval Wolpe."),
    "c_dannenberg": ("Jeetzel", "Jeetzel River", "hydronym", "Pre-867 Wendland hydronym (Jeetzel River) replacing 12th-century Dannenberg."),
    "c_stendal": ("Uchte", "Uchte River", "hydronym", "Pre-867 Altmark hydronym (Uchte River) replacing 12th-century Stendal."),
    "c_altenkirchen": ("Wied", "Wied River", "hydronym", "Pre-867 Westerwald hydronym (Wied River) replacing medieval Altenkirchen."),
    "c_sayn": ("Saynbach", "Saynbach River", "hydronym", "Pre-867 Westerwald hydronym (Saynbach River) replacing medieval Sayn castle."),
    "c_wolkenstein": ("Zschopau", "Zschopau River", "hydronym", "Pre-867 Ore Mountains hydronym (Zschopau River) replacing 13th-century Wolkenstein."),
    "c_naumburg": ("Unstrut Mouth", "Saale-Unstrut Confluence", "hydronym", "Pre-867 Thuringian confluence (Unstrut Mouth) replacing 11th-century Naumburg."),
    "c_reichenbach_vogtland": ("Goltzsch", "Goltzsch River", "hydronym", "Pre-867 Vogtland hydronym (Goltzsch River) replacing medieval Reichenbach."),
    "c_arnshaugk": ("Orla", "Orla River", "hydronym", "Pre-867 Thuringian hydronym (Orla River) replacing medieval Arnshaugk."),
    "c_lobdaburg": ("Middle Saale", "Middle Saale Valley", "hydronym", "Pre-867 Thuringian hydronym (Middle Saale) replacing 12th-century Lobdaburg."),
    "c_rattvik": ("Siljan", "Lake Siljan", "hydronym", "Pre-867 Dalarna hydronym (Lake Siljan) replacing late-medieval Rattvik."),
    "c_voin": ("Lower Sula", "Lower Sula River", "hydronym", "Pre-867 Pereyaslavl hydronym (Lower Sula) replacing medieval Voin."),
    "c_kozelsk": ("Zhizdra", "Zhizdra River", "hydronym", "Pre-867 Oka-basin hydronym (Zhizdra River) replacing 12th-century Kozelsk."),
    "c_luki": ("Upper Lovat", "Upper Lovat River", "hydronym", "Pre-867 Novgorodian hydronym (Upper Lovat) replacing 12th-century Luki."),
    "c_montferrand_auvergne": ("Limagne", "Limagne Plain", "unsettled_slot", "Pre-867 Auvergne plain (Limagne) replacing 12th-century Montferrand."),
    "c_aveiro": ("Vouga", "Vouga River", "hydronym", "Pre-867 Lusitanian hydronym (Vouga / Vacua) replacing 10th-century Aveiro."),
    "c_gerqen": ("Gerqen", "Gerqen", "unsettled_slot", "Normalized Tibetan toponym (Gerqen) without circumflex diacritics."),
    "c_mae_hong_son": ("Pai River", "Pai River Valley", "hydronym", "Pre-867 Salween-basin hydronym (Pai River) replacing 19th-century Mae Hong Son."),
    "c_sanasomboon": ("Mun Basin", "Mun River Basin", "hydronym", "Pre-867 Khorat Plateau hydronym (Mun Basin) replacing modern Sanasomboon."),
}


def is_valid_name(name: str) -> bool:
    s = name.strip()
    if not s:
        return False
    if CIRCUMFLEX_RE.search(s):
        return False
    if TARRACONIAN_PHONOLOGY_RE.search(s):
        return False
    return is_clean_pre_867_candidate(s)


def load_west_slavia_replacements() -> dict[str, list[dict[str, Any]]]:
    rep_dir = Path("/home/siarzhuk/code/personal/tarraconian_hre/data/natural_tribal_replacements")
    rep_map: dict[str, list[dict[str, Any]]] = {}
    if not rep_dir.is_dir():
        return rep_map
    for p in sorted(rep_dir.glob("*.json")):
        raw = json.loads(p.read_text(encoding="utf-8"))
        baronies = raw.get("baronies")
        if isinstance(baronies, dict):
            for bkey, item in baronies.items():
                if isinstance(item, dict) and isinstance(item.get("replacement_candidates"), list):
                    rep_map[bkey] = item["replacement_candidates"]
    return rep_map


def pick_candidate_name(
    cands: list[dict[str, Any]],
    used_in_parent: set[str],
) -> tuple[str, str, str] | None:
    """Pick (english_name, historical_entity, historical_type) avoiding sibling collisions."""
    ranked: list[tuple[int, int, str, str, str]] = []
    for idx, c in enumerate(cands):
        if not isinstance(c, dict):
            continue
        cat = str(c.get("category") or "tribe")
        prio = CATEGORY_PRIORITY.get(cat, 9)
        stem = str(c.get("localisation_stem") or c.get("name") or "").strip()
        full_name = str(c.get("name") or stem).strip()
        # Prefer full_name for multi-word landforms (e.g. "Bohemian Forest"), stem otherwise
        chosen = full_name if (" " in full_name and cat in ("oronym", "topographic_feature")) else stem
        if not is_valid_name(chosen):
            continue
        htype = "hydronym" if cat == "hydronym" else ("tribal_territory" if cat == "tribe" else "topographic")
        ranked.append((prio, idx, chosen, full_name, htype))

    ranked.sort(key=lambda x: (x[0], x[1]))
    if not ranked:
        return None

    # Pass 1: exact non-colliding candidate
    for _, _, chosen, full_name, htype in ranked:
        if chosen.lower() not in used_in_parent:
            return chosen, full_name, htype

    # Pass 2: disambiguate best non-tribe candidate with directional/topographic qualifier
    _, _, base, full_name, htype = ranked[0]
    suffixes = (
        ("Upper " + base, "Lower " + base, base + " Valley", base + " Reach", base + " Basin")
        if htype == "hydronym"
        else ("Upper " + base, "Lower " + base, base + " Hills", base + " Ridge", base + " Woods")
    )
    for variant in suffixes:
        if is_valid_name(variant) and variant.lower() not in used_in_parent:
            return variant, f"{full_name} ({variant})", htype

    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Rename 295 matched post-867 unsettled_holding baronies.")
    parser.add_argument("--dry-run", action="store_true", help="Report planned changes without writing files.")
    args = parser.parse_args()

    rep_map = load_west_slavia_replacements()
    stats = Counter()
    collisions_checked = 0
    files_modified = 0

    for path_str in sorted(glob.glob("data/provenance/*/*.json")):
        if path_str.endswith("region_manifest.json") or path_str.endswith("titular_hegemonies.json"):
            continue
        path = Path(path_str)
        data = json.loads(path.read_text(encoding="utf-8"))
        titles: dict[str, dict[str, Any]] = data.get("titles", {})

        # Precompute sibling names per d_ parent
        siblings_by_d: dict[str, set[str]] = {}
        for k, v in titles.items():
            if v.get("tier") == "c":
                p = v.get("parent")
                en = (v.get("english_name") or "").strip().lower()
                if p and en:
                    siblings_by_d.setdefault(p, set()).add(en)

        modified = False
        for k, v in titles.items():
            if v.get("tier") != "c":
                continue
            h = v.get("historicity_867") or {}
            if not (
                h.get("is_historical_at_867") is False
                and v.get("holding_867") == "unsettled_holding"
                and not h.get("replacement_applied")
                and not h.get("exception_reason")
            ):
                continue

            parent_d = v.get("parent") or ""
            old_name = (v.get("english_name") or "").strip()
            used = set(siblings_by_d.get(parent_d, set()))
            used.discard(old_name.lower())

            bkey = "b_" + k[2:]
            based_on = v.setdefault("based_on", {})

            if k in CURATED_RENAMES:
                new_name, hist_entity, hist_type, note = CURATED_RENAMES[k]
                if not is_valid_name(new_name):
                    raise ValueError(f"Curated name failed validation: {k} -> {new_name!r}")
                if new_name.lower() in used:
                    # Disambiguate on collision
                    for cand in (f"Upper {new_name}", f"Lower {new_name}", f"{new_name} Valley"):
                        if cand.lower() not in used:
                            new_name = cand
                            break
                siblings_by_d.setdefault(parent_d, set()).discard(old_name.lower())
                siblings_by_d.setdefault(parent_d, set()).add(new_name.lower())
                collisions_checked += 1

                if new_name != old_name:
                    v["english_name"] = new_name
                    if v.get("cultural_names"):
                        v["cultural_names"] = {}
                        stats["cultural_names_scrubbed"] += 1
                    stats["curated_renamed"] += 1
                else:
                    stats["curated_confirmed"] += 1

                h["replacement_applied"] = new_name
                based_on["historical_entity"] = hist_entity
                based_on["historical_type"] = hist_type
                based_on["notes"] = note
                modified = True

            elif bkey in rep_map:
                picked = pick_candidate_name(rep_map[bkey], used)
                if picked is None:
                    raise RuntimeError(f"No clean candidate for {k} ({bkey})")
                new_name, hist_entity, hist_type = picked
                siblings_by_d.setdefault(parent_d, set()).discard(old_name.lower())
                siblings_by_d.setdefault(parent_d, set()).add(new_name.lower())
                collisions_checked += 1

                v["english_name"] = new_name
                if new_name != old_name and v.get("cultural_names"):
                    v["cultural_names"] = {}
                    stats["cultural_names_scrubbed"] += 1
                h["replacement_applied"] = new_name
                based_on["historical_entity"] = hist_entity
                based_on["historical_type"] = hist_type
                based_on["notes"] = (
                    f"Pre-867 natural/hydronym replacement ({new_name}) from tarraconian_hre "
                    f"for unsettled barony slot replacing post-867 {old_name}."
                )
                stats["west_slavia_rep_renamed"] += 1
                modified = True

            else:
                # Authentic pre-867 indigenous / regional / hydronymic name
                h["exception_reason"] = (
                    "Unsettled 867 barony slot retaining authentic pre-867 indigenous, "
                    "regional, or hydronymic toponym."
                )
                stats["indigenous_exception"] += 1
                modified = True

        if modified:
            files_modified += 1
            if not args.dry_run:
                path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "dry_run": args.dry_run,
        "files_modified": files_modified,
        "collisions_checked": collisions_checked,
        "stats": dict(stats),
        "total_resolved": (
            stats["west_slavia_rep_renamed"]
            + stats["curated_renamed"]
            + stats["curated_confirmed"]
            + stats["indigenous_exception"]
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
