# East Asia Mechanical & Flavorization Overrides (`mpe867_`)

This specification records every concrete CK3 1.21.1 (*All Under Heaven*) title hook, trigger, decision, scripted effect, and flavorization override required by the `+1` tier shift across East Asia. The Milestone 3 mod generator (`mod/mpe867/`) compiles directly from these rules (cross-checked against vanilla 1.21.1 in `V-VANILLA`).

---

## 1. Japan (`east_se_asia/h_japan.json`)

### 1.1 Title Key & Tier Mapping
- `e_japan` → **`h_japan`** (`is_true_hegemony = false`; excluded from `mpe867_is_true_hegemony_trigger`)
- `k_chrysanthemum_throne` → **`e_chrysanthemum_throne`** (standalone titular figurehead `e_`, `parent: null`, `capital: c_kyo`)
- `k_yamato`, `k_azuma`, `k_tsukushi` → **`e_yamato`**, **`e_azuma`**, **`e_tsukushi`** (*Dazaifu*)
- `d_*` circuits → **8 historical Gokishichidō `k_`** (`k_kinai`, `k_tokaido`, `k_tosando`, `k_hokurikudo`, `k_sanindo`, `k_sanyodo`, `k_nankaido`, `k_saikaido`)
- `c_*` provinces → **66 historical Ritsuryō *Kuni* `d_`** (+ Mutsu/Dewa in `h_amur.json`)
- `b_*` baronies → **`c_*`** (*Gun* / *Shōen*)

### 1.2 Required Paradox Script Overrides (Milestone 3)
1. **`common/landed_titles/` (`h_japan` & `e_chrysanthemum_throne`):**
   - Port `personal_relation_entry` and `personal_relation_vassal = { has_title = title:e_chrysanthemum_throne }` onto `h_japan`.
   - Emit `e_chrysanthemum_throne` with `landless = yes`, `figurehead = yes`, `allow_domicile = no`, `always_follows_primary_heir = yes`, `definite_form = yes`, `can_create = { always = no }`, `dlc_feature = all_under_heaven`, and its `posthumous_regnal_*_names` + `personal_relation_entry`.
   - Shift `japan_government_japan_kingdom_restriction_trigger = yes` onto `e_yamato`, `e_azuma`, `e_tsukushi`.
   - Shift `japan_government_japan_duchy_restriction_trigger = yes` onto the 8 Gokishichidō `k_` circuits.
2. **Vanilla Reference Overrides (`V-VANILLA`):**
   - Override all vanilla `title:e_japan` → `title:h_japan` and `title:k_chrysanthemum_throne` → `title:e_chrysanthemum_throne` references across Ceremonial Regent (*Kampaku*), *Shogun*, *Insei*, Restore Direct Imperial Rule, and Establish Shogunate scripts.
   - Shift Ritsuryō / Sōryō / Bloc appointment and conversion tier checks by `+1` (`d_` = *Kokushi* governorship, `k_` = *Dō* circuit).
3. **Flavorization (`common/flavorization/mpe867_east_asia_flavorization.txt`):**
   - `h_japan`: *Kampaku* / *Shōgun* / *Daijō-daijin* (Ritsuryō/Sōryō top liege)
   - `e_chrysanthemum_throne`: *Tennō*
   - `e_` (`e_tsukushi` / `e_azuma` / `e_yamato`): *Dazai no Sotsu* / Regional Viceroy
   - `k_` (Gokishichidō): *Azechi* / Circuit Commissioner
   - `d_` (*Kuni*): *Kokushi* / *Kami* (Ritsuryō) or *Shugo* / *Daimyō* (Sōryō)
   - `c_` (*Gun*): *Gunji* / *Jitō*

---

## 2. Korea (`east_se_asia/h_samhan.json`)

### 2.1 Title Key & Tier Mapping
- `e_goryeo` → **`h_samhan`** (`is_true_hegemony = false`; excluded from `mpe867_is_true_hegemony_trigger`)
- `k_yongson_throne` → **`e_yongson_throne`** (standalone titular figurehead `e_`, `parent: null`, `capital: c_Goryeo_Gaeseong_Gaeseong`)
- `k_goguryeo`, `k_silla`, `k_baekje` → **`e_goguryeo`**, **`e_silla`**, **`e_baekje`**
- `d_*` provinces → **Silla's 9 *Ju* `k_`** (`k_gyeongju`, `k_sangju`, `k_jinju`, `k_myeongju`, `k_sakju`, `k_hanju`, `k_chungju`, `k_jeonju`, `k_muju`) + `k_paegang`, `k_tamna`, and post-867 continuity `k_songak`, `k_haeju`
- `c_*` prefectures → **`d_*`** (*Gun* / *Sogyeong*)
- `b_*` baronies → **`c_*`** (*Hyeon*)

