# Technical Specification — MPE 867: Baronies as Counties (`mpe867_`)

## 1. Project Identity & Target Environment

- **Mod Display Name:** `MPE 867: Baronies as Counties`
- **Internal Script Prefix:** `mpe867_`
- **Target Game Version:** Crusader Kings III `1.21.1` with **All Under Heaven** and **Silk & Silver** expansions.
- **Reference Paths:**
  - **MPE Base (read-only):** `existing_mods/3726274827/` (*MPE for AUH -beta*, `supported_version="1.21.2"`, `provinces.png` `9216 × 4608`, `definition.csv` `27,608` lines, 9 `common/landed_titles/` files).
  - **ABAC Reference (read-only):** `existing_mods/3011704665/` (*MPE - All Baronies Are Counties Add-On*, legacy 1.10.0.1 structural reference).
  - **Legacy 867 Audit Drafts (to be revised):** `k_audits/`.
  - **External 867 Historicity Reference (read-only):** `/home/siarzhuk/code/personal/tarraconian_hre/` (`data/anachronicity_audit/barony_audit_e_*.json`, `data/natural_tribal_replacements/`, `audit_discrepancy_register.md`).
  - **Optional Vanilla CK3 1.21.1 Paths (when `/mnt/windows` is mounted):**
    - Game install (read-only): `/mnt/windows/Program Files (x86)/Steam/steamapps/common/Crusader Kings III`
    - Paradox user folder (deployment & error log reading): `/mnt/windows/Users/siarg/Documents/Paradox Interactive/Crusader Kings III`
  - All tools MUST degrade gracefully if `/mnt/windows` is not mounted (skipping `V-VANILLA` with an explicit `SKIPPED (not mounted)` status rather than failing).

---

## 2. Title Tier-Shift Architecture

Every landable barony on the MPE map is promoted to a 1-barony county (`c_` containing a single capital `b_`), shifting all higher tiers upward by one rank:

| MPE / Vanilla Tier | Shifted Mod Tier | Prefix | De Jure Role |
| :--- | :--- | :--- | :--- |
| Barony / City / Temple | County + single Barony | `c_<key>` / `b_<key>` | Individual holding/settlement (`province = <id>`) |
| County | Duchy | `d_<key>` | Shifted County (groups constituent `c_` baronies) |
| Duchy | Kingdom | `k_<key>` | Shifted Duchy (adapted to 867 pagi, shires, themes, etc.) |
| Kingdom | Empire | `e_<key>` | Shifted Kingdom (adapted to 867 kingdoms / grand regions) |
| Empire | Hegemony | `h_<key>` | Shifted Empire (standard `h_`, **not** a true hegemony) |
| Vanilla Titular Hegemony (6) | Hegemony | `h_<key>` | Super-`h_` title formed by decision (`is_true_hegemony`) |
| Vanilla `h_china` | Hegemony | `h_china` | De jure `h_` directly over shifted Chinese `e_` titles |

### 2.1 Naming, Cultural Names & Flavorization Rules
1. **Title Keys:**
   - Baronies keep their underlying `b_<name>` key; their wrapping county uses `c_<name>` (disambiguating any collisions with existing shifted keys deterministically and recording the mapping in provenance).
   - Shifted counties (`d_`), duchies (`k_`), kingdoms (`e_`), and empires (`h_`) preserve recognizable stems while adapting borders and names to **1 January 867** historical realities.
2. **Cultural Names (`cultural_names`):**
   - Every shifted title inherits and adapts the `cultural_names = { name_list_* = cn_* }` blocks from its source MPE title(s), with 867 anachronism corrections applied where needed.
   - All `cn_*` localization keys must exist in `localization/english/mpe867_titles_cultural_names_l_english.yml`.
3. **Flavorization (`common/flavorization/`):**
   - Override/shift vanilla and MPE flavorization tier checks (`tier = duchy` → Count/Graf/Comes/Ealdorman; `tier = kingdom` → Duke/Herzog/Dux; `tier = empire` → King; `tier = hegemony` → Emperor, with true hegemonies receiving Hegemon/Augustus/Son of Heaven/Chakravarti/Caliph-level styling).
   - Preserve `b_`/`c_` baronial/municipal/episcopal flavorization (Baron/Castellan, Mayor/Burgomaster, Bishop/Abbot/Priest).

---

## 3. Empty Holdings (`unsettled_holding`) & "Found Holding" System

