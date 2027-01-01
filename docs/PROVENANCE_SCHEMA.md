# Title Provenance Schema (`docs/PROVENANCE_SCHEMA.md`)

## Purpose

The existing files in `k_audits/` (e.g., `bohemia_867_pagi_v1.json`, `e_britannia_867_manifest.json`) are incomplete drafts that store title trees without structured **provenance**—it is not recorded what MPE title(s) or historical 867 entity each title is based on.

This document defines the standardized JSON schema (`schema_version: "1.0"`) for all revised regional provenance files under `data/provenance/`. Every mod generator and the local web map viewer consume this format as their canonical intermediate representation.

---

## Directory Layout

```text
data/provenance/
├── region_manifest.json            # Maps every macro-region & cross-region boundary rules
├── western_europe/
│   ├── h_britannia.json
│   ├── h_france.json
│   └── ...
├── central_northern_europe/
├── mediterranean_mena/
├── eastern_europe_steppe/
├── east_se_asia/
├── india/
└── africa/
```

---

## Regional Provenance File Schema (`schema_version: "1.0"`)

```json
{
  "schema_version": "1.0",
  "macro_region": "central_northern_europe",
  "file_id": "e_bohemia",
  "start_date": "867-01-01",
  "status": "draft",
  "revision": 1,
  "last_updated": "2026-12-27",
  "titles": {
    "e_bohemia": {
      "tier": "e",
      "parent": "h_west_slavia",
      "capital": "c_praha",
      "color": [176, 110, 32],
      "is_titular": false,
      "is_true_hegemony": false,
      "english_name": "Bohemia",
      "cultural_names": {
        "name_list_czech": "cn_cechy"
      },
      "based_on": {
        "mpe_titles": ["k_bohemia"],
        "historical_entity": "Realm of the Bohemians / Premyslid core (867)",
        "historical_type": "realm",
        "sources": [
          "existing_mods/3726274827/common/landed_titles/00_landed_titles.txt",
          "k_audits/bohemia_867_pagi_v1.json"
        ],
        "notes": "Shifted from MPE k_bohemia to e_bohemia; retains 867 Bohemian and Moravian subdivisions."
      },
      "historicity_867": null,
      "children": ["k_bohemia", "k_moravia"]
    },
    "c_praha": {
      "tier": "c",
      "parent": "d_praha",
      "capital": "c_praha",
      "province_id": 4125,
      "barony_key": "b_praha",
      "holding_867": "castle_holding",
      "color": [199, 114, 15],
      "is_titular": false,
      "is_true_hegemony": false,
      "english_name": "Prague",
      "cultural_names": {
        "name_list_czech": "cn_praha",
        "name_list_franconian": "cn_prag"
      },
      "based_on": {
        "mpe_titles": ["b_praha"],
        "historical_entity": "Prague Castle / Levý Hradec Premyslid seat",
        "historical_type": "fortress_seat",
        "sources": [
          "existing_mods/3726274827/common/landed_titles/00_landed_titles.txt"
        ],
        "notes": "Promoted from MPE barony b_praha to 1-barony county c_praha."
      },
      "historicity_867": {
        "tarraconian_audit_match": "b_praha",
        "anachronism_type": "attested_pre_867",
        "is_historical_at_867": true,
        "first_mention_year": 867,
        "pre_867_historical_names": [],
        "replacement_applied": null,
        "exception_reason": null,
        "source_url": "https://en.wikipedia.org/wiki/Prague"
      },
      "children": []
    }
  }
}
```

---

## Field Reference

### Top-Level Fields
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `schema_version` | string | Yes | Must be `"1.0"`. |
| `macro_region` | string | Yes | One of the 7 macro-region IDs in `region_manifest.json`. |
| `file_id` | string | Yes | Unique identifier for this provenance file (typically the root shifted `h_` or `e_` key). |
| `start_date` | string | Yes | `"867-01-01"`. |
| `status` | enum | Yes | `"draft"` \| `"reviewed"` \| `"verified"`. Only the Verifier may set `"verified"`. |
| `revision` | integer | Yes | Monotonically increasing revision number. |
| `last_updated` | string | Yes | ISO date (`YYYY-MM-DD`). |
| `titles` | object | Yes | Map of `<title_key>` → Title Provenance Object. |

