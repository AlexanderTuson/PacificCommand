"""Hand-coded cultural profiles for the 39 personas in PERSONAS.md.

Edit the tag strings below to change the model; build_similarity.py reads this
module and nothing else. Tags are space-separated and drawn from a loose shared
vocabulary so that overlaps mean something. Four dimensions are coded by hand
(institutions, values, material, economy); the fifth (ancestral heritage) is
computed from root/extra cultures and the neighbourhood table.
"""

# Neighbourhoods, copied from PERSONAS.md.
NEIGHBOURHOODS = {
    "isea": "Malay Bruneian Acehnese Javanese Balinese Filipino Tausug Maguindanao Ternate Tidore Gowa Bone Sundanese Srivijaya",
    "mainland_sea": "Burmese Thai Khmer Cham Vietnamese",
    "polynesia": "Maori Fijian Hawaiian Tongan Samoan Tahitian",
    "melanesia": "Melanesian Torres_Strait",
    "micronesia": "Micronesian Chamorro",
    "taiwan": "Formosan",
    "east_asia": "Chinese Japanese Korean Manchu Ryukyuan Ainu",
    "inner_asia": "Tibetan Mongolian Uyghur Timurid",
    "south_asia": "Indian Punjabi Bengali Gujarati Nepali Sinhala Maldivian",
    "mena": "Persian Ottoman Omani Yemeni Egyptian Moroccan Bedouin Levantine Armenian Tuareg",
    "subsaharan": "Ethiopian Swahili Zulu Mandinka Ashanti Somali Yoruba Malagasy",
    "europe": "Portuguese French Dutch British Italian Greek Russian Polish Swedish Norwegian Danish Irish Scottish German Hungarian Spanish Basque Cossack Croatian Finnish Swiss Welsh Icelandic Bohemian Australian",
    "americas": "American Mexican Andean Brazilian Caribbean Inuit",
}

# Coarser grouping of neighbourhoods, used for the "deep ancestry" term.
MACRO = {
    "isea": "malay_world",
    "mainland_sea": "east_asia_belt", "taiwan": "east_asia_belt", "east_asia": "east_asia_belt",
    "polynesia": "oceania", "melanesia": "oceania", "micronesia": "oceania",
    "inner_asia": "inner_south_asia", "south_asia": "inner_south_asia",
    "mena": "mena", "subsaharan": "africa",
    "europe": "euro_americas", "americas": "euro_americas",
}

# How close two *root* cultures are before looking at anything else.
# Equal roots = 1.0. Otherwise the best matching group below, else 0.
ROOT_GROUPS = [
    ({"Malay", "Bruneian", "Acehnese", "Javanese", "Balinese", "Filipino"}, 0.60),
    ({"Maori", "Fijian"}, 0.50),
    ({"Portuguese", "French", "British", "Dutch"}, 0.40),
]

# id: (power, short name, root, (extra1, extra2), form, I, V, M, E)
P = {}

def add(pid, power, name, root, extras, form, inst, val, mat, eco):
    P[pid] = dict(power=power, name=name, root=root, extras=extras, form=form,
                  I=inst.split(), V=val.split(), M=mat.split(), E=eco.split())

# --- 1 Malay Sultanate (sultanate, Great) -------------------------------
add("MAL-A", "Malay Sultanate", "Contract Empire", "Malay", ("Italian", "Gujarati"), "sultanate",
    "sultanate hereditary_throne hereditary_ministers commercial_law ministerial_government",
    "formality debt_credit_ethic patience_restraint ritual_year",
    "ledger_paper",
    "ore_trade banking_credit harbour_port scale_great")
add("MAL-B", "Malay Sultanate", "Astronomers' Court", "Malay", ("Persian", "Sinhala"), "sultanate",
    "sultanate hereditary_throne ministerial_government",
    "learning rationalism ritual_year poetry_oratory patience_restraint",
    "instruments_charts hydraulic_works",
    "ore_trade rice_irrigation pilotage_charts harbour_port scale_great")
add("MAL-C", "Malay Sultanate", "Mint-Tea Sultanate", "Malay", ("Finnish", "Moroccan"), "sultanate",
    "sultanate hereditary_throne hereditary_ministers ministerial_government ceremonial_household",
    "hospitality patience_restraint formality",
    "courtyard_tile",
    "ore_trade harbour_port scale_great")

