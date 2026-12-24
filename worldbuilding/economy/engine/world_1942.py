"""People, houses and cultures at the opening of 1942, taken from canon/ROYAL_FAMILIES.md, GREAT_HOUSES.md, rulers.md and the
Cultural Atlas. Traits, house power, loyalty and cultural figures are working numbers and can be changed here.

FAMILIES, one person a line:  Name, sex and age, then
  ruler, regent, heir      their place; "regent" governs until the ruler is 18
  +A+B                     child of A and B.  ~ is the ruler's late father, ~~ the ruler's late grandfather
  =A                       married to A;  <House@Nation> is where a husband or wife came from
  >House@Nation            married to somebody of that house who is not named in canon; >? is a family canon does not name
  widowed, dead, away      away: left the family by marrying into another realm
"""

FAMILIES = """
@Suravena | Hang Rakai | sons
Zainal m51 ruler +~
Eliana f48 =Zainal <Sarakidis@Ner>
Arian m26 +Zainal+Eliana heir
Leona f22 +Zainal+Eliana
Amira f20 +Zainal+Eliana
Zain m17 +Zainal+Eliana
Sofia f12 +Zainal+Eliana
Mariam f55 +~ >?
Ibrahim m74 +~~ widowed
@Naviraya | Farrokhzad | sons
Vijaya m67 ruler +~
Malini f64 =Vijaya <Jayawardane>
Anjali f43 +Vijaya+Malini >?
Darius m39 +Vijaya+Malini heir >?
Ardeshir m34 +Vijaya+Malini >?
Nilani f30 +Vijaya+Malini >?
Yasmina f61 +~ widowed
Darius-the-Younger m17 +Darius
@Mazheran | Makinen | sons
Rashid m45 ruler +~
Laila f43 =Rashid <al-Mansuri>
Rashid-the-Younger m20 +Rashid+Laila heir
Soraya f17 +Rashid+Laila
Karim m12 +Rashid+Laila
Nadia f39 +~ >Ben Azzar
@Vardburg | ban Magdangal | sons
Lorenzo m60 ruler +~
Hye-rin f48 =Lorenzo <Kang@Dunseol>
Rafael m26 +Lorenzo+Hye-rin heir
Elena f22 +Lorenzo+Hye-rin
Ferdinand m54 +~ >?
Amalia f64 +~ >ban Dalisay
@Dunseol | Kang | sons
Seong-jun m53 ruler +~
Min-hwa f50 =Seong-jun <Seong>
Ji-hwan m29 +Seong-jun+Min-hwa heir
Hae-rin f24 +Seong-jun+Min-hwa
Min-ho m46 +~ >Yun
Min-jun m20 +Min-ho
@Oravento | Batbold-Alcantara | sons
Sonny m40 ruler +~
Beatriz f34 =Sonny <de Alvarenga>
Gabriela f15 +Sonny+Beatriz
Mariana f12 +Sonny+Beatriz
Temira f10 +Sonny+Beatriz
Catarina f8 +Sonny+Beatriz
Augusta f5 +Sonny+Beatriz
Isabelinha f3 +Sonny+Beatriz
Little-Beatriz f2 +Sonny+Beatriz
Isabel f35 +~ away
Henrique m33 +~
Batu m65 +~~ widowed
@Seyakara | Kurozade | sons
Akihiro m25 ruler +~
Osmanobu m21 +~ heir
Aiko f19 +~
Masanori m57 +~~ >?
@Doramet | Sekar | sons
Sekar f34 ruler +~
Lhamo f30 +~ >al-Nuri@Nalaru
Elder-Brother m40 +~ dead
Young-Nephew m12 +Elder-Brother
@Merekhet | Hassan-Sukarta | sons
Arya m24 ruler +~
Amira f22 =Arya <al-Nasiri>
Layla f0 +Arya+Amira
Nadia f29 +~ away
Daniel m20 +~ heir
Friedrich m53 +~~ >?
@Farvik | Keita | sons
Hamzah m48 ruler +~
Aminata f45 =Hamzah <Sissokar>
Sundiata m23 +Hamzah+Aminata heir
Aisha f20 +Hamzah+Aminata
Ivar m16 +Hamzah+Aminata
@Zhaoren | Li | sons
Weiren m1 ruler +Zhenwei+Weitian
Zhenwei m27 +~ dead
Weitian f19 =Zhenwei regent <Lu>
Zeming m25 +~ heir
Chengyuan m58 +~~ >?
Meiying f31 +~ >?
@Ner | Kyriakos | sons
Hassan m42 ruler +~
Eleni f40 =Hassan <Drenakis>
Thalia f15 +Hassan+Eleni heir
Leonidas m36 +~ >?
Despina f68 +~~ widowed
@Orunaka | Oyang | sons
Oyang m58 ruler +~
Miyara f50 =Oyang <Arakachi>
Takeru m29 +Oyang+Miyara heir
Amaya f25 +Oyang+Miyara
Haru m21 +Oyang+Miyara
Hanae f18 +Oyang+Miyara
Tama m14 +Oyang+Miyara
Younger-Sister f54 +~ >?
@Tamaruq | Anuk | sons
Tu m80 ruler +~ widowed
Old-Nuka m54 +Tu dead
Amaya f52 +Tu >?
Ivik m48 +Tu >?
Taziri f44 +Tu >?
Nuka m31 +Old-Nuka heir >?
Imani f73 +~ widowed
@Koralen | Gurung | sons
Tamati m52 ruler +~
Anika f49 =Tamati <Khoravan>
Kiran m22 +Tamati+Anika heir
Mira f20 +Tamati+Anika
Arjun m17 +Tamati+Anika
Rohan m13 +Tamati+Anika
Matiu m45 +~ >?
@Varmeya | Varman | eldest
Isabela f21 ruler +~+Eleanor
Eleanor f46 =~ <Athelwyn@Aravela> widowed
@Nurakai | Aisingkara | sons
Mappalarang m47 ruler +~
Sari f44 =Mappalarang <Tenriwana>
Kirana f23 +Mappalarang+Sari heir
Indira f19 +Mappalarang+Sari
La-Makkara m39 +~ >Hulan
We-Tenri f35 +~
@Navarisse | Naporov | eldest
Natalia f39 ruler +~
Daniyar m43 =Natalia <Temirzhan>
Alexandra f17 +Natalia+Daniyar heir
Nikolai m13 +Natalia+Daniyar
Ekaterina f35 +~ away
Old-Mikhail m44 +~ dead
Mikhail m19 +Old-Mikhail
Viktor m65 +~~ widowed
@Indravai | Rao | sons
Auguste m49 ruler +~
Anjali f43 =Auguste <Senavira>
Pierre m40 +~ heir
Ekaterina f35 =Pierre <Naporov@Navarisse>
Alexandre m12 +Pierre+Ekaterina
Leela f9 +Pierre+Ekaterina
Isabelle f53 +~ >Venkataran
Lakshmi f71 +~~ widowed
@Walim | Lacoste | sons
Samira f46 ruler widowed
Idris m50 =Samira +~ dead
Aliksandar m6 +Idris+Samira heir
Farid m42 +~ >?
Yasmina f39 +~ >al-Rashdan
Khalid m67 +~~ widowed
@Talumara | Sailendra | sons
Willem m52 ruler +~
Amara f50 =Willem <Suryawan>
Adrian m27 +Willem+Amara heir
Maya f23 +Willem+Amara
Raden m19 +Willem+Amara
Rania f16 +Willem+Amara
Helena f56 +~ >Wiratama
Hendrik m47 +~ >?
@Aruhanga | Kamui | eldest
Mele f63 ruler +~ widowed
Malia f37 +Mele heir >?
Sione m59 +~ >?
Hana f55 +~ widowed
Malias-Eldest m15 +Malia
Malias-Second f12 +Malia
Malias-Third m9 +Malia
Malias-Fourth f6 +Malia
@Chavaran | Kila | sons
Pieter m25 ruler +~+Sari
Sari f50 =~ <Ramai> widowed
Amara f28 +~+Sari heir
Rafael m32 =Amara <de Monteluz@Savarene>
Linh f19 +~+Sari
Henri m52 +~~ >?
@Isandlmarke | Dlamini | sons
Iskandar m45 ruler +~
Thandeka f42 =Iskandar <Mvelani>
Mandla m21 +Iskandar+Thandeka heir
Zanele f19 +Iskandar+Thandeka
Sibusiso m14 +Iskandar+Thandeka
Themba m11 +Iskandar+Thandeka
Nokuthula f7 +Iskandar+Thandeka
Khaya m38 +~ >Mavundla
@Veyland | Didi | eldest
Safiyya f29 ruler +~
Ibrahim m24 +~ heir
Astrid f57 +~~ >Haldorsen
Harun m61 +~~ >?
@Omarvik | Syah | sons
Mansur m62 ruler +~
Mariam f55 =Mansur <al-Bahri>
Khalid m35 +Mansur+Mariam heir >al-Safri
Ibrahim m30 +Mansur+Mariam
Amira f26 +Mansur+Mariam
Osman m23 +Mansur+Mariam
Freya f18 +Mansur+Mariam
Leila f14 +Mansur+Mariam
Yusuf m57 +~ >?
Khalids-Eldest m9 +Khalid
Khalids-Second f6 +Khalid
@Taluyr | Kairen | sons
Arslan m72 ruler +~
Aylin f55 =Arslan <Qarayel>
Arslan-II m30 +Arslan+Aylin heir
Kaya m27 +Arslan+Aylin
Temir m24 +Arslan+Aylin
Selim m21 +Arslan+Aylin
Murad m64 +~ widowed
@Samarvan | Hakobyan | sons
Timur m73 ruler +~ widowed
Levon m48 +Timur heir
Lilit f47 =Levon <Aramyan>
Mariam f44 +Timur away
Vahan m39 +Timur >?
Anoush f36 +Timur >?
Tigran m32 +Timur >?
Tamar f68 +~ widowed
Nare f26 +Levon+Lilit
@Yaxara | Traan | sons
Itzam m38 ruler +~
Ixchel f36 =Itzam <Balam>
Nicte f16 +Itzam+Ixchel
Yax-Kaan m13 +Itzam+Ixchel heir
Sak-Ixik f11 +Itzam+Ixchel
Kan-Ek m8 +Itzam+Ixchel
Xunaan f6 +Itzam+Ixchel
Ajaw m3 +Itzam+Ixchel
Ek m32 +~ >?
@Savarene | de Valmontoya | eldest
Marisol f48 ruler +~
Aleksander m46 =Marisol <Warsame@Daranow>
Catalina f23 +Marisol+Aleksander heir
Elena f15 +Marisol+Aleksander
Ines f53 +~ >de Monteluz
Gabriel m42 +~ >?
@Daranow | Warsame | sons
Jan m49 ruler +~
Zofia f43 =Jan <Zaleski>
Helena f20 +Jan+Zofia
Tomasz m16 +Jan+Zofia heir
Aleksander m46 +~ away
Jadwiga f41 +~ >Wierzbicki
@Maravia | Inti | sons
Seru m43 ruler +~
Adriana f42 =Seru <de Valcázar@Savarene>
Milena f20 +Seru+Adriana heir
Vukadin m62 +~~ widowed
Stefan m37 +~
@Aravela | Thiridhamma | sons
Edward m44 ruler +~
May-Thida f33 =Edward <Vayathiri>
Charlotte f10 +Edward+May-Thida
Arthur m6 +Edward+May-Thida heir
Amelia f0 +Edward+May-Thida
Victoria f47 +~ away
George m38 +~ >Athelwyn
@Rakhthai | Siraya | eldest
Siraya f57 ruler +~ widowed
Malai f32 +Siraya heir >?
Dara f51 +~ >?
Surin m28 +Dara
Malais-Eldest f8 +Malai
Malais-Second m5 +Malai
@Tharawa | Pan | sons
Jian m46 ruler +~
Mei-Lin f44 =Jian <Lin>
Wei m23 +Jian+Mei-Lin heir
Ren m21 +Jian+Mei-Lin
Lian f20 +Jian+Mei-Lin
Mei f17 +Jian+Mei-Lin
Yu m15 +Jian+Mei-Lin
An f9 +Jian+Mei-Lin
@Vairao | Nuku | eldest
Mareva f54 ruler +~
Tane m56 =Mareva <Tevarii>
Arii m29 +Mareva+Tane heir >?
Hina f26 +Mareva+Tane
Moana f58 +~ >?
Ariis-Eldest m5 +Arii
Ariis-Second f2 +Arii
@Walaroa | Mabo | eldest
Daeng m51 ruler +~
Amina f48 =Daeng <Lantara>
Laila f26 +Daeng+Amina heir
Arman m44 +~ >?
@Nalaru | Taitano | sons
Rafael m15 ruler +~
Nahla f30 regent +~ heir
Josefina f54 +~~ widowed
Joaquin m57 +~~ >?
"""

