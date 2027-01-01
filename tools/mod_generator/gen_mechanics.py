"""Generate mod/mpe867/ mechanical script systems per SPEC.md §3 and §4.

Emits:
  - common/holdings/mpe867_holdings.txt (unsettled_holding)
  - common/districts/mpe867_districts.txt (unsettled_holding_district)
  - common/scripted_triggers/mpe867_hegemony_triggers.txt
  - common/character_interactions/mpe867_found_holding_interaction.txt
  - common/decisions/mpe867_decisions.txt
  - common/on_action/mpe867_succession_on_actions.txt
  - events/mpe867_succession_events.txt
  - common/casus_belli_types/mpe867_casus_belli.txt
  - common/scripted_effects/mpe867_legend_cb_reset.txt
  - events/councillor_task_events/mpe867_fabricate_claim_events.txt
  - localization/english/mpe867_mechanics_l_english.yml
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

from tools.config import get_paths


HOLDINGS_TXT = """# MPE 867: Unsettled Barony Holding (CK3 1.21 District/Parameter syntax)

unsettled_holding = {
\tprimary_district = unsettled_holding_district
\tcounts_toward_domain_limit_if_disabled = no
\tcan_be_inherited = yes

\tparameters = {
\t\tno_sprawl
\t\tno_buildings
\t\tno_levies
\t}
}
"""

DISTRICTS_TXT = """# MPE 867: Minimal Primary District for unsettled_holding

unsettled_holding_district = {
\tprimary_building = unsettled_holding_01
\ttype = holding
\tbackground = {
\t\treference = "gfx/interface/illustrations/event_scenes/ep3_campfire.dds"
\t}
\tcan_construct_potential = { always = no }
\tcan_construct = { always = no }
\tshow_disabled = no
}
"""

UNSETTLED_BUILDINGS_TXT = """# MPE 867: Minimal Primary Building for unsettled_holding_district
# Enabled for all landed governments; grants +1 domain_limit so unsettled counties have 0 net domain cost.
# Clamps fort level to 0 (offsetting County Capital +1 and ruler modifiers) so unsettled land occupies immediately.

unsettled_holding_01 = {
\tconstruction_time = 1
\tis_enabled = { always = yes }
\tcan_construct_potential = { always = no }
\tcan_construct = { always = no }
\tcharacter_modifier = {
\t\tdomain_limit = 1
\t}
\tprovince_modifier = {
\t\tadditional_fort_level = -10
\t\tgarrison_size = -1.0
\t\tlevy_size = -1.0
\t}
\ttype_icon = "holding_buildings/nomadic_settlement.dds"
\tai_value = { base = 0 }
}
"""

GAME_CONCEPTS_TXT = """# MPE 867: Game Concept for unsettled_holding

unsettled_holding = {
\tparent = holding_type
\talias = { unsettled_holdings unsettled_land }
\ttexture = "gfx/interface/icons/building_types/holding_type/herder.dds"
}
"""

ILLUSTRATIONS_TXT = """# MPE 867: Override holding_district_icon to support unsettled_holding (preserves Vanilla/EPE entries)