### 2.2 Required Paradox Script Overrides (Milestone 3)
1. **`common/landed_titles/` (`h_samhan`, `e_yongson_throne`, `e_silla`/`e_baekje`/`e_goguryeo`):**
   - On `h_samhan`:
     - Port `e_goryeo.can_create` (blocking administrative/meritocratic Korean rulers from normal creation outside the unification decision, gated on `mpe867_is_true_hegemony_trigger` / standard empire projection rather than hegemony projection).
     - Port `personal_relation_entry` and `personal_relation_vassal = { has_title = title:e_yongson_throne }`.
   - On `e_goguryeo`, `e_silla`, `e_baekje`:
     - Port the `can_create` blocker shifted from `e_goryeo` → `h_samhan`:
       ```paradox
       can_create = {
           custom_tooltip = {
               text = unify_goryeo_decision_blocker_tt
               NOT = {
                   top_liege = {
                       has_title = title:h_samhan
                       has_government = meritocratic_government
                   }
               }
           }
       }
       ```
   - Emit standalone `e_yongson_throne` with `landless = yes`, `figurehead = yes`, `allow_domicile = no`, `always_follows_primary_heir = yes`, `definite_form = yes`, `can_create = { always = no }`, and `personal_relation_entry` (mirroring `existing_mods/3726274827/common/landed_titles/05_goryeo.txt#L1718-L1768`).
2. **MPE Tributary Setup Overrides (`common/scripted_effects/00_tributary_setup_effects.txt`):**
   - Replace `title:k_silla` → `title:e_silla` (lines 1086, 1239) and `title:e_goryeo` → `title:h_samhan`.
3. **Vanilla Decision & Meritocratic Government Overrides (`V-VANILLA`):**
   - Override `unify_goryeo` / Later Three Kingdoms unification decision and Goryeo Military Regime / Ceremonial Monarch scripts to target `title:h_samhan`, `title:e_yongson_throne`, and `title:e_silla` / `title:e_baekje` / `title:e_goguryeo`.
   - Shift `meritocratic_government` governor appointment and merit-rank tier checks by `+1` so **`k_`** = provincial *Ju / Do* governorship (*Dodok* / *Anchal-sa*) and **`d_`** = *Gun / Sogyeong* sub-prefecture (*Gunsu* / *Taesa*).
4. **Flavorization (`common/flavorization/mpe867_east_asia_flavorization.txt`):**
   - `h_samhan`: *Wang* / *Taewang* (King / Great King of Samhan)
   - `e_yongson_throne`: Ceremonial *Wang*
   - `e_` (`e_silla`, `e_baekje`, `e_goguryeo`): *Wang* (Later Three Kingdoms peer monarchs)
   - `k_` (*Ju* / *Do*): *Dodok* / *Chonggwan* (Provincial Governor)
   - `d_` (*Gun* / *Sogyeong*): *Taesa* / *Gunsu* (Prefect)
   - `c_` (*Hyeon*): *Hyeollyeong* (Magistrate)

---

## 3. China (`east_se_asia/h_china.json` + `east_se_asia/titular_hegemonies.json`)

### 3.1 Title Key & Tier Mapping
- `h_china` → **`h_china`** (`capital = c_changan`, `is_true_hegemony = true`; sole de jure true hegemony in `mpe867_is_true_hegemony_trigger`)
- Vanilla 5 intermediate `e_` (`e_zhongyuan`, `e_yongliang`, `e_jingyang`, `e_liangyi`, `e_lingnan`) → **flattened out of de jure tree** and preserved as **titular Division-era `h_`** (`h_zhongyuan`, `h_yongliang`, `h_jingyang`, `h_liangyi`, `h_lingnan`) in `east_se_asia/titular_hegemonies.json`
- Vanilla `k_*` circuits → **`24` de jure `e_` Circuits (*Dào*)** directly under `h_china` (after transferring independent `e_nanzhao` to `h_suvarnabhumi`)
- Vanilla `d_*` commands → **`k_*`** (*Fānzhèn / Jiedushi* military governorates)
- Vanilla `c_*` prefectures → **`d_*`** (*Zhōu / Fǔ* prefectures)
- Vanilla `b_*` counties → **`c_*`** (*Xiàn* counties)

