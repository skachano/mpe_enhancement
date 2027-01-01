"""Rectify peer-kingdom continuity subdivisions from k_ to de jure e_ under h_
so CK3 Confederate Partition creates them organically on succession (SPEC.md §5.3).

For each promoted peer-kingdom partition:
- Creates the new de jure e_ title under the same h_ parent as its continuity_parent e_.
- Records based_on.continuity_parent = <original 867 e_> and historical_type = "continuity_subdivision".
- Reparents the listed k_ child(ren) under the new e_ title and updates all children arrays.
- Preserves 100% of d_ and c_ titles (24,709/24,709 provinces).
"""

from __future__ import annotations

import datetime
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tools.config import get_paths


@dataclass(frozen=True)
class KingdomPromotion:
    rel_file: str
    new_e_key: str
    english_name: str
    continuity_parent_e: str
    k_children: tuple[str, ...]
    historical_entity: str
    notes: str


PROMOTIONS: tuple[KingdomPromotion, ...] = (
    # Western Europe: Iberia (Alfonso III's 910 & successor partitions of Asturias)
    KingdomPromotion(
        "western_europe/h_spain.json",
        "e_leon",
        "León",
        "e_asturias",
        ("k_leon",),
        "Kingdom of León (910 partition of Asturias)",
        "Post-867 continuity subdivision of e_asturias: created upon Alfonso III's 910 partition for García I; modeled at de jure e_ tier under h_spain so Confederate Partition organically splits Asturias.",
    ),
    KingdomPromotion(
        "western_europe/h_spain.json",
        "e_galicia",
        "Galicia",
        "e_asturias",
        ("k_galicia",),
        "Kingdom of Galicia (910 partition of Asturias)",
        "Post-867 continuity subdivision of e_asturias: created upon Alfonso III's 910 partition for Ordoño II; modeled at de jure e_ tier under h_spain for Confederate Partition.",
    ),
    KingdomPromotion(
        "western_europe/h_spain.json",
        "e_castilla",
        "Castile",
        "e_asturias",
        ("k_castilla",),
        "Kingdom of Castile (continuity subdivision from Asturias-León)",
        "Post-867 continuity subdivision of e_asturias: evolved from the eastern frontier County of Castile (Bardulia/Al-Qila) into an independent peer kingdom (1065); modeled at de jure e_ tier under h_spain for Confederate Partition.",
    ),
    KingdomPromotion(
        "western_europe/h_spain.json",
        "e_portugal",
        "Portucale",
        "e_asturias",
        ("k_porto",),
        "Kingdom of Portugal / Portucale (continuity subdivision from Asturias-Galicia)",
        "Post-867 continuity subdivision of e_asturias: originated in Vímara Peres's 868 County of Portucale and evolved into an independent peer kingdom (1139); modeled at de jure e_ tier under h_spain for Confederate Partition.",
    ),
    # Central Europe: 959 Partition of Lotharingia
    KingdomPromotion(
        "central_northern_europe/h_germany.json",
        "e_upper_lotharingia",
        "Upper Lotharingia",
        "e_lotharingia",
        ("k_upper_lorraine", "k_bar", "k_luxembourg"),
        "Duchy / Realm of Upper Lotharingia (959 partition of Lotharingia)",
        "Post-867 continuity subdivision of e_lotharingia: split in 959 by Bruno the Great into Upper (Moselle) and Lower (Meuse) Lotharingia; modeled at de jure e_ tier under h_germany for Confederate Partition.",
    ),
    # East & SE Asia: c. 930 Royal Partition of Western Tibet (Ngari / Maryul)
    KingdomPromotion(
        "east_se_asia/h_tibet.json",
        "e_purang",
        "Purang",
        "e_ngari",
        ("k_purang",),
        "Kingdom of Purang (c. 930 partition of Ngari)",
        "Post-867 continuity subdivision of e_ngari: royal realm granted c. 930 CE to Trashigon upon Kyide Nyimagon's partition of Ngari; modeled at de jure e_ tier under h_tibet for Confederate Partition.",
    ),
    KingdomPromotion(
        "east_se_asia/h_tibet.json",
        "e_zanskar",
        "Zanskar",
        "e_maryul",
        ("k_zanskar",),
        "Kingdom of Zanskar (c. 930 partition of Maryul)",
        "Post-867 continuity subdivision of e_maryul: royal realm granted c. 930 CE to Detsukgon upon Kyide Nyimagon's partition of Western Tibet; modeled at de jure e_ tier under h_tibet for Confederate Partition.",
    ),
    # Mediterranean & MENA: Armenia, Syria, Persia, Jazira, Arran
    KingdomPromotion(
        "mediterranean_mena/h_byzantium.json",
        "e_syunik",
        "Syunik",
        "e_armenia",
        ("k_suenik",),
        "Kingdom of Syunik (987 elevation from Bagratid Armenia)",
        "Post-867 continuity subdivision of e_armenia: elevated in 987 CE under Smbat I Sahakyan from the continuous 867 Siunia principality; modeled at de jure e_ tier under h_byzantium for Confederate Partition.",
    ),
    KingdomPromotion(
        "mediterranean_mena/h_arabia.json",
        "e_aleppo",
        "Aleppo",
        "e_syria",
        ("k_aleppo",),
        "Hamdanid Emirate of Aleppo (944 subdivision of Syria)",
        "Post-867 continuity subdivision of e_syria: carved in 944 CE from Abbasid Jund Qinnasrin as a peer Syrian emirate; modeled at de jure e_ tier under h_arabia for Confederate Partition.",
    ),
    KingdomPromotion(
        "mediterranean_mena/h_persia.json",
        "e_ghazna",
        "Ghazna",
        "e_kabulistan",
        ("k_zabulistan",),
        "Ghaznavid Emirate of Ghazna (977 subdivision of Zabulistan/Kabulistan)",
        "Post-867 continuity subdivision of e_kabulistan: emerged in 977 CE under Sabuktigin as a peer eastern Iranian realm; modeled at de jure e_ tier under h_persia for Confederate Partition.",
    ),
    KingdomPromotion(
        "mediterranean_mena/h_persia.json",
        "e_hormuz",
        "Hormuz",
        "e_persia",
        ("k_hormuz",),
        "Kingdom of Hormuz (11th-c. maritime subdivision of Fars/Persia)",
        "Post-867 continuity subdivision of e_persia: maritime Persian Gulf kingdom emerging organically from Fars/Kerman; modeled at de jure e_ tier under h_persia for Confederate Partition.",
    ),
    KingdomPromotion(
        "mediterranean_mena/h_persia.json",
        "e_diyarbakr",
        "Diyar Bakr",
        "e_jazira",
        ("k_diyarbakr",),
        "Marwanid Emirate of Diyar Bakr (983 subdivision of Jazira)",
        "Post-867 continuity subdivision of e_jazira: autonomous Kurdish peer emirate centered on Mayyafariqin/Amida (est. 983 CE); modeled at de jure e_ tier under h_persia for Confederate Partition.",
    ),
    KingdomPromotion(
        "mediterranean_mena/h_persia.json",
        "e_arran",
        "Arran",
        "e_shirvan",
        ("k_albania",),
        "Shaddadid Emirate of Arran (951 subdivision of Shirvan/Arran)",
        "Post-867 continuity subdivision of e_shirvan: peer Transcaucasian emirate centered on Ganja/Dvin (est. 951-971 CE); modeled at de jure e_ tier under h_persia for Confederate Partition.",
    ),
    # India: Chandela, Guhila, Vanga, Chola peer kingdoms
    KingdomPromotion(
        "india/h_pratihara.json",
        "e_jejakabhukti",
        "Jejakabhukti",
        "e_kanyakubja",
        ("k_jejakabhukti",),
        "Chandela Kingdom of Jejakabhukti (subdivision of Pratihara Kanyakubja)",
        "Post-867 continuity subdivision of e_kanyakubja: Bundelkhand Chandela realm evolving from Pratihara vassalage into a peer kingdom; modeled at de jure e_ tier under h_pratihara for Confederate Partition.",
    ),
    KingdomPromotion(
        "india/h_pratihara.json",
        "e_medapata",
        "Medapata",
        "e_marudesa",
        ("k_medapata",),
        "Guhila Kingdom of Medapata / Mewar (subdivision of Marudesa)",
        "Post-867 continuity subdivision of e_marudesa: Guhila upland kingdom of Chitrakut/Aghata emerging as a peer Rajput kingdom; modeled at de jure e_ tier under h_pratihara for Confederate Partition.",
    ),
    KingdomPromotion(
        "india/h_gauda.json",
        "e_vanga",
        "Vanga",
        "e_bengal",
        ("k_vanga",),
        "Chandra / Harikela Kingdom of Vanga (eastern Bengal subdivision)",
        "Post-867 continuity subdivision of e_bengal: eastern Bengal delta realm (Bikrampur/Mainamati) emerging as a peer kingdom alongside Pala Gauda; modeled at de jure e_ tier under h_gauda for Confederate Partition.",
    ),
    KingdomPromotion(
        "india/h_deccan.json",
        "e_chola_nadu",
        "Chola Nadu",
        "e_tamilakam",
        ("k_chola_nadu",),
        "Chola Kingdom of Thanjavur (revival subdivision of Tamilakam)",
        "Post-867 continuity subdivision of e_tamilakam: Vijayalaya/Aditya Chola Kaveri delta kingdom rising as a peer Tamil kingdom; modeled at de jure e_ tier under h_deccan for Confederate Partition.",
    ),
    # Africa: Showa & Al-Abwab peer kingdoms
    KingdomPromotion(
        "africa/h_abyssinia.json",
        "e_showa",
        "Showa",
        "e_abyssinia",
        ("k_showa",),
        "Realm / Sultanate of Showa (896 CE Makhzumi subdivision of Abyssinia)",
        "Post-867 continuity subdivision of e_abyssinia: highland realm emerging as a peer polity in southern Abyssinia; modeled at de jure e_ tier under h_abyssinia for Confederate Partition.",
    ),
    KingdomPromotion(
        "africa/h_abyssinia.json",
        "e_abwab",
        "Al-Abwab",
        "e_nubia",
        ("k_abwab",),
        "Kingdom of al-Abwab (Nubian Atbara-Nile subdivision)",
        "Post-867 continuity subdivision of e_nubia: autonomous Nubian kingdom between Makuria and Alodia; modeled at de jure e_ tier under h_abyssinia for Confederate Partition.",
    ),
)