holding_district_icon = {
\tfolder = "gfx/interface/icons/building_types/holding_type"

\t# Castle
\ttexture = {
\t\treference = "castle_asia.dds"
\t\ttrigger = {
\t\t\thas_holding_type = castle_holding
\t\t\tgraphical_holding_icon_east_asia_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "castle_india.dds"
\t\ttrigger = {
\t\t\thas_holding_type = castle_holding
\t\t\tgraphical_holding_icon_india_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "castle_mena.dds"
\t\ttrigger = {
\t\t\thas_holding_type = castle_holding
\t\t\tgraphical_holding_icon_mena_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "castle_medi.dds"
\t\ttrigger = {
\t\t\thas_holding_type = castle_holding
\t\t\tgraphical_holding_icon_mediterranean_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "castle.dds"
\t\ttrigger = { has_holding_type = castle_holding }
\t}

\t# City
\ttexture = {
\t\treference = "city_asia.dds"
\t\ttrigger = {
\t\t\thas_holding_type = city_holding
\t\t\tgraphical_holding_icon_east_asia_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "city_india.dds"
\t\ttrigger = {
\t\t\thas_holding_type = city_holding
\t\t\tgraphical_holding_icon_india_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "city_mena.dds"
\t\ttrigger = {
\t\t\thas_holding_type = city_holding
\t\t\tgraphical_holding_icon_mena_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "city_medi.dds"
\t\ttrigger = {
\t\t\thas_holding_type = city_holding
\t\t\tgraphical_holding_icon_mediterranean_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "city.dds"
\t\ttrigger = { has_holding_type = city_holding }
\t}

\t# Temple
\ttexture = {
\t\treference = "temple_asia.dds"
\t\ttrigger = {
\t\t\thas_holding_type = church_holding
\t\t\tgraphical_holding_icon_east_asia_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "temple_india.dds"
\t\ttrigger = {
\t\t\thas_holding_type = church_holding
\t\t\tgraphical_holding_icon_india_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "temple_mena.dds"
\t\ttrigger = {
\t\t\thas_holding_type = church_holding
\t\t\tgraphical_holding_icon_mena_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "temple_medi.dds"
\t\ttrigger = {
\t\t\thas_holding_type = church_holding
\t\t\tgraphical_holding_icon_mediterranean_trigger = yes
\t\t}
\t}
\ttexture = {
\t\treference = "temple.dds"
\t\ttrigger = { has_holding_type = church_holding }
\t}

\t# No cultural variants
\ttexture = {
\t\treference = "temple_citadel.dds"
\t\ttrigger = { has_holding_type = temple_citadel_holding }
\t}
\ttexture = {
\t\treference = "tribes.dds"
\t\ttrigger = { has_holding_type = tribal_holding }
\t}
\ttexture = {
\t\treference = "nomad.dds"
\t\ttrigger = { has_holding_type = nomad_holding }
\t}
\ttexture = {
\t\treference = "herder.dds"
\t\ttrigger = { has_holding_type = herder_holding }
\t}
\ttexture = {
\t\treference = "herder.dds"
\t\ttrigger = { has_holding_type = unsettled_holding }
\t}
\t# Fallback
\ttexture = {
\t\treference = "herder.dds"
\t}
}
"""

TRIGGERS_TXT = """# MPE 867: True Hegemony, Settled Holding, and Shifted Capital Triggers

mpe867_is_true_hegemony_trigger = {
\tOR = {
\t\tthis = title:h_china
\t\tthis = title:h_roman_empire
\t\tthis = title:h_roman_republic
\t\tthis = title:h_carolingian
\t\tthis = title:h_eastern_roman_empire
\t\tthis = title:h_dar_al_islam
\t\tthis = title:h_india
\t}
}

mpe867_is_settled_county_trigger = {
\ttier = tier_county
\texists = title_province
\ttitle_province = {
\t\tNOT = { has_holding_type = unsettled_holding }
\t}
}

mpe867_is_duchy_k_capital_trigger = {
\texists = county
\texists = county.kingdom
\tcounty.kingdom.title_capital_county = county
}
"""

FOUND_HOLDING_INTERACTION_TXT = """# MPE 867: Found Holding Interaction (Converts unsettled_holding c_ to settled holding)

mpe867_found_holding_interaction = {
\tcategory = interaction_category_uncategorized
\tinterface_priority = 40
\tuse_diplomatic_range = no
\tauto_accept = yes

\tis_shown = {
\t\tscope:actor = scope:recipient
\t\tscope:actor = {
\t\t\tany_held_title = {
\t\t\t\ttier = tier_county
\t\t\t\texists = title_province
\t\t\t\ttitle_province = { has_holding_type = unsettled_holding }
\t\t\t}
\t\t}
\t}

\tis_valid_showing_failures_only = {
\t\tscope:actor = {
\t\t\tis_at_war = no
\t\t\tgold >= 200
\t\t}
\t}

\tsend_option = {
\t\tflag = found_castle
\t\tlocalization = mpe867_found_castle_opt
\t\tis_valid = { scope:actor = { gold >= 350 } }
\t}
\tsend_option = {
\t\tflag = found_city
\t\tlocalization = mpe867_found_city_opt
\t\tis_valid = { scope:actor = { gold >= 250 } }
\t}
\tsend_option = {
\t\tflag = found_church
\t\tlocalization = mpe867_found_church_opt
\t\tis_valid = { scope:actor = { gold >= 250 } }
\t}
\tsend_option = {
\t\tflag = found_tribal
\t\tlocalization = mpe867_found_tribal_opt
\t\tis_shown = { scope:actor = { government_has_flag = government_is_tribal } }
\t\tis_valid = { scope:actor = { gold >= 150 } }
\t}

\ton_accept = {
\t\tscope:actor = {
\t\t\trandom_held_title = {
\t\t\t\tlimit = {
\t\t\t\t\ttier = tier_county
\t\t\t\t\texists = title_province
\t\t\t\t\ttitle_province = { has_holding_type = unsettled_holding }
\t\t\t\t}
\t\t\t\tsave_scope_as = target_barony_county
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { exists = scope:target_barony_county }
\t\t\t\tif = {
\t\t\t\t\tlimit = { scope:found_castle = yes }
\t\t\t\t\tremove_short_term_gold = 350
\t\t\t\t\tscope:target_barony_county.title_province = { set_holding_type = castle_holding }
\t\t\t\t}
\t\t\t\telse_if = {
\t\t\t\t\tlimit = { scope:found_city = yes }
\t\t\t\t\tremove_short_term_gold = 250
\t\t\t\t\tscope:target_barony_county.title_province = { set_holding_type = city_holding }
\t\t\t\t}
\t\t\t\telse_if = {
\t\t\t\t\tlimit = { scope:found_church = yes }
\t\t\t\t\tremove_short_term_gold = 250
\t\t\t\t\tscope:target_barony_county.title_province = { set_holding_type = church_holding }
\t\t\t\t}
\t\t\t\telse_if = {
\t\t\t\t\tlimit = { scope:found_tribal = yes }
\t\t\t\t\tremove_short_term_gold = 150
\t\t\t\t\tscope:target_barony_county.title_province = { set_holding_type = tribal_holding }
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tai_targets = {
\t\tai_recipients = self
\t}
\tai_frequency = 60
\tai_potential = {
\t\tis_at_war = no
\t\tgold >= 700
\t}
\tai_will_do = { base = 25 }
}
"""

DECISIONS_TXT = """# MPE 867: Found Holding, Rescaled Custom Title Formation (§4.5), and Super-Hegemony Decisions (§4.1)

mpe867_found_holding_decision = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_realm.dds" }
\tdesc = mpe867_found_holding_decision_desc
\tselection_tooltip = mpe867_found_holding_decision_tooltip

\tis_shown = {
\t\tany_held_title = {
\t\t\ttier = tier_county
\t\t\texists = title_province
\t\t\ttitle_province = { has_holding_type = unsettled_holding }
\t\t}
\t}

\tis_valid = {
\t\tis_at_war = no
\t\tgold >= 300
\t}

\teffect = {
\t\tremove_short_term_gold = 300
\t\trandom_held_title = {
\t\t\tlimit = {
\t\t\t\ttier = tier_county
\t\t\t\texists = title_province
\t\t\t\ttitle_province = { has_holding_type = unsettled_holding }
\t\t\t}
\t\t\ttitle_province = {
\t\t\t\tif = {
\t\t\t\t\tlimit = { root = { government_has_flag = government_is_tribal } }
\t\t\t\t\tset_holding_type = tribal_holding
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\tset_holding_type = castle_holding
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tai_check_interval = 60
\tai_potential = { is_at_war = no gold >= 600 }
\tai_will_do = { base = 20 }
}

# §4.5 Found a New County (d_): >= 3 settled c_ holdings
mpe867_found_new_county_decision = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_found_new_county_decision_desc
\tselection_tooltip = mpe867_found_new_county_decision_tooltip

\tis_shown = {
\t\tis_independent_ruler = yes
\t\thighest_held_title_tier = tier_county
\t}

\tis_valid = {
\t\tprestige_level >= 1
\t\tgold >= 150
\t\tany_sub_realm_county = {
\t\t\tcount >= 3
\t\t\tmpe867_is_settled_county_trigger = yes
\t\t}
\t}

\teffect = {
\t\tremove_short_term_gold = 150
\t\tprimary_title = { save_scope_as = old_title }
\t\tcreate_dynamic_title = {
\t\t\ttier = duchy
\t\t\tname = NEW_CREATED_TITLE_NAME
\t\t}
\t\tscope:new_title = {
\t\t\tset_coa = scope:old_title
\t\t\tset_color_from_title = scope:old_title
\t\t\tset_de_jure_liege_title = root.capital_county.kingdom
\t\t}
\t\tevery_sub_realm_county = {
\t\t\tset_de_jure_liege_title = scope:new_title
\t\t}
\t\tget_title = scope:new_title
\t}

\tai_check_interval = 60
\tai_will_do = { base = 50 }
}

# §4.5 Found a New Duchy (k_): >= 3 d_ counties OR >= 12 settled c_ holdings
mpe867_found_new_duchy_decision = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_found_new_duchy_decision_desc
\tselection_tooltip = mpe867_found_new_duchy_decision_tooltip

\tis_shown = {
\t\tis_independent_ruler = yes
\t\thighest_held_title_tier = tier_duchy
\t}

\tis_valid = {
\t\tprestige_level >= 2
\t\tgold >= 300
\t\tOR = {
\t\t\tany_held_title = { count >= 3 tier = tier_duchy }
\t\t\tany_sub_realm_county = {
\t\t\t\tcount >= 12
\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t}
\t\t}
\t}

\teffect = {
\t\tremove_short_term_gold = 300
\t\tprimary_title = { save_scope_as = old_title }
\t\tcreate_dynamic_title = {
\t\t\ttier = kingdom
\t\t\tname = NEW_CREATED_TITLE_NAME
\t\t}
\t\tscope:new_title = {
\t\t\tset_coa = scope:old_title
\t\t\tset_color_from_title = scope:old_title
\t\t\tset_de_jure_liege_title = root.capital_county.empire
\t\t}
\t\tevery_held_title = {
\t\t\tlimit = { tier = tier_duchy }
\t\t\tset_de_jure_liege_title = scope:new_title
\t\t}
\t\tget_title = scope:new_title
\t}

\tai_check_interval = 60
\tai_will_do = { base = 50 }
}

# §4.5 Found a New Kingdom (e_): >= 3 k_ duchies OR >= 45 settled c_ holdings
mpe867_found_new_kingdom_decision = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_found_new_kingdom_decision_desc
\tselection_tooltip = mpe867_found_new_kingdom_decision_tooltip

\tis_shown = {
\t\tis_independent_ruler = yes
\t\thighest_held_title_tier = tier_kingdom
\t}

\tis_valid = {
\t\tprestige_level >= 3
\t\tgold >= 600
\t\tOR = {
\t\t\tany_held_title = { count >= 3 tier = tier_kingdom }
\t\t\tany_sub_realm_county = {
\t\t\t\tcount >= 45
\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t}
\t\t}
\t}

\teffect = {
\t\tremove_short_term_gold = 600
\t\tprimary_title = { save_scope_as = old_title }
\t\tcreate_dynamic_title = {
\t\t\ttier = empire
\t\t\tname = NEW_CREATED_TITLE_NAME
\t\t}
\t\tscope:new_title = {
\t\t\tset_coa = scope:old_title
\t\t\tset_color_from_title = scope:old_title
\t\t\tif = {
\t\t\t\tlimit = { exists = root.capital_county.empire.de_jure_liege }
\t\t\t\tset_de_jure_liege_title = root.capital_county.empire.de_jure_liege
\t\t\t}
\t\t}
\t\tevery_held_title = {
\t\t\tlimit = { tier = tier_kingdom }
\t\t\tset_de_jure_liege_title = scope:new_title
\t\t}
\t\tget_title = scope:new_title
\t}

\tai_check_interval = 60
\tai_will_do = { base = 50 }
}

# §4.5 Found a New Empire (h_): >= 3 e_ kingdoms OR >= 180 settled c_ holdings (non-true-hegemony)
mpe867_found_new_empire_decision = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_found_new_empire_decision_desc
\tselection_tooltip = mpe867_found_new_empire_decision_tooltip

\tis_shown = {
\t\tis_independent_ruler = yes
\t\thighest_held_title_tier = tier_empire
\t}

\tis_valid = {
\t\tprestige_level >= 4
\t\tgold >= 1200
\t\tOR = {
\t\t\tany_held_title = { count >= 3 tier = tier_empire }
\t\t\tany_sub_realm_county = {
\t\t\t\tcount >= 180
\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t}
\t\t}
\t}

\teffect = {
\t\tremove_short_term_gold = 1200
\t\tprimary_title = { save_scope_as = old_title }
\t\tcreate_dynamic_title = {
\t\t\ttier = hegemony
\t\t\tname = NEW_CREATED_TITLE_NAME
\t\t}
\t\tscope:new_title = {
\t\t\tset_coa = scope:old_title
\t\t\tset_color_from_title = scope:old_title
\t\t}
\t\tevery_held_title = {
\t\t\tlimit = { tier = tier_empire }
\t\t\tset_de_jure_liege_title = scope:new_title
\t\t}
\t\tget_title = scope:new_title
\t}

\tai_check_interval = 60
\tai_will_do = { base = 50 }
}

# §4.1 Super-Hegemony Formation: Carolingian Empire (h_carolingian)
mpe867_form_carolingian_hegemony = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_form_carolingian_hegemony_desc
\tselection_tooltip = mpe867_form_carolingian_hegemony_tooltip

\tis_shown = {
\t\tNOT = { exists = title:h_carolingian.holder }
\t\tOR = {
\t\t\thas_title = title:h_france
\t\t\thas_title = title:h_germany
\t\t\thas_title = title:h_italy
\t\t\thas_title = title:e_france
\t\t\thas_title = title:e_franconia
\t\t}
\t}

\tis_valid = {
\t\tis_independent_ruler = yes
\t\tprestige_level >= 4
\t\tcompletely_controls = title:e_france
\t\tcompletely_controls = title:e_franconia
\t\tcompletely_controls = title:e_lotharingia
\t\tcompletely_controls = title:e_italy
\t}

\teffect = {
\t\tget_title = title:h_carolingian
\t\tevery_held_title = {
\t\t\tlimit = {
\t\t\t\ttier = tier_hegemony
\t\t\t\tNOT = { this = title:h_carolingian }
\t\t\t}
\t\t\troot = { destroy_title = prev }
\t\t}
\t\tevery_held_title = {
\t\t\tlimit = { tier = tier_empire }
\t\t\tset_de_jure_liege_title = title:h_carolingian
\t\t}
\t}

\tai_check_interval = 60
\tai_will_do = { base = 100 }
}

# §4.1 Super-Hegemony Formation: India (h_india — Become Chakravarti)
mpe867_form_india_hegemony = {
\tpicture = { reference = "gfx/interface/illustrations/decisions/decision_dynasty_house.dds" }
\tdecision_group_type = major
\tdesc = mpe867_form_india_hegemony_desc
\tselection_tooltip = mpe867_form_india_hegemony_tooltip

\tis_shown = {
\t\tNOT = { exists = title:h_india.holder }
\t\tOR = {
\t\t\thas_title = title:h_pratihara
\t\t\thas_title = title:h_deccan
\t\t\thas_title = title:h_gauda
\t\t}
\t}

\tis_valid = {
\t\tis_independent_ruler = yes
\t\tprestige_level >= 4
\t\thas_title = title:h_pratihara
\t\thas_title = title:h_deccan
\t\thas_title = title:h_gauda
\t}

\teffect = {
\t\tget_title = title:h_india
\t\tdestroy_title = title:h_pratihara
\t\tdestroy_title = title:h_deccan
\t\tdestroy_title = title:h_gauda
\t\tevery_held_title = {
\t\t\tlimit = { tier = tier_empire }
\t\t\tset_de_jure_liege_title = title:h_india
\t\t}
\t}

\tai_check_interval = 60
\tai_will_do = { base = 100 }
}
"""

SUCCESSION_ON_ACTION_TXT = """# MPE 867: Dynamic Confederate Partition & Hegemony Partition Crisis Hooks (§4.4)

on_death = {
\ton_actions = {
\t\tmpe867_confederate_partition_on_death
\t}
}

on_title_gain = {
\ton_actions = {
\t\tmpe867_partition_ensure_capital_on_gain
\t\tmpe867_refresh_hof_tithe_on_gain
\t}
}

yearly_global_pulse = {
\ton_actions = {
\t\tmpe867_annual_hof_church_tithe
\t}
}

on_game_start_after_lobby = {
\ton_actions = {
\t\tmpe867_annual_hof_church_tithe
\t}
}

# Compensate Spiritual Heads of Faith (Pope, Ecumenical Patriarch, etc.) for the absence of
# secondary-barony Realm Priest temple leasing under 1-barony counties via a visible monthly_income
# modifier that directly funds their realm treasury / monthly budget.
mpe867_refresh_hof_tithe_on_gain = {
\ttrigger = {
\t\tis_alive = yes
\t\texists = scope:title
\t\tscope:title = { is_head_of_faith = yes }
\t}
\teffect = {
\t\tif = {
\t\t\tlimit = { has_title = title:k_papal_state }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_papal_tithe_modifier } }
\t\t\t\tadd_character_modifier = { modifier = mpe867_papal_tithe_modifier }
\t\t\t}
\t\t}
\t\telse_if = {
\t\t\tlimit = { has_title = title:k_orthodox }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_patriarch_tithe_modifier } }
\t\t\t\tadd_character_modifier = { modifier = mpe867_patriarch_tithe_modifier }
\t\t\t}
\t\t}
\t\telse_if = {
\t\t\tlimit = { faith = { has_doctrine = doctrine_spiritual_head } }
\t\t\tif = {
\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_hof_tithe_modifier } }
\t\t\t\tadd_character_modifier = { modifier = mpe867_hof_tithe_modifier }
\t\t\t}
\t\t}
\t}
}

mpe867_annual_hof_church_tithe = {
\teffect = {
\t\tevery_ruler = {
\t\t\tlimit = { is_alive = yes }
\t\t\tif = {
\t\t\t\tlimit = { has_title = title:k_papal_state }
\t\t\t\tif = {
\t\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_papal_tithe_modifier } }
\t\t\t\t\tadd_character_modifier = { modifier = mpe867_papal_tithe_modifier }
\t\t\t\t}
\t\t\t}
\t\t\telse_if = {
\t\t\t\tlimit = { has_character_modifier = mpe867_papal_tithe_modifier }
\t\t\t\tremove_character_modifier = mpe867_papal_tithe_modifier
\t\t\t}

\t\t\tif = {
\t\t\t\tlimit = { has_title = title:k_orthodox }
\t\t\t\tif = {
\t\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_patriarch_tithe_modifier } }
\t\t\t\t\tadd_character_modifier = { modifier = mpe867_patriarch_tithe_modifier }
\t\t\t\t}
\t\t\t}
\t\t\telse_if = {
\t\t\t\tlimit = { has_character_modifier = mpe867_patriarch_tithe_modifier }
\t\t\t\tremove_character_modifier = mpe867_patriarch_tithe_modifier
\t\t\t}

\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\tNOT = { has_title = title:k_papal_state }
\t\t\t\t\tNOT = { has_title = title:k_orthodox }
\t\t\t\t\tany_held_title = { is_head_of_faith = yes }
\t\t\t\t\tfaith = { has_doctrine = doctrine_spiritual_head }
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = { NOT = { has_character_modifier = mpe867_hof_tithe_modifier } }
\t\t\t\t\tadd_character_modifier = { modifier = mpe867_hof_tithe_modifier }
\t\t\t\t}
\t\t\t}
\t\t\telse_if = {
\t\t\t\tlimit = { has_character_modifier = mpe867_hof_tithe_modifier }
\t\t\t\tremove_character_modifier = mpe867_hof_tithe_modifier
\t\t\t}
\t\t}
\t}
}