Because CK3 requires every `c_` title to have a non-empty capital `b_` holding, empty baronies/cities/temples inside a shifted county (`d_`) are modeled using CK3 1.21's District/parameter holding framework (verified in `existing_mods/3726274827/common/holdings/00_holdings.txt`).

### 3.1 `unsettled_holding` Definition
Defined in `common/holdings/mpe867_holdings.txt` (with a matching minimal `unsettled_holding_district` in `common/buildings/` or `common/districts/` per 1.21.1 vanilla schema):

```paradox
unsettled_holding = {
    primary_district = unsettled_holding_district
    counts_toward_domain_limit_if_disabled = no
    can_be_inherited = yes

    parameters = {
        no_sprawl
        no_buildings
        no_levies
    }
}
```

### 3.2 Domain Limit, Ownership & Gameplay Rules
- **Domain Limit Safety:** Because `unsettled_holding` is not listed as an active holding type for standard governments (feudal, clan, tribal, administrative, celestial, republic, theocracy) and sets `counts_toward_domain_limit_if_disabled = no`, holding unsettled `c_` titles does **not** consume domain limit. If engine testing on 1.21.1 shows any government still counting it, attach a fallback scripted modifier granting `+1 domain_limit` per owned `unsettled_holding`.
- **867 Start Ownership:** Every `unsettled_holding` `c_` title is held in `history/titles/` by the holder of its parent `d_` (shifted county), or by the holder of its `d_`'s capital `c_` if the `d_` is uncreated in 867.
- **Military & Economy:** Zero levies, zero tax, zero fort level, no sprawl/buildings.
- **Determining Unsettled Provinces in 867:**
  - Any barony that was empty in MPE's 867 `history/provinces/` starts as `unsettled_holding`.
  - Additionally, baronies flagged as post-867 foundations in `tarraconian_hre` (without an attested pre-867 predecessor settlement) are candidates for `unsettled_holding` during regional 867 audits.

### 3.3 "Found Holding" Interaction & Decision
- **Primary Mechanism:** Title/character interaction `mpe867_found_holding_interaction` (and a convenience decision for rulers who hold unsettled `c_` titles inside their realm) targeting any directly owned `c_` whose capital `b_` has `holding = unsettled_holding`.
- **Target Holding Types:**
  - `castle_holding` (feudal/clan/admin/celestial rulers)
  - `city_holding` (feudal/clan/admin/celestial/republic rulers; option to auto-generate and grant to a local Mayor vassal)
  - `church_holding` (subject to faith clerical rules; option to auto-generate/grant to a Priest/Bishop vassal)
  - `tribal_holding` (tribal rulers)
- **Cost & Effect:**
  - Gold cost scaled by target holding type, terrain, and cultural era (matching vanilla new-holding construction economics).
  - Calls `set_holding_type = <target_holding>` on the province, applies a temporary "Under Construction" province modifier (or builds the starter primary district), and optionally triggers a vassal-grant event for cities/temples.
- **AI Behavior:** Scripted `ai_will_do` and `ai_frequency` so AI rulers with surplus gold (> 2× construction cost) and at peace gradually found castles/cities/temples in their core `d_` counties, prioritizing high-development coastal/river provinces.

---

## 4. Vanilla Hegemony (`h_`) & China Architecture

### 4.1 The 6 Titular Super-`h_` Titles
Preserved from `existing_mods/3726274827/common/landed_titles/00_landed_titles.txt`:
- `h_roman_empire`
- `h_roman_republic`
- `h_carolingian`
- `h_eastern_roman_empire`
- `h_dar_al_islam`
- `h_india`

**Behavior:**
- Start as **titular** (no de jure territory in 867).
- Formed exclusively via their major decisions (updated for shifted title tiers).
- Upon formation, the decision **destroys** the ruler's constituent shifted `h_` empire titles and **drifts all constituent `e_` (shifted kingdom) titles directly de jure** under the newly formed super-`h_` title.

### 4.2 Gating Hegemony-Only Mechanics (`mpe867_is_true_hegemony_trigger`)
Because ordinary shifted empires (e.g., `h_britannia`, `h_france`, `h_arabia`) now occupy the `h_` tier:
- Define a shared scripted trigger `mpe867_is_true_hegemony_trigger` in `common/scripted_triggers/mpe867_hegemony_triggers.txt` matching **only** `h_china` and the 6 titular super-`h_` titles.
- Gate hegemony-exclusive scripts (`rule_title_creation_imperial_power_projection_title_creation_trigger`, hegemonic tributary scripts, `NeighboringHegemonTitle` custom loc, and Grand Secretariat/imperial hegemon interactions) on `mpe867_is_true_hegemony_trigger` so ordinary shifted `h_` empires behave like empires rather than hegemonies.