# Named members of great houses whom canon proposes as husbands or wives:  Name, sex and age, house, nation, for whom.
MATCHES = """
Arun m26 Viraseth Varmeya Isabela
William m26 Wetherell Aravela Isabela
Reika f24 Kanzaki Seyakara Akihiro
Lien f24 Dharanai Chavaran Pieter
Amari f24 Jandarei Chavaran Pieter
Dawit m36 Gebrenat Doramet Sekar
Erik m32 Haldorsen Veyland Safiyya
Adrian m18 Matanai Nalaru Nahla
Yosef m34 Gebrenat Doramet Nahla
"""
# Royal pairs that canon proposes. Nothing is settled; these only make a match likelier.
HOPES = [("Seyakara", "Akihiro", "Dunseol", "Hae-rin"), ("Varmeya", "Isabela", "Talumara", "Adrian"),
         ("Veyland", "Safiyya", "Omarvik", "Ibrahim"), ("Taluyr", "Arslan-II", "Samarvan", "Nare")]

# Great houses: what they live by, power from 1 to 10, and how they feel about their crown from -10 to 10.
HOUSES = {
    "Navarisse": "Temirzhan land 7 1, Volchenne industry 9 5, Devran land 6 -3, Belskarin army 7 6, de Varenne court 6 6, Choudharen farms 7 3, Vetrovin land 5 5",
    "Nurakai": "Tenriwana sea 9 1, Hulan army 8 6",
    "Aravela": "Athelwyn land 7 2, Vayathiri sea 8 6, Wetherell sea 7 5, Fairbourne press 6 2",
    "Varmeya": "Viraseth land 7 0, Sovannareth court 8 6, Ravelo farms 7 2, de Noronha trade 4 2",
    "Talumara": "Suryawan finance 9 5, Wiratama court 7 6, Velasarin land 5 -1, Wibisana industry 6 4",
    "Chavaran": "Dharanai industry 8 3, Ramai army 6 5, Jandarei trade 4 2",
    "Zhaoren": "Lu land 7 2",
    "Ner": "Shen–Senaris land 6 0, Argyrenos land 7 -1, Sarakidis sea 7 1, Drenakis army 7 5",
    "Mazheran": "Rautanen land 6 1, al-Mansuri army 9 5, Darveshan land 5 -3, Ben Azzar finance 7 4",
    "Vardburg": "ban Dalisay industry 9 5, ban Salcedo industry 7 4",
    "Samarvan": "Vardanyan finance 8 5, Aramyan army 7 5",
    "Indravai": "Senavira land 7 2, Venkataran court 7 5, Talavasa sea 6 1",
    "Koralen": "Khoravan army 8 5, Te Raukura sea 6 4, Thaparan land 6 5, Pradhan industry 6 5",
    "Walim": "al-Rashdan land 7 -2, Maradain sea 7 1, Nambayar finance 6 4",
    "Savarene": "de Monteluz trade 8 5, de Valcázar land 7 3",
    "Tharawa": "Salinaw land 6 2, Lin trade 7 5, Liang industry 6 4",
    "Nalaru": "Matanai land 7 -1, al-Nuri land 7 3",
    "Suravena": "Bellavari land 8 2, Vardesh trade 7 4",
    "Naviraya": "Jayawardane land 7 5, Wijesekara sea 6 3",
    "Isandlmarke": "Mvelani army 8 5, Mavundla industry 7 2",
    "Farvik": "Sissokar land 7 5",
    "Veyland": "Haldorsen sea 8 4",
    "Omarvik": "al-Bahri sea 8 6, al-Safri trade 7 5, Skeldar land 4 -1",
    "Dunseol": "Seong land 7 3, Yun court 8 5",
    "Oravento": "Bataran army 8 4, de Alvarenga trade 8 2",
    "Taluyr": "Qarayel army 8 6",
    "Seyakara": "Kanzaki sea 8 5, Saruhan land 6 1, Mizuhara industry 7 5",
    "Merekhet": "al-Nasiri land 8 4, Adler trade 5 2",
    "Doramet": "Gebrenat land 7 2",
    "Yaxara": "Balam land 7 2, Xul farms 6 3",
    "Rakhthai": "Sirivong court 7 6",
    "Tamaruq": "Kel Azaran trade 8 4",
    "Daranow": "Zaleski army 8 5, Wierzbicki industry 7 4",
    "Aruhanga": "Vakalani land 7 5",
    "Orunaka": "Arakachi sea 8 6",
    "Vairao": "Tevarii land 7 5",
    "Walaroa": "Lantara sea 7 5",
    "Maravia": "Radanović land 7 -5, Vunarewa land 6 -3, Vesković land 7 1",
}