### 3.2 Required Paradox Script Overrides (Milestone 3)
1. **`common/landed_titles/` (`h_china` & titular Division `h_`):**
   - Preserve verbatim on `h_china`: `disable_regnal_numbers = always`, `can_create`, `can_create_on_partition`, and `can_destroy` gated on `NOT = { exists = situation:dynastic_cycle }` (from `existing_mods/3726274827/common/landed_titles/02_china.txt#L11-L30`).
   - Do **not** attach `rule_title_creation_imperial_power_projection_title_creation_trigger` to the `24` de jure `e_` Circuits under `h_china` so Celestial governors can legally hold them.
   - Gate `h_zhongyuan`, `h_yongliang`, `h_jingyang`, `h_liangyi`, `h_lingnan` so they are uncreatable while `h_china` is unified and usable as regional claimant titles during Dynastic Cycle Division/Chaos eras.
2. **Dynastic Cycle (`situation:dynastic_cycle`) Overrides (`V-VANILLA`):**
   - Override vanilla references to `title:e_zhongyuan`, `title:e_yongliang`, `title:e_jingyang`, `title:e_liangyi`, `title:e_lingnan` to target `title:h_zhongyuan`..`title:h_lingnan` (or the 24 de jure `e_` circuits directly during Division Era fragmentation).
3. **Celestial Government (`celestial_government`) +1 Tier Shift (`V-VANILLA`):**
   - Shift Celestial appointment, Imperial Examination merit-rank requirements, Treasury/Budget distribution, and Grand Secretariat/Ministry interactions so:
     - **`e_`** (*Dào* Circuit) = Grand Circuit Governor (*Guanchashi* / Grand *Jiedushi*, Merit Ranks 1–2)
     - **`k_`** (*Fānzhèn*) = Military/Regional Governor (*Jiedushi* / *Dudu*, Merit Ranks 3–4)
     - **`d_`** (*Zhōu / Fǔ*) = Prefect (*Cishi* / *Fuyin*, Merit Ranks 5–6)
     - **`c_`** (*Xiàn*) = County Magistrate (*Xianling*, Merit Ranks 7–9)
4. **MPE Tributary / Silk Road Script Reference Shifts:**
   - Shift `00_tributary_setup_effects.txt` references from old Chinese `k_*` circuits (`k_henan`, `k_guannei`, `k_annan`, `k_nanzhao`, etc.) to their shifted `e_*` keys.
5. **Flavorization (`common/flavorization/mpe867_east_asia_flavorization.txt`):**
   - `h_china`: *Huángdì* / Son of Heaven
   - `e_` (*Dào*): *Guāncháshǐ* / Grand Circuit Governor
   - `k_` (*Fānzhèn*): *Jiédùshǐ* / Military Governor
   - `d_` (*Zhōu / Fǔ*): *Cìshǐ* / *Fǔyǐn* (Prefect)
   - `c_` (*Xiàn*): *Xiànlìng* (County Magistrate)

## 4. Northern Frontier (`east_se_asia/h_andong.json` & `east_se_asia/h_amur.json`)

### 4.1 Title Key & Tier Mapping
- `h_andong` (*Andong*, `4 e_`: `e_balhae`, `e_khitan`, `e_raole`, `e_shiwei`) and `h_amur` (*Amur*, `3 e_`: `e_amur`, `e_aynumosir`, `e_hitakami`) are ordinary shifted empires (`is_true_hegemony = false`).
- `e_balhae` absorbs `e_mohe`'s 5 eastern Balhae *Bu* prefectures (`12 k_` total covering Balhae's 867 5-Capital / 15-*Bu* administration).

### 4.2 Required Paradox Script Overrides (Milestone 3)
1. **Non-True-Hegemony Gating:** `mpe867_is_true_hegemony_trigger` returns `no` for `h_andong` and `h_amur`.
2. **Balhae Meritocratic Government (`e_balhae`):** inherits Korea's `+1` `meritocratic_government` tier shift (`e_` = Kingdom of Balhae, `k_` = *Bu* governor / *Dodok*, `d_` = *Ju* prefect / *Jasa*, `c_` = *Hyeon*).
3. **Nomadic / Tribal Scaling:** `e_khitan`, `e_raole`, `e_shiwei`, `e_amur`, `e_aynumosir`, and `e_hitakami` require only standard `+1` nomadic/tribal flavorization (plus optional Yamato Ritsuryō flavorization on `e_hitakami` = *Chinjufu-shōgun* if held by Japan).
4. **MPE Tributary Setup References (`00_tributary_setup_effects.txt`):** shift `title:k_balhae` → `title:e_balhae`.

## 5. Southeast Asia (`h_suvarnabhumi`, `h_kambuja`, `h_srivijaya`, `h_nusantara`, `h_lusung`)