### 4.3 China (`h_china`) — Flattened Intermediate Layer
- Preserve `h_china` as a **de jure `h_` title** in `common/landed_titles/02_china.txt`, retaining its `situation:dynastic_cycle` hooks (`can_create`, `can_create_on_partition`, `can_destroy`), Celestial government compatibility, and 867 Tang Dynasty setup.
- **Flattening Rule:** Vanilla/MPE `h_china` has 6 layers (`h_china → e_zhongyuan/... → k_circuit → d_ → c_ → b_`), which is 1 layer too deep once `b_` becomes `c_`.
  - Remove the intermediate vanilla `e_` layer (`e_zhongyuan`, `e_liangyi`, `e_lingnan`, `e_jingyang`, `e_yongliang`, etc.) from the de jure tree under `h_china`.
  - Place China's shifted kingdoms (`e_`, formerly vanilla/MPE `k_` circuits/provinces) **directly under `h_china`**.
  - Keep the former intermediate Chinese `e_` titles as **titular regional `h_` titles** (uncreatable while `h_china` is unified; usable as regional claimant/warlord `h_` titles during Dynastic Cycle Division/Chaos eras).

### 4.4 Dynamic Confederate Partition & Hegemony Partition Crisis
Implemented in `common/on_action/mpe867_succession_on_actions.txt` and `events/mpe867_succession_events.txt`:

1. **Dynamic Partition for `d_` / `k_` / `e_` (Confederate Partition Only):**
   - Triggered on ruler death under `confederate_partition_succession_law` (disabled under regular `partition_succession_law`, where younger children without a peer title remain vassals of the eldest heir).
   - Vanilla Confederate Partition runs first (creating any existing de jure peer titles such as `e_leon`, `e_galicia`, `e_castilla`).
   - Any eligible younger child who still only inherited lower-tier **settled** title(s) (minimum `1` settled `c_` barony; `unsettled_holding` slots are strictly excluded from triggering promotion) has their primary inherited title promoted to the deceased parent's rank via `create_dynamic_title` and becomes independent (`becomes_independent = yes`) with mutual claims among siblings.
   - Dynamically created partition titles persist permanently (no automatic destruction cleanup).

2. **Hegemony (`h_`) Partition Crisis Event (Applies to All `h_` Titles Under Confederate Partition):**
   - Applies to **every `h_` title** (both true hegemonies such as `h_carolingian` and ordinary shifted `h_` empires) whenever a ruler dies under `confederate_partition_succession_law` with 2+ eligible inheriting children—excluding only `h_china` while `situation:dynastic_cycle` is active.
   - The eldest heir inherits the `h_` title while younger siblings inherit their constituent `e_` kingdoms, immediately triggering the `mpe867_hegemony_partition_crisis` event for the eldest heir with two choices:
     - **Option A — Accept Partition (Surrender Hegemony):** Destroys/dissolves the `h_` title and grants full independence to the younger siblings' `e_` kingdoms (peaceful dissolution).
     - **Option B — Assert Imperial Dominance (Civil War):** Eldest retains the `h_` title and demands submission; dissenting younger siblings form an allied **Independence / Partition Coalition War** against the eldest. If the eldest wins, the siblings are forced back into vassalage; if the siblings win, the `h_` title is dissolved and the siblings become independent `e_` kings.

### 4.5 Custom Title Formation Decisions (Rescaled for 867 Settled Holdings)
Override/extend vanilla CK3's generic custom-title decisions in `common/decisions/mpe867_custom_titles_decisions.txt` so thresholds reflect shifted tiers and count only **settled** `c_` holdings (`holding != unsettled_holding`):

| Decision | Target Tier | Required Rank | Territory Requirement |
| :--- | :---: | :--- | :--- |
| **Found a New County** | `d_` | Independent `c_` ruler | `≥ 3` settled `c_` holdings |
| **Found a New Duchy** | `k_` | Independent `d_` ruler | `≥ 3` `d_` counties **or** `≥ 12` settled `c_` holdings |
| **Found a New Kingdom** | `e_` | Independent `k_` ruler | `≥ 3` `k_` duchies **or** `≥ 45` settled `c_` holdings |
| **Found a New Empire** | `h_` | Independent `e_` ruler | `≥ 3` `e_` kingdoms **or** `≥ 180` settled `c_` holdings *(non-true-hegemony)* |