# Ambition, caution, honor, temper, love of open trade, skill: 1 to 10.
TRAITS = ("ambition", "caution", "honor", "temper", "trade", "skill")
CHARACTER = {
    "Suravena": (3, 8, 9, 2, 9, 7), "Naviraya": (5, 6, 5, 8, 4, 7), "Mazheran": (3, 5, 6, 4, 6, 3), "Vardburg": (7, 7, 7, 4, 6, 9),
    "Dunseol": (4, 8, 7, 3, 6, 6), "Oravento": (7, 2, 5, 8, 6, 3), "Seyakara": (8, 5, 4, 4, 6, 9), "Doramet": (2, 6, 10, 4, 4, 5),
    "Merekhet": (8, 6, 6, 7, 6, 6), "Farvik": (4, 8, 7, 3, 7, 7), "Zhaoren": (6, 6, 5, 5, 6, 5), "Ner": (10, 2, 5, 9, 4, 6),
    "Orunaka": (4, 7, 8, 3, 8, 7), "Tamaruq": (4, 6, 8, 4, 6, 8), "Koralen": (4, 7, 10, 5, 3, 7), "Varmeya": (4, 7, 8, 2, 7, 4),
    "Nurakai": (9, 3, 6, 9, 6, 5), "Navarisse": (8, 6, 6, 6, 7, 8), "Indravai": (3, 6, 8, 2, 9, 7), "Walim": (5, 8, 5, 5, 7, 6),
    "Talumara": (6, 6, 7, 3, 9, 8), "Aruhanga": (2, 8, 8, 4, 4, 7), "Chavaran": (6, 5, 8, 7, 3, 5), "Isandlmarke": (10, 6, 6, 6, 4, 9),
    "Veyland": (5, 4, 7, 6, 7, 7), "Omarvik": (4, 8, 10, 4, 8, 7), "Taluyr": (5, 6, 8, 6, 6, 7), "Samarvan": (7, 8, 6, 1, 9, 9),
    "Yaxara": (5, 6, 6, 7, 3, 5), "Savarene": (8, 5, 6, 8, 7, 8), "Daranow": (4, 7, 8, 8, 6, 6), "Maravia": (5, 8, 2, 10, 2, 5),
    "Aravela": (4, 9, 8, 2, 7, 8), "Rakhthai": (4, 8, 6, 2, 8, 9), "Tharawa": (4, 6, 8, 7, 6, 7), "Vairao": (2, 5, 10, 1, 9, 6),
    "Walaroa": (4, 8, 6, 6, 4, 7), "Nalaru": (4, 3, 5, 5, 6, 3),
}