# --- 2 Tayabas (provincial administration, Great) -----------------------
add("TAY-A", "Tayabas", "Fiddle-and-Drum Commonwealth", "Filipino", ("Hungarian", "Yoruba"), "provincial_admin",
    "provincial_admin elected_head council_rule civic_associations",
    "poetry_oratory feast_gifting humour_music omens_seers hospitality",
    "drum_music",
    "hemp_rattan upland_farming scale_great")
add("TAY-B", "Tayabas", "Clan Federation", "Filipino", ("Korean", "Scottish"), "provincial_admin",
    "provincial_admin rotating_office clan_houses commercial_law",
    "ancestry_lineage ritual_year feast_gifting formality debt_credit_ethic",
    "ledger_paper",
    "banking_credit hemp_rattan upland_farming scale_great")
add("TAY-C", "Tayabas", "Frontier Captaincy", "Filipino", ("Brazilian", "Mongolian"), "provincial_admin",
    "provincial_admin military_rule",
    "martial_sport honour_code",
    "regimental_drill horse_stud",
    "land_army cavalry upland_farming hemp_rattan scale_great")

# --- 3 Calayan (principality, Middle) -----------------------------------
add("CAL-A", "Calayan", "Shadow Shogunate", "Javanese", ("Japanese", "Ottoman"), "principality",
    "principality hereditary_throne ceremonial_household rank_system palace_school",
    "formality patience_restraint ritual_year honour_code",
    "ornate_dress",
    "cash_crops scale_middle")
add("CAL-B", "Calayan", "Temple-Mountain Court", "Javanese", ("Tibetan", "Ethiopian"), "principality",
    "principality hereditary_throne female_ruler church_state monastic_rule council_rule ministerial_government",
    "ritual_year piety patience_restraint",
    "mountain_palace terraces",
    "cash_crops upland_farming scale_middle")
add("CAL-C", "Calayan", "Staff-College Principality", "Javanese", ("German", "Egyptian"), "principality",
    "principality hereditary_throne general_staff military_rule ceremonial_household",
    "rationalism formality",
    "railways_engineering regimental_drill",
    "cash_crops land_army cavalry scale_middle")

# --- 4 Greater Marudu (sultanate, Middle) -------------------------------
add("MAR-A", "Greater Marudu", "Ancestor Claim", "Bruneian", ("Mandinka", "Icelandic"), "sultanate",
    "sultanate hereditary_throne genealogy_law oral_precedent",
    "ancestry_lineage poetry_oratory memory_precedent honour_code",
    "timber_hall print_paper",
    "gutta_percha cash_crops gold_pearl river_trade scale_middle")
add("MAR-B", "Greater Marudu", "Gold-Stool Court", "Bruneian", ("Ashanti", "Chinese"), "sultanate",
    "sultanate hereditary_throne female_ruler regency exam_bureaucracy ministerial_government ceremonial_household",
    "formality ritual_year ancestry_lineage",
    "regalia_jewels ornate_dress timber_hall",
    "gold_pearl cash_crops river_trade scale_middle")
add("MAR-C", "Greater Marudu", "Orators' Court", "Bruneian", ("Greek", "Punjabi"), "sultanate",
    "sultanate hereditary_throne orator_office ministerial_government",
    "poetry_oratory learning ritual_year",
    "timber_hall drum_music",
    "rice_irrigation cash_crops river_trade scale_middle")

# --- 5 Kelabit Confederacy (confederacy, Middle) ------------------------
add("KEL-A", "Kelabit Confederacy", "Longhouse Canoes", "Maori", ("Ryukyuan", "Basque"), "confederacy",
    "confederacy recallable_head council_rule elder_councils charter_rights",
    "patience_restraint ancestry_lineage martial_sport stoicism",
    "timber_hall boatcraft tattoo_rank",
    "harbour_port fishing_whaling gold_pearl pastoral scale_middle")
add("KEL-B", "Kelabit Confederacy", "Dreaming Confederacy", "Maori", ("Inuit", "Tuareg"), "confederacy",
    "confederacy recallable_head council_rule elder_councils",
    "omens_seers communal_sharing patience_restraint",
    "timber_hall",
    "pastoral caravan_trade harbour_port scale_middle")