### 4.6 Tier-Shifted Casus Belli Framework (`common/casus_belli_types/`)
Because neither MPE nor *All Baronies Are Counties* overrides vanilla CBs, `mpe867_` adapts CK3 1.21.1 Casus Belli to match the +1 tier shift so wars preserve historical scale and pacing:
- **Barony-Level (`c_`) — Fast Border / Barony Wars:**
  - Keep `county_conquest_cb`, `individual_county_de_jure_cb`, `minor_religious_war`, `nomadic_conquest_cb`, `china_seize_county_cb`, and `trade_county_conquest_cb` targeting `c_`, with **prestige/piety costs reduced to ~30% of vanilla** and **truce duration set to 2 years** (instead of 5 years).
- **County-Level (`d_`) — Baseline County Wars:**
  - Rebalance vanilla Duchy-tier CBs (`duchy_conquest_cb`, `individual_duchy_de_jure_cb`, `religious_war`, `nomadic_conquest_duchy_cb`, `china_seize_duchy_cb`, `seize_realm_duchy_cb`) to vanilla County-war prestige/piety costs and availability.
- **Duchy-Level (`k_`) — Everyday Duchy Wars:**
  - Provide/promote `target_title_tier = kingdom` equivalents for core Duchy CBs: **De Jure Duchy War**, **Duchy Conquest**, **Duchy Holy War** (repeatable, not once-per-lifetime), `imperial_reconquest_cb`, `admin_barbarian_conquest_cb`, `imperial_expedition_cb`, `japan_imperial_reconquest_cb`, and `fp1_scandi_adventurer_conquest`.
- **Kingdom-Level (`e_`) — Major / Once-Per-Lifetime Wars:**
  - Promote vanilla Kingdom-tier major wars from `target_title_tier = kingdom` → **`empire`** (`e_`): `major_religious_war`, `invasion_war`, `clan_invasion_war`, `mongol_invasion_war`, `mpo_nomad_invasion_cb`, `chinese_reunification_cb`, `seize_realm_kingdom_cb`, and `hungarian_migration_cb`.
- **Empire / Hegemony-Level (`h_`) — Realm-Wide Imperial Wars:**
  - Promote `mongol_realm_invasion_war`, `pax_romana_invasion_war`, and `dissolve_empire_war` from `tier_empire` → **`tier_hegemony`** (`h_`).
- **Dynamic, Faction, & Utility CBs:**
  - `vassalization_cb`: raise max target tier from `tier_duchy` → **`tier_kingdom`** (`k_`) and rescale realm-size caps to settled `c_` count.
  - `nation_fracturing_faction_war`: shift minimum target tier from `tier_kingdom` → **`tier_empire`** (`e_`).
  - `claim_cb`: rescale prestige costs per claimed tier so `c_`/`d_` claim wars match barony/county scale.
  - Custom `mpe867_hegemony_partition_war_cb` implements the §4.4 Option B Confederate Partition Hegemony Civil War.
- **Universal `h_`-Tier Imperial Conquest (`mpe867_imperial_conquest_cb`) & Legend Reset:**
  - **Availability:** Any independent **`h_` ruler** with **Fame ≥ 4** (*Exalted Among Men*, or **≥ 3** with `trait:conqueror`), targeting any neighboring (`neighbor_land_or_water`) de jure **`h_` empire** (`target_title_tier = hegemony`), with no Roman/Administrative/story-cycle restrictions.
  - **Cost & Guardrails:** `3,000` base Prestige (scaled by `common_cb_prestige_cost_multiplier`), `1,000` Piety + `-150` Legitimacy against same-faith/astray rulers (`0` Piety/Legitimacy penalty against hostile/evil faiths); **once per lifetime** (`mpe867_used_imperial_conquest_cb` flag). Clean `conquest_cb_title_transfer` inside the target `h_` on victory; heavy Prestige (`-2,000`), Legitimacy (`-250`), and gold reparations on defeat.
  - **Mythical Legend Completion Reset (`common/legends/legend_types/00_legends.txt`):** Completing any **Mythical Legend** (`legend_quality = mythical`) clears `mpe867_used_imperial_conquest_cb` (restoring 1 fresh use, non-stacking) and grants a one-use bonus by legend type: **Heroic** = `−50%` Prestige cost; **Legitimizing** = waives `-150` Legitimacy penalty; **Holy** = waives `1,000` Piety cost.