# Culture: how open to foreigners (1 to 5), how martial (1 to 5), and the roots a nation shares with others.
# Each shared root is worth its points in ROOTS.
ROOTS = {"nine_sultanates": 1, "rukhane": 1, "avarni": 1, "kesarine": 1.5, "classical_east": 1, "four_roads": 1.5, "banner_lands": 1,
         "northern_crowns": 1, "great_river": 1, "highland_springs": 1, "seven_standards": 1.5, "southern_first_peoples": 1, "southern_courts": 1.5,
         "desert_wells": 1, "wayfinders": 2, "island_seas": 1, "varman": 2, "eastern_isles": 1, "westeran": 1}
CULTURE = {
    "Suravena": (5, 1, "nine_sultanates kesarine"), "Naviraya": (2, 4, "nine_sultanates"), "Mazheran": (3, 2, "nine_sultanates rukhane avarni"),
    "Vardburg": (3, 4, "northern_crowns"), "Dunseol": (3, 3, "northern_crowns banner_lands"), "Oravento": (4, 4, "northern_crowns banner_lands"),
    "Seyakara": (3, 4, "great_river"), "Doramet": (2, 2, "great_river highland_springs"), "Merekhet": (2, 4, "great_river"),
    "Farvik": (3, 3, "nine_sultanates rukhane avarni"), "Zhaoren": (2, 3, "nine_sultanates"), "Ner": (3, 5, "nine_sultanates kesarine"),
    "Orunaka": (5, 3, "wayfinders southern_first_peoples island_seas"), "Tamaruq": (3, 2, "southern_first_peoples desert_wells"),
    "Koralen": (2, 5, "southern_first_peoples seven_standards"), "Varmeya": (3, 4, "classical_east varman"), "Nurakai": (3, 5, "banner_lands island_seas"),
    "Navarisse": (4, 4, "kesarine southern_courts"), "Indravai": (5, 2, "kesarine southern_courts southern_first_peoples"),
    "Walim": (4, 3, "southern_courts desert_wells"), "Talumara": (5, 2, "classical_east island_seas"), "Aruhanga": (2, 1, "wayfinders island_seas"),
    "Chavaran": (3, 4, "classical_east island_seas"), "Isandlmarke": (2, 5, "nine_sultanates rukhane"), "Veyland": (4, 3, "nine_sultanates rukhane avarni"),
    "Omarvik": (4, 3, "nine_sultanates rukhane avarni"), "Taluyr": (3, 5, "four_roads banner_lands"), "Samarvan": (5, 2, "four_roads"),
    "Yaxara": (1, 3, "classical_east"), "Savarene": (4, 4, "eastern_isles"), "Daranow": (3, 4, "eastern_isles"), "Maravia": (1, 3, "eastern_isles"),
    "Aravela": (4, 3, "varman classical_east westeran"), "Rakhthai": (3, 3, "classical_east island_seas"), "Tharawa": (3, 3, "westeran island_seas"),
    "Vairao": (5, 1, "island_seas"), "Walaroa": (2, 2, "island_seas"), "Nalaru": (4, 1, "highland_springs island_seas"),
}