# Match CK3 native Confederate Partition capital revocation under +1 tier shift:
# If an heir inherits or receives a newly created d_/k_/e_/h_ title with no personal c_ county
# (because all c_ baronies belong to nested vassals), revoke 1 settled c_ inside the title's
# sub-realm to serve as the capital so the new realm does not self-destruct.
mpe867_partition_ensure_capital_on_gain = {
\ttrigger = {
\t\tis_alive = yes
\t\texists = scope:title
\t\tscope:title = {
\t\t\ttier >= tier_duchy
\t\t\tis_titular = no
\t\t}
\t\tOR = {
\t\t\tscope:transfer_type = flag:inheritance
\t\t\tscope:transfer_type = flag:created
\t\t}
\t\tNOT = {
\t\t\tany_held_title = { tier = tier_county }
\t\t}
\t}
\teffect = {
\t\t# 1) Prefer the newly gained title's de jure capital if settled and held within the realm/vassals
\t\tif = {
\t\t\tlimit = {
\t\t\t\texists = scope:title.title_capital_county
\t\t\t\tscope:title.title_capital_county = {
\t\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t\t\texists = holder
\t\t\t\t\tholder = {
\t\t\t\t\t\tNOT = { this = root }
\t\t\t\t\t\tOR = {
\t\t\t\t\t\t\tis_vassal_or_below_of = root
\t\t\t\t\t\t\ttop_liege = root.top_liege
\t\t\t\t\t\t\tAND = {
\t\t\t\t\t\t\t\texists = scope:previous_holder
\t\t\t\t\t\t\t\tis_vassal_or_below_of = scope:previous_holder
\t\t\t\t\t\t\t}
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tscope:title.title_capital_county = { save_scope_as = mpe867_revoked_capital }
\t\t}
\t\t# 2) Otherwise any settled c_ de jure inside scope:title held by a vassal/sub-vassal in the realm
\t\telse_if = {
\t\t\tlimit = {
\t\t\t\tscope:title = {
\t\t\t\t\tany_in_de_jure_hierarchy = {
\t\t\t\t\t\ttier = tier_county
\t\t\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t\t\t\texists = holder
\t\t\t\t\t\tholder = {
\t\t\t\t\t\t\tNOT = { this = root }
\t\t\t\t\t\t\tOR = {
\t\t\t\t\t\t\t\tis_vassal_or_below_of = root
\t\t\t\t\t\t\t\ttop_liege = root.top_liege
\t\t\t\t\t\t\t\tAND = {
\t\t\t\t\t\t\t\t\texists = scope:previous_holder
\t\t\t\t\t\t\t\t\tis_vassal_or_below_of = scope:previous_holder
\t\t\t\t\t\t\t\t}
\t\t\t\t\t\t\t}
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tscope:title = {
\t\t\t\trandom_in_de_jure_hierarchy = {
\t\t\t\t\tlimit = {
\t\t\t\t\t\ttier = tier_county
\t\t\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t\t\t\texists = holder
\t\t\t\t\t\tholder = {
\t\t\t\t\t\t\tNOT = { this = root }
\t\t\t\t\t\t\tOR = {
\t\t\t\t\t\t\t\tis_vassal_or_below_of = root
\t\t\t\t\t\t\t\ttop_liege = root.top_liege
\t\t\t\t\t\t\t\tAND = {
\t\t\t\t\t\t\t\t\texists = scope:previous_holder
\t\t\t\t\t\t\t\t\tis_vassal_or_below_of = scope:previous_holder
\t\t\t\t\t\t\t\t}
\t\t\t\t\t\t\t}
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t\tsave_scope_as = mpe867_revoked_capital
\t\t\t\t}
\t\t\t}
\t\t}
\t\t# 3) Otherwise any settled c_ in our sub-realm
\t\telse_if = {
\t\t\tlimit = {
\t\t\t\tany_sub_realm_county = { mpe867_is_settled_county_trigger = yes }
\t\t\t}
\t\t\trandom_sub_realm_county = {
\t\t\t\tlimit = { mpe867_is_settled_county_trigger = yes }
\t\t\t\tsave_scope_as = mpe867_revoked_capital
\t\t\t}
\t\t}
\t\t# 4) Last resort: any c_ in our sub-realm
\t\telse_if = {
\t\t\tlimit = { any_sub_realm_county = { count >= 1 } }
\t\t\trandom_sub_realm_county = { save_scope_as = mpe867_revoked_capital }
\t\t}

\t\tif = {
\t\t\tlimit = { exists = scope:mpe867_revoked_capital }
\t\t\tcreate_title_and_vassal_change = {
\t\t\t\ttype = revoked
\t\t\t\tsave_scope_as = mpe867_cap_change
\t\t\t\tadd_claim_on_loss = no
\t\t\t}
\t\t\tscope:mpe867_revoked_capital = {
\t\t\t\tchange_title_holder = {
\t\t\t\t\tholder = root
\t\t\t\t\tchange = scope:mpe867_cap_change
\t\t\t\t}
\t\t\t}
\t\t\tresolve_title_and_vassal_change = scope:mpe867_cap_change
\t\t\tset_realm_capital = scope:mpe867_revoked_capital
\t\t}
\t}
}

mpe867_confederate_partition_on_death = {
\ttrigger = {
\t\thas_realm_law = confederate_partition_succession_law
\t\thighest_held_title_tier >= tier_duchy
\t\tany_child = {
\t\t\tcount >= 2
\t\t\tis_alive = yes
\t\t}
\t}
\teffect = {
\t\tprimary_title = { save_scope_as = deceased_primary_title }
\t\tprimary_heir = { save_scope_as = eldest_heir }
\t\tif = {
\t\t\tlimit = {
\t\t\t\thighest_held_title_tier = tier_hegemony
\t\t\t\tNOT = {
\t\t\t\t\tprimary_title = { has_title_law_flag = elective_succession_law }
\t\t\t\t}
\t\t\t\tNOT = {
\t\t\t\t\tAND = {
\t\t\t\t\t\tprimary_title = title:h_china
\t\t\t\t\t\texists = situation:dynastic_cycle
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tprimary_heir = {
\t\t\t\ttrigger_event = {
\t\t\t\t\tid = mpe867_succession.0001
\t\t\t\t\tdays = 3
\t\t\t\t}
\t\t\t}
\t\t}
\t\telse = {
\t\t\tprimary_heir = {
\t\t\t\ttrigger_event = {
\t\t\t\t\tid = mpe867_succession.0002
\t\t\t\t\tdays = 1
\t\t\t\t}
\t\t\t}
\t\t}
\t}
}
"""

SUCCESSION_EVENTS_TXT = """# MPE 867: Dynamic Confederate Partition & Hegemony Partition Crisis Events (§4.4)

namespace = mpe867_succession

# Option A (Dissolve h_ & grant independence) vs Option B (Allied brothers' civil war)
mpe867_succession.0001 = {
\ttype = character_event
\ttitle = mpe867_succession.0001.t
\tdesc = mpe867_succession.0001.desc
\ttheme = realm

\ttrigger = {
\t\thighest_held_title_tier = tier_hegemony
\t\tNOT = {
\t\t\tprimary_title = { has_title_law_flag = elective_succession_law }
\t\t}
\t\tany_held_title = { tier = tier_empire }
\t\tany_sibling = {
\t\t\tis_vassal_of = root
\t\t\tany_sub_realm_county = { mpe867_is_settled_county_trigger = yes }
\t\t}
\t}

\t# Option A: Surrender Hegemony & Grant Independence
\toption = {
\t\tname = mpe867_succession.0001.a
\t\tevery_sibling = {
\t\t\tlimit = {
\t\t\t\tis_vassal_of = root
\t\t\t\tany_sub_realm_county = { mpe867_is_settled_county_trigger = yes }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\troot = {
\t\t\t\t\t\tis_independent_ruler = no
\t\t\t\t\t\texists = liege
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tcreate_title_and_vassal_change = {
\t\t\t\t\ttype = swear_fealty
\t\t\t\t\tsave_scope_as = change
\t\t\t\t\tadd_claim_on_loss = no
\t\t\t\t}
\t\t\t\tchange_liege = {
\t\t\t\t\tliege = root.liege
\t\t\t\t\tchange = scope:change
\t\t\t\t}
\t\t\t\tresolve_title_and_vassal_change = scope:change
\t\t\t}
\t\t\telse = {
\t\t\t\tcreate_title_and_vassal_change = {
\t\t\t\t\ttype = independency
\t\t\t\t\tsave_scope_as = change
\t\t\t\t\tadd_claim_on_loss = yes
\t\t\t\t}
\t\t\t\tbecomes_independent = { change = scope:change }
\t\t\t\tresolve_title_and_vassal_change = scope:change
\t\t\t}
\t\t}
\t\tdestroy_title = root.primary_title
\t\tai_chance = { base = 60 }
\t}

\t# Option B: Assert Imperial Dominance (Civil War)
\toption = {
\t\tname = mpe867_succession.0001.b
\t\trandom_sibling = {
\t\t\tlimit = {
\t\t\t\tis_vassal_of = root
\t\t\t\tany_sub_realm_county = { mpe867_is_settled_county_trigger = yes }
\t\t\t}
\t\t\tsave_scope_as = lead_rebel_sibling
\t\t}
\t\tif = {
\t\t\tlimit = { exists = scope:lead_rebel_sibling }
\t\t\tscope:lead_rebel_sibling = {
\t\t\t\tstart_war = {
\t\t\t\t\tcasus_belli = mpe867_hegemony_partition_war_cb
\t\t\t\t\ttarget = root
\t\t\t\t}
\t\t\t}
\t\t}
\t\tai_chance = { base = 40 }
\t}
}

# Dynamic Confederate Partition promotion for d_ / k_ / e_ younger siblings (>= 1 settled c_)
# Cascades de jure ownership bottom-up so the sibling's new title splits de jure land cleanly
# from the eldest heir's title, inheriting name, CoA, and color from the sibling's primary title below it.
mpe867_succession.0002 = {
\thidden = yes

\timmediate = {
\t\tevery_sibling = {
\t\t\tlimit = {
\t\t\t\tOR = {
\t\t\t\t\tis_vassal_of = root
\t\t\t\t\tAND = {
\t\t\t\t\t\texists = liege
\t\t\t\t\t\tliege = {
\t\t\t\t\t\t\tis_sibling_of = root
\t\t\t\t\t\t\thighest_held_title_tier = root.highest_held_title_tier
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\thighest_held_title_tier < root.highest_held_title_tier
\t\t\t\tany_sub_realm_county = { mpe867_is_settled_county_trigger = yes }
\t\t\t}
\t\t\tsave_scope_as = partition_sibling
\t\t\tliege = { save_scope_as = partition_liege }
\t\t\tprimary_title = { save_scope_as = old_title }

\t\t\t# Ensure the sibling personally holds at least 1 settled c_ capital before promotion
\t\t\t# (matches vanilla CK3 county-revocation behavior so the newly created realm cannot self-destruct).
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\tNOT = {
\t\t\t\t\t\tany_held_title = {
\t\t\t\t\t\t\ttier = tier_county
\t\t\t\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = {
\t\t\t\t\t\texists = scope:old_title.title_capital_county
\t\t\t\t\t\tscope:old_title.title_capital_county = {
\t\t\t\t\t\t\tmpe867_is_settled_county_trigger = yes
\t\t\t\t\t\t\texists = holder
\t\t\t\t\t\t\tholder = { is_vassal_or_below_of = scope:partition_sibling }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t\tscope:old_title.title_capital_county = { save_scope_as = mpe867_sib_capital }
\t\t\t\t}
\t\t\t\telse = {
\t\t\t\t\trandom_sub_realm_county = {
\t\t\t\t\t\tlimit = { mpe867_is_settled_county_trigger = yes }
\t\t\t\t\t\tsave_scope_as = mpe867_sib_capital
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tif = {
\t\t\t\t\tlimit = {
\t\t\t\t\t\texists = scope:mpe867_sib_capital
\t\t\t\t\t\tNOT = { scope:mpe867_sib_capital.holder = scope:partition_sibling }
\t\t\t\t\t}
\t\t\t\t\tcreate_title_and_vassal_change = {
\t\t\t\t\t\ttype = revoked
\t\t\t\t\t\tsave_scope_as = mpe867_sib_cap_change
\t\t\t\t\t\tadd_claim_on_loss = no
\t\t\t\t\t}
\t\t\t\t\tscope:mpe867_sib_capital = {
\t\t\t\t\t\tchange_title_holder = {
\t\t\t\t\t\t\tholder = scope:partition_sibling
\t\t\t\t\t\t\tchange = scope:mpe867_sib_cap_change
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t\tresolve_title_and_vassal_change = scope:mpe867_sib_cap_change
\t\t\t\t\tset_realm_capital = scope:mpe867_sib_capital
\t\t\t\t}
\t\t\t}

\t\t\t# Step 1: If sibling holds no d_ (only c_ baronies), create a de jure d_ for their c_ baronies
\t\t\tif = {
\t\t\t\tlimit = { highest_held_title_tier < tier_duchy }
\t\t\t\tcreate_dynamic_title = { tier = duchy name = NEW_CREATED_TITLE_NAME }
\t\t\t\tscope:new_title = {
\t\t\t\t\tset_coa = scope:old_title
\t\t\t\t\tset_color_from_title = scope:old_title
\t\t\t\t\tif = {
\t\t\t\t\t\tlimit = { exists = scope:old_title.kingdom }
\t\t\t\t\t\tset_de_jure_liege_title = scope:old_title.kingdom
\t\t\t\t\t}
\t\t\t\t\telse_if = {
\t\t\t\t\t\tlimit = { exists = root.primary_title.de_jure_liege root.highest_held_title_tier = tier_duchy }
\t\t\t\t\t\tset_de_jure_liege_title = root.primary_title.de_jure_liege
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tevery_sub_realm_county = {
\t\t\t\t\tset_de_jure_liege_title = scope:new_title
\t\t\t\t}
\t\t\t\tget_title = scope:new_title
\t\t\t}

\t\t\t# Step 2: If eldest is k_ or e_ and sibling still holds no k_, create a de jure k_ for their d_ counties
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\troot.highest_held_title_tier >= tier_kingdom
\t\t\t\t\thighest_held_title_tier < tier_kingdom
\t\t\t\t}
\t\t\t\tcreate_dynamic_title = { tier = kingdom name = NEW_CREATED_TITLE_NAME }
\t\t\t\tscope:new_title = {
\t\t\t\t\tset_coa = scope:old_title
\t\t\t\t\tset_color_from_title = scope:old_title
\t\t\t\t\tif = {
\t\t\t\t\t\tlimit = { exists = scope:old_title.empire }
\t\t\t\t\t\tset_de_jure_liege_title = scope:old_title.empire
\t\t\t\t\t}
\t\t\t\t\telse_if = {
\t\t\t\t\t\tlimit = { exists = root.primary_title.de_jure_liege root.highest_held_title_tier = tier_kingdom }
\t\t\t\t\t\tset_de_jure_liege_title = root.primary_title.de_jure_liege
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tevery_held_title = {
\t\t\t\t\tlimit = { tier = tier_duchy }
\t\t\t\t\tset_de_jure_liege_title = scope:new_title
\t\t\t\t}
\t\t\t\tevery_vassal_or_below = {
\t\t\t\t\tevery_held_title = {
\t\t\t\t\t\tlimit = { tier = tier_duchy }
\t\t\t\t\t\tset_de_jure_liege_title = scope:new_title
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tget_title = scope:new_title
\t\t\t}

\t\t\t# Step 3: If eldest is e_ and sibling still holds no e_, create a de jure e_ for their k_ duchies
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\troot.highest_held_title_tier = tier_empire
\t\t\t\t\thighest_held_title_tier < tier_empire
\t\t\t\t}
\t\t\t\tcreate_dynamic_title = { tier = empire name = NEW_CREATED_TITLE_NAME }
\t\t\t\tscope:new_title = {
\t\t\t\t\tset_coa = scope:old_title
\t\t\t\t\tset_color_from_title = scope:old_title
\t\t\t\t\tif = {
\t\t\t\t\t\tlimit = { exists = scope:old_title.hegemony }
\t\t\t\t\t\tset_de_jure_liege_title = scope:old_title.hegemony
\t\t\t\t\t}
\t\t\t\t\telse_if = {
\t\t\t\t\t\tlimit = { exists = root.primary_title.de_jure_liege }
\t\t\t\t\t\tset_de_jure_liege_title = root.primary_title.de_jure_liege
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tevery_held_title = {
\t\t\t\t\tlimit = { tier = tier_kingdom }
\t\t\t\t\tset_de_jure_liege_title = scope:new_title
\t\t\t\t}
\t\t\t\tevery_vassal_or_below = {
\t\t\t\t\tevery_held_title = {
\t\t\t\t\t\tlimit = { tier = tier_kingdom }
\t\t\t\t\t\tset_de_jure_liege_title = scope:new_title
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tget_title = scope:new_title
\t\t\t}

\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\tscope:partition_liege = {
\t\t\t\t\t\tis_independent_ruler = no
\t\t\t\t\t\texists = liege
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tcreate_title_and_vassal_change = {
\t\t\t\t\ttype = swear_fealty
\t\t\t\t\tsave_scope_as = change
\t\t\t\t\tadd_claim_on_loss = no
\t\t\t\t}
\t\t\t\tchange_liege = {
\t\t\t\t\tliege = scope:partition_liege.liege
\t\t\t\t\tchange = scope:change
\t\t\t\t}
\t\t\t\tresolve_title_and_vassal_change = scope:change
\t\t\t}
\t\t\telse = {
\t\t\t\tcreate_title_and_vassal_change = {
\t\t\t\t\ttype = independency
\t\t\t\t\tsave_scope_as = change
\t\t\t\t\tadd_claim_on_loss = yes
\t\t\t\t}
\t\t\t\tbecomes_independent = { change = scope:change }
\t\t\t\tresolve_title_and_vassal_change = scope:change
\t\t\t}
\t\t}
\t}
}
"""

CASUS_BELLI_TXT = """# MPE 867: Tier-Shifted Casus Belli Framework (§4.6)

# 1. Fast Barony (c_) Border Conquest — ~30% cost, 2-year truce
mpe867_barony_conquest_cb = {
\ticon = county_conquest_cb
\tgroup = conquest
\tcombine_into_one = yes
\tshould_show_war_goal_subview = yes
\tmutually_exclusive_titles = { always = yes }
\ttruce_days = 730

\tallowed_for_character = {
\t\tis_landed = yes
\t\tcan_use_conquest_cbs_trigger = yes
\t\tNOT = { government_has_flag = government_is_landless_adventurer }
\t}
\tallowed_against_character = {
\t\tscope:attacker = { top_liege != scope:defender.top_liege }
\t\tNOT = {
\t\t\tAND = {
\t\t\t\tscope:attacker.faith = scope:defender.faith
\t\t\t\tscope:defender = { any_held_title = { is_head_of_faith = yes } }
\t\t\t}
\t\t}
\t}
\ttarget_titles = neighbor_land_or_water
\ttarget_title_tier = county
\tignore_effect = change_title_holder

\tcost = {
\t\tprestige = {
\t\t\tvalue = 30
\t\t\tmultiply = common_cb_prestige_cost_multiplier
\t\t}
\t}

\ton_declaration = { on_declared_war = yes }
\ton_victory_desc = {
\t\tdesc = mpe867_barony_conquest_cb_victory_desc
\t}
\ton_victory = {
\t\ton_victory_aggressive_war_effect = yes
\t\tcreate_title_and_vassal_change = { type = conquest save_scope_as = change add_claim_on_loss = yes }
\t\tevery_in_list = {
\t\t\tlist = target_titles
\t\t\tchange_title_holder = { holder = scope:attacker change = scope:change take_baronies = yes }
\t\t}
\t\tresolve_title_and_vassal_change = scope:change
\t}
\ton_white_peace_desc = {
\t\tdesc = mpe867_cb_white_peace_desc
\t}
\ton_white_peace = { on_white_peace_effect = yes }
\ton_defeat_desc = {
\t\tdesc = mpe867_cb_defeat_desc
\t}
\ton_defeat = { on_defeat_aggressive_war_effect = yes }
\ton_invalidated_desc = msg_invalidate_war_title
\twar_name = "CONQUEST_WAR_NAME"
}

# 2. Everyday Duchy (k_) Conquest (shifted +1 from vanilla Duchy Conquest)
mpe867_duchy_conquest_cb = {
\ticon = duchy_conquest_cb
\tgroup = conquest
\tcombine_into_one = yes
\tshould_show_war_goal_subview = yes
\tmutually_exclusive_titles = { always = yes }

\tallowed_for_character = {
\t\thighest_held_title_tier >= tier_duchy
\t\tcan_use_conquest_cbs_trigger = yes
\t\tNOT = { government_has_flag = government_is_landless_adventurer }
\t}
\tallowed_against_character = {
\t\tscope:attacker = { top_liege != scope:defender.top_liege }
\t\tNOT = {
\t\t\tAND = {
\t\t\t\tscope:attacker.faith = scope:defender.faith
\t\t\t\tscope:defender = { any_held_title = { is_head_of_faith = yes } }
\t\t\t}
\t\t}
\t}
\ttarget_titles = neighbor_land_or_water
\ttarget_title_tier = kingdom
\ttarget_de_jure_regions_above = yes
\tignore_effect = change_title_holder

\tcost = {
\t\tprestige = {
\t\t\tvalue = 300
\t\t\tmultiply = common_cb_prestige_cost_multiplier
\t\t}
\t}

\ton_declaration = { on_declared_war = yes }
\ton_victory_desc = {
\t\tdesc = mpe867_duchy_conquest_cb_victory_desc
\t}
\ton_victory = {
\t\ton_victory_aggressive_war_effect = yes
\t\tcreate_title_and_vassal_change = { type = conquest save_scope_as = change add_claim_on_loss = yes }
\t\tevery_in_list = {
\t\t\tlist = target_titles
\t\t\tconquest_cb_title_transfer = { RELIGIOUS_WAR = no }
\t\t}
\t\tevery_in_list = {
\t\t\tlist = titles_taken
\t\t\tchange_title_holder = { holder = scope:attacker change = scope:change take_baronies = yes }
\t\t}
\t\tevery_in_list = {
\t\t\tlist = vassals_taken
\t\t\tchange_liege = { liege = scope:attacker change = scope:change }
\t\t}
\t\tresolve_title_and_vassal_change = scope:change
\t}
\ton_white_peace_desc = {
\t\tdesc = mpe867_cb_white_peace_desc
\t}
\ton_white_peace = { on_white_peace_effect = yes }
\ton_defeat_desc = {
\t\tdesc = mpe867_cb_defeat_desc
\t}
\ton_defeat = { on_defeat_aggressive_war_effect = yes }
\ton_invalidated_desc = msg_invalidate_war_title
\twar_name = "CONQUEST_WAR_NAME"
}

# 3. Hegemony Partition Crisis Civil War CB (§4.4 Option B)
mpe867_hegemony_partition_war_cb = {
\ticon = independence_faction_war
\tgroup = civil_war
\tai_only_against_liege = yes

\tallowed_for_character = { always = no }
\tallowed_against_character = { always = yes }

\ton_declaration = { on_declared_war = yes }
\ton_victory_desc = {
\t\tdesc = mpe867_hegemony_partition_war_cb_victory_desc
\t}
\ton_victory = {
\t\tscope:defender = {
\t\t\tif = {
\t\t\t\tlimit = { highest_held_title_tier = tier_hegemony }
\t\t\t\tdestroy_title = primary_title
\t\t\t}
\t\t}
\t\tscope:attacker = {
\t\t\tcreate_title_and_vassal_change = { type = independency save_scope_as = change add_claim_on_loss = yes }
\t\t\tbecomes_independent = { change = scope:change }
\t\t\tresolve_title_and_vassal_change = scope:change
\t\t}
\t}
\ton_white_peace_desc = {
\t\tdesc = mpe867_cb_white_peace_desc
\t}
\ton_white_peace = { on_white_peace_effect = yes }
\ton_defeat_desc = {
\t\tdesc = mpe867_cb_defeat_desc
\t}
\ton_defeat = {
\t\tscope:attacker = {
\t\t\tadd_prestige = -500
\t\t}
\t}
\ton_invalidated_desc = msg_invalidate_war_title
\twar_name = "INDEPENDENCE_WAR_NAME"
}

# 4. Universal h_-Tier Imperial Conquest CB (§4.6 + Mythical Legend Reset)
mpe867_imperial_conquest_cb = {
\ticon = invasion
\tgroup = invasion
\tcombine_into_one = yes
\tshould_show_war_goal_subview = yes
\tmutually_exclusive_titles = { always = yes }
\tallow_hostages = no

\tallowed_for_character = {
\t\tis_independent_ruler = yes
\t\thighest_held_title_tier = tier_hegemony
\t\tNOT = { has_character_flag = mpe867_used_imperial_conquest_cb }
\t\tOR = {
\t\t\tprestige_level >= 4
\t\t\tAND = {
\t\t\t\tprestige_level >= 3
\t\t\t\thas_trait = conqueror
\t\t\t}
\t\t}
\t}
\tallowed_against_character = {
\t\tscope:attacker = { top_liege != scope:defender.top_liege }
\t}
\ttarget_titles = neighbor_land_or_water
\ttarget_title_tier = hegemony
\ttarget_de_jure_regions_above = yes
\tignore_effect = change_title_holder

\tcost = {
\t\tprestige = {
\t\t\tvalue = 3000
\t\t\tmultiply = common_cb_prestige_cost_multiplier
\t\t}
\t\tpiety = {
\t\t\tvalue = 0
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\tscope:attacker = {
\t\t\t\t\t\tfaith = {
\t\t\t\t\t\t\tfaith_hostility_level = {
\t\t\t\t\t\t\t\ttarget = scope:defender.faith
\t\t\t\t\t\t\t\tvalue < faith_hostile_level
\t\t\t\t\t\t\t}
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tadd = 1000
\t\t\t}
\t\t}
\t}

\ton_declaration = {
\t\ton_declared_war = yes
\t\tscope:attacker = {
\t\t\tadd_character_flag = mpe867_used_imperial_conquest_cb
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\tfaith = {
\t\t\t\t\t\tfaith_hostility_level = {
\t\t\t\t\t\t\ttarget = scope:defender.faith
\t\t\t\t\t\t\tvalue < faith_hostile_level
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\tadd_legitimacy = -150
\t\t\t}
\t\t}
\t}

\ton_victory_desc = {
\t\tdesc = mpe867_imperial_conquest_cb_victory_desc
\t}
\ton_victory = {
\t\ton_victory_aggressive_war_effect = yes
\t\tcreate_title_and_vassal_change = { type = conquest save_scope_as = change add_claim_on_loss = yes }
\t\tevery_in_list = {
\t\t\tlist = target_titles
\t\t\tconquest_cb_title_transfer = { RELIGIOUS_WAR = no }
\t\t}
\t\tevery_in_list = {
\t\t\tlist = titles_taken
\t\t\tchange_title_holder = { holder = scope:attacker change = scope:change take_baronies = yes }
\t\t}
\t\tevery_in_list = {
\t\t\tlist = vassals_taken
\t\t\tchange_liege = { liege = scope:attacker change = scope:change }
\t\t}
\t\tresolve_title_and_vassal_change = scope:change
\t}

\ton_white_peace_desc = {
\t\tdesc = mpe867_cb_white_peace_desc
\t}
\ton_white_peace = { on_white_peace_effect = yes }

\ton_defeat_desc = {
\t\tdesc = mpe867_cb_defeat_desc
\t}
\ton_defeat = {
\t\ton_defeat_aggressive_war_effect = yes
\t\tscope:attacker = {
\t\t\tadd_prestige = -2000
\t\t\tadd_legitimacy = -250
\t\t}
\t}
\ton_invalidated_desc = msg_invalidate_war_title
\twar_name = "CONQUEST_WAR_NAME"
}
"""

LEGEND_RESET_EFFECT_TXT = """# MPE 867: Mythical Legend Completion Reset for mpe867_imperial_conquest_cb (§4.6)

mpe867_mythical_legend_restore_imperial_cb_effect = {
\tremove_character_flag = mpe867_used_imperial_conquest_cb
\tif = {
\t\tlimit = { $TYPE$ = heroic }
\t\tadd_character_flag = mpe867_legend_heroic_discount
\t}
\telse_if = {
\t\tlimit = { $TYPE$ = legitimizing }
\t\tadd_character_flag = mpe867_legend_legitimizing_discount
\t}
\telse_if = {
\t\tlimit = { $TYPE$ = holy }
\t\tadd_character_flag = mpe867_legend_holy_discount
\t}
}
"""

FABRICATE_CLAIM_EVENTS_TXT = """# MPE 867: 3-Tier Fabricate Claim Extension (c_ Barony / d_ County / k_ Duchy, §4.7)

namespace = mpe867_chaplain

mpe867_chaplain.0001 = {
\ttype = character_event
\ttitle = mpe867_chaplain.0001.t
\tdesc = mpe867_chaplain.0001.desc
\ttheme = faith

\ttrigger = {
\t\texists = scope:county
\t\texists = scope:county.kingdom
\t\tNOT = { has_claim_on = scope:county.kingdom }
\t}

\toption = {
\t\tname = mpe867_chaplain.0001.a
\t\tremove_short_term_gold = 250
\t\tadd_unpressed_claim = scope:county.kingdom
\t}

\toption = {
\t\tname = mpe867_chaplain.0001.b
\t\tremove_short_term_gold = 100
\t\tadd_unpressed_claim = scope:county.duchy
\t}
}
"""

MECHANICS_LOC_YML = """l_english:
 unsettled_holding:0 "Unsettled Land"
 unsettled_holding_concept_key:0 "[unsettled_holding|E]"
 unsettled_holding_district:0 "Unsettled Frontier"
 unsettled_holding_01:0 "Unsettled Frontier"
 unsettled_holding_01_desc:0 "Sparsely inhabited frontier land with no permanent fortified settlement."
 game_concept_unsettled_holding:0 "Unsettled Land"
 game_concept_unsettled_holdings:0 "Unsettled Lands"
 game_concept_unsettled_land:0 "Unsettled Land"
 game_concept_unsettled_holding_desc:0 "An unsettled barony slot with no permanent holding. Rulers can construct a permanent holding here once they have the gold and prerequisites."
 mpe867_found_holding_interaction:0 "Found Holding"
 mpe867_found_castle_opt:0 "Found Castle (350 Gold)"
 mpe867_found_city_opt:0 "Found City (250 Gold)"
 mpe867_found_church_opt:0 "Found Temple (250 Gold)"
 mpe867_found_tribal_opt:0 "Found Tribal Settlement (150 Gold)"
 mpe867_found_holding_decision:0 "Found New Holding in Unsettled Barony"
 mpe867_found_holding_decision_desc:0 "Clear and fortify an unsettled barony slot within your domain, establishing a permanent holding."
 mpe867_found_holding_decision_tooltip:0 "Convert an unsettled barony into a settled holding."
 mpe867_found_holding_decision_confirm:0 "Found Holding"
 mpe867_found_new_county_decision:0 "Found a New County"
 mpe867_found_new_county_decision_desc:0 "Unite at least three settled baronies under a new county title."
 mpe867_found_new_county_decision_tooltip:0 "Create a custom County (d_) title."
 mpe867_found_new_county_decision_confirm:0 "Found County"
 mpe867_found_new_duchy_decision:0 "Found a New Duchy"
 mpe867_found_new_duchy_decision_desc:0 "Elevate your realm into a new sovereign Duchy."
 mpe867_found_new_duchy_decision_tooltip:0 "Create a custom Duchy (k_) title."
 mpe867_found_new_duchy_decision_confirm:0 "Found Duchy"
 mpe867_found_new_kingdom_decision:0 "Found a New Kingdom"
 mpe867_found_new_kingdom_decision_desc:0 "Proclaim a new Kingdom over your united duchies."
 mpe867_found_new_kingdom_decision_tooltip:0 "Create a custom Kingdom (e_) title."
 mpe867_found_new_kingdom_decision_confirm:0 "Found Kingdom"
 mpe867_found_new_empire_decision:0 "Found a New Empire"
 mpe867_found_new_empire_decision_desc:0 "Unite your kingdoms under a new Imperial crown."
 mpe867_found_new_empire_decision_tooltip:0 "Create a custom Empire (h_) title."
 mpe867_found_new_empire_decision_confirm:0 "Found Empire"
 mpe867_form_carolingian_hegemony:0 "Restore the Carolingian Empire"
 mpe867_form_carolingian_hegemony_desc:0 "Reunite West Francia, East Francia, Lotharingia, and Italy under the universal Carolingian Hegemony."
 mpe867_form_carolingian_hegemony_tooltip:0 "Form the titular super-hegemony of the Carolingian Empire."
 mpe867_form_carolingian_hegemony_confirm:0 "Restore the Carolingian Empire"
 mpe867_form_india_hegemony:0 "Become Chakravarti"
 mpe867_form_india_hegemony_desc:0 "Unite the three great empires of India under the universal Chakravarti Hegemony."
 mpe867_form_india_hegemony_tooltip:0 "Form the titular super-hegemony of India."
 mpe867_form_india_hegemony_confirm:0 "Become Chakravarti"
 mpe867_barony_conquest_cb:0 "Barony Conquest"
 mpe867_barony_conquest_cb_victory_desc:0 "The targeted barony is seized by the attacker."
 mpe867_duchy_conquest_cb:0 "Duchy Conquest"
 mpe867_duchy_conquest_cb_victory_desc:0 "The targeted duchy is seized by the attacker."
 mpe867_hegemony_partition_war_cb:0 "Imperial Partition War"
 mpe867_hegemony_partition_war_cb_victory_desc:0 "The hegemony is dissolved and the rebelling siblings gain independence."
 mpe867_imperial_conquest_cb:0 "Imperial Conquest"
 mpe867_imperial_conquest_cb_victory_desc:0 "The targeted hegemony is seized by the attacker."
 mpe867_cb_white_peace_desc:0 "No territory changes hands."
 mpe867_cb_defeat_desc:0 "The attacker fails to seize the targeted realm."
 mpe867_succession.0001.t:0 "The Partition of the Empire"
 mpe867_succession.0001.desc:0 "Under Confederate Partition, your younger siblings demand independent royal crowns from the late Emperor's realm. Will you dissolve the imperial hegemony in peace, or fight to compel their submission?"
 mpe867_succession.0001.a:0 "Surrender the Hegemony and grant them independence."
 mpe867_succession.0001.b:0 "The Empire is indivisible—submit or face war!"
 mpe867_chaplain.0001.t:0 "A Grand Claim Fabricated"
 mpe867_chaplain.0001.desc:0 "Your Court Chaplain has uncovered ancient charters supporting a claim over the entire Duchy."
 mpe867_chaplain.0001.a:0 "Press the Duchy claim (250 Gold)"
 mpe867_chaplain.0001.b:0 "Settle for the County claim (100 Gold)"
 mpe867_papal_tithe_modifier:0 "Papal Church Tithes"
 mpe867_papal_tithe_modifier_desc:0 "Annual church tithes collected from Western Christian bishoprics and parishes."
 mpe867_patriarch_tithe_modifier:0 "Patriarchal Church Tithes"
 mpe867_patriarch_tithe_modifier_desc:0 "Annual church tithes collected from Eastern Christian bishoprics."
 mpe867_hof_tithe_modifier:0 "Spiritual Head of Faith Tithes"
 mpe867_hof_tithe_modifier_desc:0 "Annual tithes collected from temples of the faith."
 mpe867_too_many_k_duchies_modifier:0 "Too Many Held Duchies"
"""


def generate_mechanics(mod_dir: Path | None = None) -> dict[str, Any]:
    paths = get_paths()
    out_dir = mod_dir or paths.mod_output_dir

    files: dict[str, tuple[str, str]] = {
        "common/holdings/mpe867_holdings.txt": (HOLDINGS_TXT, "utf-8-sig"),
        "common/districts/mpe867_districts.txt": (DISTRICTS_TXT, "utf-8-sig"),
        "common/buildings/holding_buildings/mpe867_unsettled_buildings.txt": (UNSETTLED_BUILDINGS_TXT, "utf-8-sig"),
        "common/game_concepts/mpe867_game_concepts.txt": (GAME_CONCEPTS_TXT, "utf-8-sig"),
        "gfx/interface/illustrations/scripted_illustrations/zz_mpe867_illustrations.txt": (ILLUSTRATIONS_TXT, "utf-8-sig"),
        "common/scripted_triggers/mpe867_hegemony_triggers.txt": (TRIGGERS_TXT, "utf-8-sig"),
        "common/character_interactions/mpe867_found_holding_interaction.txt": (FOUND_HOLDING_INTERACTION_TXT, "utf-8-sig"),
        "common/decisions/mpe867_decisions.txt": (DECISIONS_TXT, "utf-8-sig"),
        "common/on_action/mpe867_succession_on_actions.txt": (SUCCESSION_ON_ACTION_TXT, "utf-8-sig"),
        "events/mpe867_succession_events.txt": (SUCCESSION_EVENTS_TXT, "utf-8-sig"),
        "common/casus_belli_types/mpe867_casus_belli.txt": (CASUS_BELLI_TXT, "utf-8-sig"),
        "common/scripted_effects/mpe867_legend_cb_reset.txt": (LEGEND_RESET_EFFECT_TXT, "utf-8-sig"),
        "localization/english/mpe867_mechanics_l_english.yml": (MECHANICS_LOC_YML, "utf-8-sig"),
    }

    written: list[str] = []

    # Remove orphaned fabricate claim event if left over from an earlier build
    stale_chaplain = out_dir / "events/councillor_task_events/mpe867_fabricate_claim_events.txt"
    if stale_chaplain.exists():
        stale_chaplain.unlink()

    # Copy herder_holding.dds -> unsettled_holding.dds for county view barony tab icon
    if paths.ck3_install_dir.is_dir():
        tab_src = paths.ck3_install_dir / "game/gfx/interface/icons/holding_types_tab/herder_holding.dds"
        if tab_src.is_file():
            tab_dst = out_dir / "gfx/interface/icons/holding_types_tab/unsettled_holding.dds"
            tab_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tab_src, tab_dst)
            written.append("gfx/interface/icons/holding_types_tab/unsettled_holding.dds")

        # Add unsettled_holding to valid_holdings of all landed governments so unsettled counties
        # never force Tribal/Wanua/Mandala/Nomad/Ritsuryo/Meritocratic/Clan vassals into Feudal.
        gov_src_dir = paths.ck3_install_dir / "game/common/governments"
        gov_out_dir = out_dir / "common/governments"
        if gov_src_dir.is_dir():
            gov_out_dir.mkdir(parents=True, exist_ok=True)
            vh_re = re.compile(r"(valid_holdings\s*=\s*\{)([^\}]*)(\})")
            for gfile in sorted(gov_src_dir.glob("*.txt")):
                gtxt = gfile.read_text(encoding="utf-8-sig", errors="replace")

                def _add_unsettled(m: re.Match[str]) -> str:
                    body = m.group(2)
                    if "unsettled_holding" in body:
                        return m.group(0)
                    return f"{m.group(1)}{body.rstrip()} unsettled_holding {m.group(3)}"

                new_gtxt = vh_re.sub(_add_unsettled, gtxt)
                if new_gtxt != gtxt:
                    (gov_out_dir / gfile.name).write_text(new_gtxt, encoding="utf-8-sig")
                    written.append(f"common/governments/{gfile.name}")

    for rel, (content, enc) in files.items():
        p = out_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding=enc)
        written.append(rel)

    return {"mechanics_files_written": written}


if __name__ == "__main__":
    print(json.dumps(generate_mechanics(), indent=2))