### 4.7 Tier-Shifted Core Defines, Modifiers, & Buildings
To keep CK3 1.21.1's balance, AI, and performance aligned with the +1 tier shift (`c_` Barony, `d_` County, `k_` Duchy, `e_` Kingdom, `h_` Empire):
- **Royal Court (`common/defines/`):** Set `MIN_ROYAL_COURT_TIER = "empire"` so Royal Courts belong to Kings (`e_`) and Emperors (`h_`), not promoted Dukes (`k_`).
- **Held Duchy Penalty (`common/defines/` + scripted modifier):** Set `TOO_MANY_DUCHIES_OPINION = 0` (removing the penalty on holding `d_` Counties) and add a scripted `-15` vassal opinion modifier when an `e_`/`h_` ruler personally holds `> 2` `k_` (Duchy) titles.
- **Tier Modifiers (`common/modifiers/00_basic_modifiers.txt`):**
  - Balanced Historical `domain_limit` (remembering `unsettled_holding` does not count): `c_` = `3`, `d_` = `6`, `k_` = `9`, `e_` = `12`, `h_` = `15`.
  - `vassal_limit`: `d_` = `15`, `k_` = `30`, `e_` = `50`, `h_` = `75`.
  - `knight_limit`: `c_` = `1`, `d_` = `2`, `k_` = `3`, `e_` = `4`, `h_` = `6`.
  - `accolades`: locked for `c_` Barons and `d_` Counts; unlocked at `k_` Duke (`1`), `e_` King (`2`), `h_` Emperor (`3`).
  - Shift `held_*_modifier` monthly prestige down 1 tier; keep `ai_war_chance = -0.9` on `c_` Barons only so `d_` Counts remain active.
- **Title Creation, MAA, Legitimacy, & Activities:**
  - Shift `CREATE_TITLE_GOLD_COST`, `CREATE_TITLE_LEGITIMACY_GAIN`, `DESTROY_TITLE_LEGITIMACY_LOSS`, base Men-at-Arms regiment caps, Legitimacy expectations, court amenity costs, and activity costs down 1 tier (`d_` ≈ vanilla County, `k_` ≈ Duchy, `e_` ≈ Kingdom, `h_` ≈ Empire).
- **Duchy Capital Buildings (`common/buildings/`):**
  - Keep vanilla-strength Duchy Buildings, but gate `can_construct_potential` so they can only be built in the **de jure capital of a `k_` title (Duchy)** (~1,153 capitals instead of 5,665 `d_` counties).