add("KEL-C", "Kelabit Confederacy", "Contract League", "Maori", ("Nepali", "Cossack"), "confederacy",
    "confederacy elected_head council_rule citizen_militia elder_councils",
    "contract_sanctity honour_code",
    "regimental_drill",
    "mercenary_hire harbour_port pastoral scale_middle")

# --- 6 Kingdom of Benguet (kingdom, Middle) -----------------------------
add("BEN-A", "Kingdom of Benguet", "Terrace-and-Flood Kingdom", "Portuguese", ("Khmer", "Malagasy"), "kingdom",
    "kingdom hereditary_throne female_ruler parliament",
    "piety mourning_dead ritual_year",
    "terraces hydraulic_works stone_church",
    "rice_irrigation cash_crops scale_middle")
add("BEN-B", "Kingdom of Benguet", "Relic Kingdom", "Portuguese", ("Levantine", "Hawaiian"), "kingdom",
    "kingdom hereditary_throne parliament church_state rank_system",
    "piety omens_seers ancestry_lineage ritual_year",
    "stone_church",
    "cash_crops scale_middle")
add("BEN-C", "Kingdom of Benguet", "Banner Kingdom", "Portuguese", ("Manchu", "Bone"), "kingdom",
    "kingdom hereditary_throne parliament order_military banner_system",
    "honour_code stoicism martial_sport poetry_oratory",
    "banners regimental_drill",
    "land_army seafaring_warriors cash_crops scale_middle")

# --- 7 Abran Empire (empire, Middle) ------------------------------------
add("ABR-A", "Abran Empire", "Exile Empire", "French", ("Russian", "Bengali"), "empire",
    "empire female_ruler guard_kingmaking civil_administration ministerial_government",
    "poetry_oratory aestheticism",
    "ornate_dress",
    "plantation cash_crops scale_middle")
add("ABR-B", "Abran Empire", "Tea-and-Tattoo Court", "French", ("Indian", "Samoan"), "empire",
    "empire hereditary_throne civil_administration ceremonial_household orator_office",
    "formality aestheticism ritual_year",
    "tattoo_rank ornate_dress regalia_jewels terraces",
    "plantation coffee_tea scale_middle")
add("ABR-C", "Abran Empire", "Duelling Empire", "French", ("Bedouin", "Maguindanao"), "empire",
    "empire hereditary_throne civil_administration elder_councils honour_law ceremonial_household",
    "honour_code formality hospitality",
    "horse_stud weapons_dress",
    "plantation cavalry scale_middle")

# --- 8 Banyumas Republic (republic, Middle) -----------------------------
add("BAN-A", "Banyumas Republic", "Guild-and-Stone Republic", "Dutch", ("Srivijaya", "Micronesian"), "republic",
    "republic elected_head council_rule guild_rule commercial_law",
    "rationalism stoicism contract_sanctity debt_credit_ethic",
    "hydraulic_works",
    "banking_credit harbour_port timber_forest scale_middle")
add("BAN-B", "Banyumas Republic", "Elders' Assembly", "Dutch", ("Ainu", "Tongan"), "republic",
    "republic elected_head council_rule elder_councils oral_precedent orator_office",
    "memory_precedent ritual_year nature_reverence",
    "timber_hall",
    "timber_forest river_trade scale_middle")
add("BAN-C", "Banyumas Republic", "Highland Republic", "Dutch", ("Cham", "Melanesian"), "republic",
    "republic elected_head council_rule civil_administration big_man",
    "feast_gifting communal_sharing",
    "timber_hall",
    "upland_farming timber_forest scale_middle")

# --- 9 Kelantan Sultanate (sultanate, Small) ----------------------------
add("KLT-A", "Kelantan Sultanate", "Chiefs' Sultanate", "Acehnese", ("Zulu", "Swiss"), "sultanate",
    "sultanate hereditary_throne council_rule age_regiments citizen_militia",
    "hospitality honour_code",
    "regimental_drill",
    "pastoral land_army harbour_port scale_small")