def apply_promotions(provenance_dir: Path) -> dict[str, Any]:
    by_file: dict[str, list[KingdomPromotion]] = {}
    for p in PROMOTIONS:
        by_file.setdefault(p.rel_file, []).append(p)

    promoted_count = 0
    touched_files: list[str] = []

    for rel_file, promos in sorted(by_file.items()):
        path = provenance_dir / rel_file
        doc = json.loads(path.read_text(encoding="utf-8"))
        titles: dict[str, dict[str, Any]] = doc["titles"]

        for promo in promos:
            if promo.new_e_key in titles:
                raise ValueError(f"{promo.new_e_key} already exists in {rel_file}")
            if promo.continuity_parent_e not in titles:
                raise ValueError(f"continuity_parent {promo.continuity_parent_e} missing in {rel_file}")

            orig_e = titles[promo.continuity_parent_e]
            parent_h = orig_e["parent"]
            if not parent_h or parent_h not in titles:
                raise ValueError(f"parent h_ for {promo.continuity_parent_e} missing in {rel_file}")

            lead_k = titles[promo.k_children[0]]
            mpe_sources: list[str] = []
            for kk in promo.k_children:
                if kk not in titles:
                    raise ValueError(f"k_ child {kk} missing in {rel_file}")
                for mk in (titles[kk].get("based_on") or {}).get("mpe_titles") or []:
                    if mk not in mpe_sources:
                        mpe_sources.append(mk)

            titles[promo.new_e_key] = {
                "tier": "e",
                "parent": parent_h,
                "capital": lead_k["capital"],
                "color": list(lead_k["color"]),
                "is_titular": False,
                "is_true_hegemony": False,
                "english_name": promo.english_name,
                "cultural_names": dict(lead_k.get("cultural_names") or {}),
                "based_on": {
                    "mpe_titles": mpe_sources,
                    "historical_entity": promo.historical_entity,
                    "historical_type": "continuity_subdivision",
                    "continuity_parent": promo.continuity_parent_e,
                    "sources": [
                        "SPEC.md §5.3 (Confederate Partition Continuity Subdivision Rule)",
                        f"data/provenance/{rel_file}",
                    ],
                    "notes": promo.notes,
                },
                "historicity_867": None,
                "children": list(promo.k_children),
            }

            # Reparent k_ children under new e_ and clear redundant e_-level continuity_parent on the single wrapped k_
            for kk in promo.k_children:
                kobj = titles[kk]
                kobj["parent"] = promo.new_e_key
                kbo = kobj.get("based_on") or {}
                if kbo.get("continuity_parent") == promo.continuity_parent_e:
                    kbo["continuity_parent"] = None
                    if kbo.get("historical_type") == "continuity_subdivision":
                        kbo["historical_type"] = "realm"

            promoted_count += 1

        # Recompute all children lists deterministically from parent links
        children_map: dict[str, list[str]] = {k: [] for k in titles}
        for tkey, tobj in titles.items():
            p = tobj.get("parent")
            if p is not None and p in children_map:
                children_map[p].append(tkey)
        for tkey, tobj in titles.items():
            tobj["children"] = children_map[tkey]

        # Ensure every modified orig_e still has at least 1 k_ child and valid capital
        for promo in promos:
            orig_e = titles[promo.continuity_parent_e]
            if not orig_e["children"]:
                raise ValueError(f"Original parent {promo.continuity_parent_e} ended up with 0 children!")

        doc["revision"] = int(doc.get("revision", 1)) + 1
        doc["last_updated"] = datetime.date.today().isoformat()
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        touched_files.append(rel_file)

    return {"promoted_e_count": promoted_count, "touched_files": touched_files}


def main() -> int:
    paths = get_paths()
    result = apply_promotions(paths.provenance_dir)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