- **De Jure Drift (`common/defines/`):**
  - Set `DE_JURE_DRIFT_YEARS = 80` (shortened from 100 to complement Confederate Partition's dynamic de jure splits across `d_ → k_ → e_ → h_`).
- **Diplomacy, Culture, Religion, Legends, & DLC Governments:**
  - Shift hardcoded `tier_duchy`/`tier_kingdom`/`tier_empire` gates up +1 tier across factions, diplomacy/alliances, culture/religion decisions (Head of Faith, Hybridize/Diverge), Admin/Celestial governorships, Silk & Silver Merchant Republics, and MPO Nomadic dominance tiers.
  - Scale Legend spread thresholds (~2–3×) to account for `c_`-level barony granularity.
- **Dynasty Renown, Ransom, Title Prestige, & Diplomatic Acceptance:**
  - **Dynasty Renown (`00_defines.txt`):** Shift `MONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER`, `*_SPOUSE`, and `HEAD_MONTHLY_PRESTIGE_GAIN_PER_TITLE_TIER` down 1 slot (`c_` = `0.125`, `d_` = `0.25`, `k_` = `0.5`, `e_` = `1.0`, `h_` = `2.0`, with True Hegemonies receiving a scripted `+1.0` bonus).
  - **Ransom & Title Prestige (`00_defines.txt`):** Shift `RANSOM_COST_BY_TIER` down 1 tier (`c_` = `25g`, `d_` = `50g`, `k_` = `100g`, `e_` = `200g`, `h_` = `500g`) and `CREATE_TITLE_PRESTIGE_GAIN` / `USURP_TITLE_PRESTIGE_GAIN` down 1 tier (`d_` = `150`, `k_` = `300`, `e_` = `400`, `h_` = `500`).
  - **Offer Vassalization (`offer_vassalization_interaction`):** Shift the "I am a King" refusal penalty from `tier_kingdom` → **`tier_empire`** (`e_`) so `e_` Kings can diplomatically vassalize neighboring `k_` Dukes.
  - **Fabricate Claim (`task_fabricate_claim` / `court_chaplain_task.0301`):** Lower `c_` Barony claim cost/time (~50%), make `d_` County claims (`scope:county.duchy`) readily fabricable at vanilla county-claim cost, and add a high-Learning bonus roll to fabricate **`k_` Duchy claims** (`scope:county.kingdom` via `add_unpressed_claim = scope:kingdom`) at vanilla duchy-claim cost.
  - **Struggles & Situations (`Iberian Struggle`, `Iranian Intermezzo`):** Shift ending decision tier gates +1 (`tier_kingdom` → `tier_empire`, `tier_empire` → `tier_hegemony`) and align county-count thresholds with settled `c_` / `d_` counts.
- **`867.1.1` Starting Title & Barony Vassal Allocation (`history/titles/`):**
  - Capital/castle `c_` baronies and all `unsettled_holding` `c_` baronies are held directly by their parent `d_` holder (satisfies Gate `V-HISTORY`).
  - Non-capital `city_holding` and `church_holding` `c_` baronies at `867.1.1` are assigned to generated Republic / Theocratic `c_`-tier vassals under their parent `d_` holder (preventing immediate wrong-holding penalties for feudal/clan/tribal rulers).
  - Post-867 continuity titles (e.g., `e_leon`, `e_galicia`, `e_castilla`, `e_upper_burgundy`) start uncreated (`holder = 0`) at `867.1.1` so Confederate Partition forms them organically on succession.
  - Optional `data/867_ruler_overrides.json` supports hand-curated `867.1.1` ruler, liege, and title overrides.

### 4.8 Regional Flavorization & Mechanical Overrides
All 8 regional MPE flavorization files (`existing_mods/3726274827/common/flavorization/`) plus vanilla CK3 1.21.1 regional flavorization & government tier hooks are shifted +1 tier in Milestone 3:
- **East Asia (Tang China, Heian Japan, Korea, SE Asia):**
  - *China (`h_china`):* Township (`Zhen`) / County (`Xian`) / Prefecture (`Zhou`/`Fu`) / Circuit (`Dao`/`Jiedushi`) / Son of Heaven (`h_china`); flattened `e_` circuits directly under `h_china`; Celestial exam/merit ranks shifted +1.
  - *Japan:* Estate (`Shōen`) / District (`Gun`) / Province (`Kuni`) / Shogunate-Realm / *Tennō*; *Ritsuryō*/*Sōryō* bloc & Shogunate tier gates shifted +1.
  - *SE Asia:* Mandala Radiance / *Devaraja* tier gates shifted +1.
- **Byzantium & Orthodox (`h_byzantium`, Roads to Power Admin):**
  - *Kastron* / *Tourma* (*Tourmarchēs*) / Theme (*Strategos*/*Doux*) / *Despotate* / *Basileus* (`h_byzantium`); Administrative governorship baseline shifted `d_` → `k_` (Themes), Imperial Acclamation/Co-Emperor `e_` → `h_`, Influence/Estate tier checks +1.
- **Frankish / Carolingian / HRE:**
  - Castellan-Abbot-Mayor / Count (*Comes*/*Graf*) / Duke-Margrave (*Dux*/*Herzog*) / King (*Rex*) / Emperor (`h_carolingian`, `h_germany`); Princely Elective electors shifted `d_`/`k_` → `k_`/`e_`; *Form HRE* & *Restore Carolingian Borders* updated to shifted `e_`/`h_` keys.
- **Islamic World (Clan & Caliphate):**
  - *Qasba*/*Ribat* / *Amil* (*Kura*/*Iqlim*) / Emir-Wali (*Vilayet*/*Jund*) / Sultan-Malik / Caliph-Shahanshah (`h_dar_al_islam`); scale Clan Tax Jurisdiction slots for `d_`/`k_` vassal density; align Caliphate HoF & *Dar al-Islam* decisions with shifted `e_`/`h_` titles.
- **Mediterranean Republics & Hanse (Silk & Silver):**
  - *Fondaco*-Burgh / Commune (*Podestà*) / Serene Republic (*Doge*) / Grand Republic / `h_roman_republic`; shift Merchant Republic & Trade League tier caps (`<= tier_duchy` → `<= tier_kingdom`), Guelph-Ghibelline checks, and Burgher CBs +1.
- **Celtic, Norse, Baltic, & Slavic Tribal Realms:**
  - Shift all 8 existing MPE flavorization files +1 (Ireland: *Dún*/*Túath*/*Cóiced*/*Ard Rí*; Norse: *Skáli*/*Fylki*/*Jarl*/*Konungr*; Slavic/Rus: *Grad*/*Opole*-*Župa*-*Volost*/*Zemlya*/*Knyaz*/*Velikiy Knyaz*; Baltic/Finnic: *Piliskalnis*/*Kihelkond*-*Valsčius*/*Žemė*/*Kunigas*).
  - Ensure *Adopt Feudal Ways* checks **settled** `c_` holdings (not blocked by `unsettled_holding`) and shift Tanistry/Scandinavian Elective gates +1.