### Title Provenance Object
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `tier` | enum | Yes | `"c"` \| `"d"` \| `"k"` \| `"e"` \| `"h"`. |
| `parent` | string \| null | Yes | De jure parent title key (`null` for top-level `h_` or titular titles). |
| `capital` | string \| null | Yes | Capital `c_` title key (required for non-titular `d_`/`k_`/`e_`/`h_`; self for `c_`). |
| `province_id` | integer | `c_` only | Exact province ID from `existing_mods/3726274827/map_data/definition.csv`. |
| `barony_key` | string | `c_` only | Underlying `b_*` key inside this 1-barony `c_` title. |
| `holding_867` | enum | `c_` only | `"castle_holding"` \| `"city_holding"` \| `"church_holding"` \| `"tribal_holding"` \| `"nomad_holding"` \| `"herder_holding"` \| `"temple_citadel_holding"` \| `"unsettled_holding"`. |
| `color` | `[r, g, b]` | Yes | Integer RGB array (`0–255`). |
| `is_titular` | boolean | Yes | `true` for decision-formed / Division-era titular titles (e.g., 6 super-`h_` titles, former Chinese `e_` titles). |
| `is_true_hegemony` | boolean | Yes | `true` **only** for `h_china`, `h_roman_empire`, `h_roman_republic`, `h_carolingian`, `h_eastern_roman_empire`, `h_dar_al_islam`, and `h_india`. |
| `english_name` | string | Yes | Default English localization string. |
| `cultural_names` | object | Yes | Map of `name_list_*` → `cn_*` localization key (may be `{}`). |
| `based_on` | object | Yes | Structured provenance block (see below). |
| `historicity_867` | object \| null | `c_` required | 867 historicity & `tarraconian_hre` join result (`null` allowed on supra-county tiers unless audited). |
| `children` | string[] | Yes | Ordered list of direct de jure child title keys (`[]` for `c_`). |

### `based_on` Object (Required on Every Title)
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `mpe_titles` | string[] | Yes | One or more source title keys from `existing_mods/3726274827/common/landed_titles/` that this title derives from (`[]` only for newly invented 867 historical groupings with an explanatory `notes` field). |
| `historical_entity` | string | Yes | Human-readable name of the historical 867 political, administrative, ecclesiastical, or geographic unit (e.g., *"Pagus Wormatiensis"*, *"Jiedushi of Pinglu"*, *"Kingdom of Mercia"*). |
| `historical_type` | string | Yes | Controlled vocabulary: `"hegemony"`, `"empire"`, `"realm"`, `"kingdom"`, `"stem_duchy"`, `"theme"`, `"jiedushi"`, `"pagus"`, `"gau"`, `"shire"`, `"cantref"`, `"tuath"`, `"kura"`, `"diocese"`, `"county"`, `"fortress_seat"`, `"city"`, `"monastery"`, `"settlement"`, `"hydronym"`, `"topographic"`, `"tribal_territory"`, `"unsettled_slot"`, `"opole"`, `"zupa"`, `"fylki"`, `"kihelkond"`, `"ulus"`, `"dirah"`, `"qabila"`, `"kafu"`, `"continuity_subdivision"`, `"appanage"`. |
| `continuity_parent` | string \| null | No (default `null`) | For post-867 continuity subdivisions (see `SPEC.md` §5.3), the continuous 867 parent title key or parent polity from which this child title organically subdivided. |
| `sources` | string[] | Yes | Workspace paths, historical references, or URLs supporting the division/name. |
| `notes` | string | Yes | Concise rationale for any split, merge, rename, or `unsettled_holding` designation. |

### `historicity_867` Object (Required on Every `c_` Title)
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `tarraconian_audit_match` | string \| null | Yes | Matched `barony_key` from `tarraconian_hre/data/anachronicity_audit/`, or `null` if MPE-only. |
| `anachronism_type` | string | Yes | Value from `tarraconian_hre` (`attested_pre_867`, `post_867_eponym`, `renamed_post_867`, `modern_anachronism`, `early_modern_foundation`, `high_late_medieval_attestation`, `fictional_placeholder`, `unattested_indigenous_or_minor`) or `"unmatched_mpe_province"`. |
| `is_historical_at_867` | boolean \| null | Yes | `true` / `false` from `is_historical_at["867"]`, or `null` if unmatched. |
| `first_mention_year` | integer \| null | Yes | Earliest attested year (negative = BCE) or `null`. |
| `pre_867_historical_names` | string[] | Yes | Candidate pre-867 names from `tarraconian_hre` `historical_names` or `natural_tribal_replacements`. |
| `replacement_applied` | string \| null | Yes | If an anachronistic name was replaced for 867, record the chosen pre-867 name (without Tarraconian sound laws). |
| `exception_reason` | string \| null | No (default `null`) | Explicit documented rationale when retaining a post-867-flagged MPE key/name in 867 (e.g., authentic pre-867 settlement whose earliest surviving charter is post-867, or pastoral steppe `herder_holding` slot). |
| `source_url` | string \| null | Yes | Reference URL if available. |

---

## Migration Path from Legacy `k_audits/`

1. Existing `k_audits/*_pagi_*.json` and `k_audits/*_manifest.json` files are **never deleted** during migration; they serve as historical draft inputs.
2. A one-time migration script (`tools/migrate_k_audits.py`) will:
   - Parse each `k_audits/` draft and cross-map its `d_`/`c_`/`b_` entries into the shifted `k_`/`d_`/`c_` provenance format.
   - Populate `based_on.mpe_titles` by matching barony/province IDs back to `existing_mods/3726274827`.
   - Join `historicity_867` from `/home/siarzhuk/code/personal/tarraconian_hre/data/anachronicity_audit/`.
   - Mark all migrated entries `status: "draft"` so regional 867 Audit Agents can review, fix omissions, and enrich `historical_entity` and `notes`.