add("KLT-B", "Kelantan Sultanate", "Wayfinder Sultanate", "Acehnese", ("Maldivian", "Norwegian"), "sultanate",
    "sultanate hereditary_throne female_ruler regency council_rule",
    "stoicism patience_restraint",
    "instruments_charts boatcraft",
    "fishing_whaling pilotage_charts harbour_port scale_small")
add("KLT-C", "Kelantan Sultanate", "Sea-Law Sultanate", "Acehnese", ("Omani", "Danish"), "sultanate",
    "sultanate hereditary_throne customs_service",
    "formality contract_sanctity",
    "white_fort",
    "tolls harbour_port scale_small")

# --- 10 Ponorogo City (principality, city-state) ------------------------
add("PON-A", "Ponorogo City", "Caravan Court", "Balinese", ("Uyghur", "Irish"), "principality",
    "principality hereditary_throne ceremonial_household rank_system",
    "hospitality humour_music ritual_year",
    "courtyard_tile",
    "caravan_trade scale_city")
add("PON-B", "Ponorogo City", "Illuminators' Court", "Balinese", ("Timurid", "Armenian"), "principality",
    "principality hereditary_throne ceremonial_household rank_system",
    "aestheticism learning ritual_year",
    "print_paper instruments_charts",
    "paper_print scale_city")
add("PON-C", "Ponorogo City", "Mandarin Court", "Balinese", ("Vietnamese", "Mexican"), "principality",
    "principality hereditary_throne exam_bureaucracy ceremonial_household rank_system",
    "piety ritual_year formality learning",
    "timber_hall",
    "scale_city")

# --- 11 Kenyah League (league, city-state) ------------------------------
add("KEN-A", "Kenyah League", "Convoy League", "Fijian", ("Swahili", "Spanish"), "league",
    "league delegated_head council_rule commercial_law",
    "contract_sanctity poetry_oratory",
    "",
    "auction_convoy harbour_port tolls scale_city")
add("KEN-B", "Kenyah League", "Clan Diet", "Fijian", ("Somali", "Polish"), "league",
    "league delegated_head council_rule veto_assembly clan_houses",
    "poetry_oratory patience_restraint",
    "banners",
    "upland_farming scale_city")
add("KEN-C", "Kenyah League", "Ridge-Drum Highlands", "Fijian", ("Andean", "Yemeni"), "league",
    "league delegated_head council_rule",
    "hospitality communal_sharing",
    "stone_towers terraces drum_music",
    "coffee_tea upland_farming scale_city")

# --- 12 Apayao (colonial city-state) ------------------------------------
add("APA-A", "Apayao", "Raider Coast-Watch", "British", ("Tausug", "Burmese"), "colonial_city",
    "colonial_city colonial_service customs_service",
    "patience_restraint stoicism",
    "",
    "coastwatch_raiding fishing_whaling gutta_percha timber_forest scale_city")
add("APA-B", "Apayao", "Spice Jetty", "British", ("Ternate", "Thai"), "colonial_city",
    "colonial_city colonial_service customs_service",
    "patience_restraint ritual_year",
    "",
    "spice_trade harbour_port scale_city")
add("APA-C", "Apayao", "Penal Settlement", "British", ("Formosan", "Caribbean"), "colonial_city",
    "colonial_city colonial_service customs_service elected_head",
    "humour_music communal_sharing",
    "",
    "gutta_percha timber_forest scale_city")

# --- 13 Besuki (colonial city-state; Dutch root) ------------------------
add("BES-A", "Besuki", "Clove-and-Frangipani Station", "Dutch", ("Tidore", "Tahitian"), "colonial_city",
    "colonial_city colonial_service",
    "hospitality humour_music aestheticism",
    "",
    "spice_trade harbour_port scale_city")
add("BES-B", "Besuki", "Reef Station", "Dutch", ("Gowa", "Torres_Strait"), "colonial_city",
    "colonial_city colonial_service customs_service",
    "rationalism",
    "instruments_charts",
    "pilotage_charts tolls harbour_port shipbuilding scale_city")
add("BES-C", "Besuki", "Boat-Builders' Station", "Dutch", ("Sundanese", "Chamorro"), "colonial_city",
    "colonial_city colonial_service",
    "aestheticism",
    "boatcraft",
    "shipbuilding harbour_port scale_city")

assert len(P) == 39