### 5.1 Title Key & Tier Mapping
- `h_suvarnabhumi` (`e_pagan`, `e_arakan`, `e_dvaravati`, `e_nanzhao`), `h_kambuja` (`e_angkor`, `e_champa`, `e_sikhottabong`), `h_srivijaya` (`e_malayadvipa`, `e_langkasuka`), `h_nusantara` (`e_yavakadvipa`, `e_tanjungnagara`, `e_sulawesi`, `e_maluku`, capital in Java/Mataram), and `h_lusung` (`e_lusung`, `e_kabisay-an`, `e_liuqiu`, capital `c_PHI_Tondo`) are ordinary shifted empires (`is_true_hegemony = false`).

### 5.2 Required Paradox Script Overrides (Milestone 3)
1. **Non-True-Hegemony Gating:** `mpe867_is_true_hegemony_trigger` returns `no` for `h_suvarnabhumi`, `h_kambuja`, `h_srivijaya`, `h_nusantara`, and `h_lusung`.
2. **Mandala Government (`mandala_government`) & Devaraja Scaling (`V-VANILLA`):**
   - Shift Mandala / Devaraja / tributary-submission / Adopt Mandala tier checks by `+1` (`tier_duchy` → `tier_kingdom`, `tier_kingdom` → `tier_empire` for `e_angkor`, `e_pagan`, `e_dvaravati`, `e_malayadvipa`, `e_yavakadvipa`).
   - Audit Mandala direct domain limits against settled `c_` counts inside capital `d_` counties (relying on `unsettled_holding` exclusion + sub-vassals for secondary settled `c_` holdings).
3. **Wanua Government (`wanua_government`):**
   - Shift Adopt Mandala / chiefdom tier checks by `+1` (`tier_duchy` → `tier_kingdom`).
4. **MPE Tributary Setup References (`00_tributary_setup_effects.txt`):**
   - Shift `title:e_srivijaya.holder` (line 1147) → `title:h_srivijaya.holder`, plus any `k_angkor`/`k_champa`/`k_pagan`/`k_mataram` → `e_*` references.
5. **Flavorization (`common/flavorization/mpe867_east_asia_flavorization.txt`):**
   - `h_`: *Chakravartin* / *Maharajadhiraja*
   - `e_`: *Devaraja* / *Maharaja* / *Paramount Datu*
   - `k_`: *Raja* / *Lakan*
   - `d_`: *Adipati* / *Datu*
   - `c_`: *Mandalika* / *Barangay Head*

---

## 6. South Asia (`india/h_pratihara.json`, `h_gauda.json`, `h_deccan.json`, `titular_hegemonies.json`)

### 6.1 Title Key & Tier Mapping
- `h_india` (`is_titular = true`, `is_true_hegemony = true`) — Chakravarti super-hegemony formed by decision.
- `e_rajastan` → **`h_pratihara`** (*Aryavarta*, `12 e_`), `e_bengal` → **`h_gauda`** (*Gauda*, `8 e_`, retaining autonomous hill kingdoms `e_jaintia` and `e_manipur`), `e_deccan` → **`h_deccan`** (*Dakshinapatha*, `10 e_`) — all `is_true_hegemony = false`.

### 6.2 Required Paradox Script Overrides (Milestone 3)
1. **`Become Chakravarti` / `Unite India` Decision (`common/scripted_effects/00_major_decisions_scripted_effects.txt`, lines 4571–4653):**
   - Replace hardcoded `title:e_rajastan`, `title:e_bengal`, and `title:e_deccan` with **`title:h_pratihara`**, **`title:h_gauda`**, and **`title:h_deccan`**.
   - Drift all constituent **`e_`** (shifted kingdoms) from `h_pratihara`, `h_gauda`, and `h_deccan` directly under `h_india`, then destroy `h_pratihara`, `h_gauda`, and `h_deccan` (never destroying the shifted kingdom `e_bengal`).
2. **MPE On-Action (`common/on_action/MEP_on_actions.txt`, line 1343):**
   - Remove or override `title:k_arakan = { set_de_jure_liege_title = title:e_bengal }` so it does not attempt an invalid tier drift on shifted `k_arakan` / `e_bengal`.
3. **True-Hegemony Gating (`mpe867_is_true_hegemony_trigger`):**
   - Return `yes` for `h_india`; return `no` for `h_pratihara`, `h_gauda`, and `h_deccan`.
4. **Flavorization (`common/flavorization/mpe867_south_asia_flavorization.txt`):**
   - `h_india`: *Chakravarti* / *Samrat*
   - `h_` (`h_pratihara`, `h_gauda`, `h_deccan`): *Maharajadhiraja* / *Samrat*
   - `e_`: *Maharaja*
   - `k_`: *Raja* / *Mahasamanta*
   - `d_`: *Thakur* / *Samanta* / *Nayaka*
   - `c_`: *Rao* / *Baron*