- **Eurasian Steppe (Khans of the Steppe / MPO):**
  - *Aul* / *Aimag*-Clan / *Orda*-*Beg* / *Khan*-*Ulus* / *Khagan* (`h_`); shift Nomadic Dominance tier thresholds +1 (`d_`→`k_`, `k_`→`e_`, `e_`→`h_`) and *Greatest of Khans* requirements; verify `unsettled_holding` compatibility with steppe grazing/herd mechanics.
- **India & Sub-Saharan Africa:**
  - *India:* *Grama* / *Vishaya*-*Nadu* / *Raja*-*Samanta* / *Maharaja* / *Samrat*-*Chakravartin* (`h_india`); update *Become Chakravarti* to unite `h_pratihara`, `h_deccan`, `h_gauda` into `h_india` True Hegemony.
  - *Africa:* Village-Oasis / *Kafu*-*Shum* / *Ras*-*Farba* / *Negus*-*Mansa* / *Negusa Nagast*-*Ghana*-*Mai*; shift tribal/feudalization triggers for Africa.
- **Standalone Policy:** `mpe867_` is strictly standalone on top of Vanilla CK3 + *MPE for AUH* and contains zero third-party *Culture Expanded* or *EPE* code or culture keys. Any third-party compatibility patches are maintained separately outside this repository.

---

## 5. 867 Historical Adaptation & `tarraconian_hre` Cross-Checking

### 5.1 Rollout Strategy
- **Day 1 Full-Map Baseline:** Generate a complete, syntactically valid tier-shifted provenance graph for all ~27,600 MPE provinces so the entire map is playable and inspectable immediately.
- **Prioritized Regional 867 Passes:** Revise `k_audits/` drafts and complete regional 867 historical divisions macro-region by macro-region (`western_europe` → `central_northern_europe` → `mediterranean_mena` → `eastern_europe_steppe` → `east_se_asia` → `india` → `africa`), preserving full `based_on` provenance per `docs/PROVENANCE_SCHEMA.md`.

### 5.2 Read-Only Integration with `~/code/personal/tarraconian_hre`
- **Inputs Consumed:**
  - `data/anachronicity_audit/barony_audit_e_*.json` (47 empire files, `schema_version: 2.0.1`, ~11,297 vanilla baronies): joined by exact `barony_key` (`b_*`) against MPE's barony inventory. Imports `anachronism_type`, `is_historical_at["867"]`, `first_mention_year`, `first_mention_attestation`, `eponym`, `natural_proper_name`, `historical_names`, and `source_url`.
  - `data/natural_tribal_replacements/barony_natural_tribal_replacements_e_*.json`: pre-867 hydronym/natural/tribal candidate names for anachronistic baronies.
  - `audit_discrepancy_register.md`: pre-867 county resolution reference.
- **Strictly Excluded:**
  - Tarraconian / Rhine-Moselle phonological sound-law rewrites.
  - `House Kestenholz` cadet branch realignment rules.
  - Save-derived `x_script_*` dynamic hierarchy.
- **MPE Coverage Handling:**
  - Matched keys receive automated `historicity_867` metadata in their provenance record.
  - MPE-only provinces not present in vanilla CK3 are tagged `anachronism_type: "unmatched_mpe_province"` so regional 867 audit agents know which provinces still need manual/historical verification.