# Old quarrels and ties between nations that the authored 1942 scores leave out.
OLD_TIES = {
    ("Aravela", "Maravia"): -2.5,      # War of the Eastern Crowns
    ("Aravela", "Oravento"): -2, ("Aravela", "Chavaran"): -2, ("Talumara", "Oravento"): -2.5,    # War of the Two Straits
    ("Varmeya", "Daranow"): -2, ("Varmeya", "Maravia"): -2, ("Varmeya", "Tharawa"): -2.5,        # backed Aravela against them
    ("Varmeya", "Rakhthai"): -1,       # the campaign of 1746, against long practice at living side by side
    ("Suravena", "Mazheran"): -1.5,    # Meziran rule, long ago
    ("Suravena", "Isandlmarke"): -.5, ("Merekhet", "Seyakara"): -2, ("Seyakara", "Doramet"): -1, ("Seyakara", "Samarvan"): -1,   # Peninsular War
    ("Mazheran", "Zhaoren"): -.5, ("Navarisse", "Tamaruq"): -1.5, ("Navarisse", "Orunaka"): 0,
    ("Vardburg", "Dunseol"): 2.5,      # Kaiserin Kang Hye-rin
    ("Samarvan", "Oravento"): -1,      # the customs clash of the 1920s
    ("Walaroa", "Savarene"): -1, ("Walaroa", "Aravela"): .5,      # the detained merchantman
    ("Rakhthai", "Chavaran"): 1, ("Rakhthai", "Yaxara"): 1,       # brokered the 1913 peace
    ("Suravena", "Farvik"): 1, ("Suravena", "Veyland"): 1.5,      # convened the northern talks
}