### 5.3 Post-867 Continuity Subdivision Rule (Applies Across `h_`, `e_`, `k_`, `d_`)
- **Rule:** If a title existed in 867 and was historically **subdivided into smaller child titles even after 867**, those subdivided child titles SHOULD be modeled—provided **institutional or territorial continuity** exists between the parent title and its subdivided children.
- **Confederate Partition Tier-Matching Rule:**
  - When an 867 title at tier $T$ (`e_`, `k_`, or `d_`) historically split into **independent peer realms** of the same tier (e.g., Kingdom of Asturias `e_asturias` → Kingdoms of Asturias, León `e_leon`, Galicia `e_galicia`, Castile `e_castilla`; Lotharingia → Upper Burgundy `e_upper_burgundy`; Bavaria → Bavaria & Carinthia), the subdivided titles MUST be placed at **the same tier $T$** as de jure siblings under tier $T+1$ (with `based_on.continuity_parent` pointing to the original tier-$T$ title) so **CK3 Confederate Partition** creates them organically on succession.
  - Only **subordinate vassal** divisions (e.g., a bishopric, march, or sub-duchy carved inside a kingdom that never became an independent peer kingdom) sit at tier $T-1$.
- **Continuity Condition:**
  - **Included:** Organic post-867 subdivisions of a continuous parent realm/province/duchy/county (e.g., Asturias subdividing into León, Galicia, Castile, and Portugal; Carolingian kingdoms/stem duchies subdividing into historic peer kingdoms/duchies; continuous Rus principalities subdividing into regional appanages; Tang/post-Tang circuit subdivisions; Byzantine theme subdivisions; Indian/Islamic regional sub-kingdoms).
  - **Excluded:** Discontinuous external, colonial, or early-modern/modern creations with no organic continuity from the 867 parent (e.g., Teutonic *Ostsiedlung* fortresses like Marienburg/Königsberg, 12th-c. Outremer Crusader castles, 18th–20th c. imperial/railway/Soviet foundations like Baranovichi or Suvorov).
- **Provenance Requirement:** Any post-867 continuity-subdivided child title records `based_on.continuity_parent` (the continuous 867 parent title key or historical parent entity) and explains the subdivision continuity in `based_on.notes`.

---

## 6. Local Web Map Application (`tools/map_pipeline/` + `web/`)

### 6.1 Data Pipeline (`tools/map_pipeline/`)
Written in **Python 3** (using `Pillow`/`numpy` for fast `9216 × 4608` image processing):
1. Reads `existing_mods/3726274827/map_data/provinces.png` and `definition.csv`.
2. Converts RGB pixel values into a compact `uint16` province-ID raster + pre-rendered PNG tile pyramid (or tiled WebGL/Canvas lookup tiles) and computes per-province bounding boxes, centroids, and adjacency lists.
3. Parses MPE baseline titles, `data/provenance/*.json`, `tarraconian_hre` historicity joins, and (once generated) `mod/mpe867/` files into static JSON bundles in `web/public/data/`.
4. Outputs a pipeline manifest (`manifest.json`) with province counts, build timestamp, and validation summary.

### 6.2 Frontend Application (`web/`)
Built with **Vite + TypeScript + React + Canvas/Leaflet**:
- **Map Viewport:** Smooth pan/zoom over the `9216 × 4608` map using Leaflet CRS.Simple + custom Canvas/WebGL layer coloring provinces dynamically by active map mode, with instant hover/click province picking via province-ID lookup.
- **Map Modes:**
  1. `c_` — Barony / Shifted County
  2. `d_` — Shifted County (vanilla County equivalent)
  3. `k_` — Shifted Duchy (867 pagi/shires/themes)
  4. `e_` — Shifted Kingdom
  5. `h_` — Shifted Empire / Hegemony (visually distinguishes true hegemonies vs. shifted empires)
  6. `holding` — 867 Holding Type (`castle`, `city`, `church`, `tribal`, `nomad`, `herder`, `temple_citadel`, `unsettled_holding`)
  7. `historicity` — 867 Historicity (`attested_pre_867`, `anachronistic`, `unmatched_mpe_province`)
  8. `audit` — Provenance Revision Status (`verified`, `reviewed`, `draft`, `error`)
- **Title Inspector Sidebar:**
  - Click any province to inspect its full clickable de jure chain (`b_ → c_ → d_ → k_ → e_ → h_`).
  - Displays base English name, all `cultural_names`, 867 de facto holder, holding type, province ID, and coordinates.
  - **Provenance Panel:** Displays `based_on.mpe_titles`, `based_on.historical_entity`, `based_on.historical_type`, `based_on.notes`, `historicity_867` attestation details, and links to source files.
- **Search & Comparison:**
  - Instant search by title key, English name, cultural name, or province ID (pans/zooms to selection).
  - Baseline vs. 867 Shifted toggle to visually compare MPE baseline borders against revised 867 divisions.
