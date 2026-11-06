"""Fictional fleet naming palettes inspired by regional places and polities.

All factions use identical rules and equipment. These are alternate-history
flavor choices, not claims about historical fleets, borders, or ship names.
"""
NATIONS = [
    ('British Empire', 'Port Victoria', 'Warspite,Defiant,Exeter,Valiant,Kent,Arrow,Pioneer,Mercury,Heron,Petrel'),
    ('Australia', 'Port Sydney', 'Australia,Canberra,Hobart,Perth,Adelaide,Arunta,Warramunga,Brisbane,Darwin,Swan'),
    ('New Zealand', 'Port Auckland', 'Aotearoa,Wellington,Waikato,Otago,Taranaki,Canterbury,Tasman,Rakiura,Moana,Tui'),
    ('British Raj', 'Bombay Anchorage', 'Hindustan,Bengal,Punjab,Rajputana,Deccan,Indus,Ganges,Malabar,Coromandel,Narmada'),
    ('Burma', 'Yangon Anchorage', 'Irrawaddy,Mandalay,Bagan,Taungoo,Salween,Pegu,Arakan,Chindwin,Inle,Thalwin'),
    ('Philippines', 'Manila Anchorage', 'Luzon,Visayas,Mindanao,Palawan,Cebu,Bohol,Leyte,Samar,Panay,Mayon'),
    ('Dutch East Indies', 'Batavia Anchorage', 'Java,De Ruyter,Sumatra,De Zeven Provincien,Flores,Timor,Borneo,Bali,Banda,Ternate'),
    ('Japan', 'Yokosuka Anchorage', 'Akagi,Tone,Shigure,Nagato,Mikuma,Fubuki,Sakura,Asahi,Chitose,Hibiki'),
    ('Republic of China', 'Kaohsiung Anchorage', 'Zhongshan,Ninghai,Pinghai,Yixian,Haichen,Yongfeng,Haiqi,Minjiang,Yangtze,Pearl'),
    ('Kingdom of Thailand', 'Sattahip Anchorage', 'Chakri,Thonburi,Sukhothai,Ayutthaya,Naresuan,Taksin,Chao Phraya,Phuket,Pattani,Surin'),
    ('United States', 'Pearl Anchorage', 'Enterprise,Astoria,Fletcher,Washington,Portland,OBrien,McCawley,Liberty,Curtiss,Elco'),
    ('France in the Pacific', 'Noumea Anchorage', 'Bearn,Duguay-Trouin,Le Triomphant,Richelieu,La Galissonniere,Le Fantasque,Caledonie,Tahiti,Surcouf,Alize'),
    ('Portuguese Timor', 'Dili Anchorage', 'Timor,Dili,Afonso,Albuquerque,Lusitania,Atauro,Lifau,Lorosae,Manatuto,Vasco'),
    ('Kingdom of Hawaii', 'Honolulu Anchorage', 'Kamehameha,Kalakaua,Liliuokalani,Oahu,Maui,Kauai,Molokai,Lanai,Hilo,Lehua'),
    ('Kingdom of Tonga', 'Nukualofa Anchorage', 'Tupou,Tongatapu,Vavau,Haapai,Eua,Niuatoputapu,Niuafoou,Taufaahau,Fonua,Moana'),
    ('Kingdom of Samoa', 'Apia Anchorage', 'Savaii,Upolu,Manono,Apolima,Tutuila,Aiga,Malietoa,Salamasina,Vaiala,Matagi'),
    ('Kingdom of Tahiti', 'Papeete Anchorage', 'Pomare,Tahiti,Moorea,Raiatea,Bora Bora,Huahine,Tahaa,Maiao,Tetiaroa,Tuamotu'),
    ('Kingdom of Fiji', 'Suva Anchorage', 'Viti Levu,Vanua Levu,Taveuni,Kadavu,Lau,Rotuma,Yasawa,Lomaiviti,Cakobau,Bau'),
    ('Maori Confederation', 'Waitemata Anchorage', 'Te Arawa,Tainui,Mataatua,Takitimu,Aotea,Tokomaru,Kurahaupo,Ngapuhi,Te Moana,Ranginui'),
    ('Ryukyu Kingdom', 'Naha Anchorage', 'Shuri,Naha,Okinawa,Miyako,Yaeyama,Amami,Kume,Ishigaki,Yonaguni,Nakijin'),
    ('Majapahit', 'Trowulan Anchorage', 'Gajah Mada,Hayam Wuruk,Surya,Brawijaya,Trowulan,Brantas,Wilwatikta,Panji,Singosari,Kawi'),
    ('Srivijaya', 'Palembang Anchorage', 'Sriwijaya,Musi,Suvarnadvipa,Kedukan,Talang,Minanga,Jambi,Bangka,Belitung,Sailendra'),
    ('Sultanate of Malacca', 'Melaka Anchorage', 'Hang Tuah,Hang Jebat,Melaka,Bendahara,Parameswara,Bintan,Riau,Johor,Muar,Laksamana'),
    ('Sultanate of Johor', 'Johor Anchorage', 'Johor,Riau,Lingga,Bintan,Temasek,Muar,Batu Pahat,Tanjung,Endau,Pengerang'),
    ('Sultanate of Aceh', 'Banda Aceh Anchorage', 'Iskandar Muda,Rencong,Aceh,Samudera,Pasai,Sabang,Pidie,Meulaboh,Peureulak,Lamuri'),
    ('Sultanate of Brunei', 'Muara Anchorage', 'Bolkiah,Brunei,Muara,Temburong,Tutong,Belait,Bandar,Seria,Labuan,Darussalam'),
    ('Sultanate of Sulu', 'Jolo Anchorage', 'Sulu,Jolo,Tawi Tawi,Simunul,Basilan,Panglima,Patikul,Sibutu,Balangingi,Tapul'),
    ('Sultanate of Maguindanao', 'Cotabato Anchorage', 'Kudarat,Maguindanao,Pulangi,Cotabato,Buayan,Buluan,Illana,Tamontaka,Simuay,Taviran'),
    ('Sultanate of Ternate', 'Ternate Anchorage', 'Baabullah,Gamalama,Ternate,Hiri,Halmahera,Moti,Makian,Gane,Obi,Sula'),
    ('Sultanate of Tidore', 'Tidore Anchorage', 'Nuku,Tidore,Kie Matubu,Soasio,Mare,Patani,Weda,Maba,Seram,Gebe'),
    ('Kingdom of Gowa', 'Makassar Anchorage', 'Hasanuddin,Gowa,Tallo,Makassar,Somba Opu,Pinisi,Maros,Takalar,Bantaeng,Sulawesi'),
    ('Kingdom of Bone', 'Watampone Anchorage', 'Arung Palakka,Bone,Watampone,La Tenri,Teluk Bone,Pallaka,Cenrana,Bajoe,Lamuru,Wajo'),
    ('Kingdom of Bali', 'Benoa Anchorage', 'Bali,Klungkung,Badung,Karangasem,Buleleng,Tabanan,Gianyar,Jembrana,Agung,Barong'),
    ('Sunda Kingdom', 'Sunda Kelapa Anchorage', 'Siliwangi,Pajajaran,Sunda,Galuh,Pakuan,Citarum,Cisadane,Salak,Gede,Parahyangan'),
    ('Mataram Sultanate', 'Jepara Anchorage', 'Agung,Mataram,Kotagede,Merapi,Jepara,Demak,Lawu,Prambanan,Menoreh,Progo'),
    ('Khmer Empire', 'Kampot Anchorage', 'Angkor,Jayavarman,Baray,Tonle Sap,Bayon,Preah Khan,Banteay,Phnom,Koh Kong,Mekong'),
    ('Champa', 'Vijaya Anchorage', 'Vijaya,Indrapura,Panduranga,Kauthara,Po Nagar,Amaravati,My Son,Thi Nai,Cham,Truong Son'),
    ('Dai Viet', 'Haiphong Anchorage', 'Dai Viet,Bach Dang,Thang Long,Tran Hung Dao,Ly Thai To,Red River,Ha Long,Viet Hai,Van Don,Lam Son'),
    ('Ayutthaya Kingdom', 'Ayutthaya Anchorage', 'Ayutthaya,Narai,Naresuan,Suphanburi,Lopburi,Pasak,Chao Phraya,Phetchaburi,Prasat,Si Ayutthaya'),
    ('Kingdom of Kandy', 'Trincomalee Anchorage', 'Kandy,Senarath,Sri Vikrama,Mahaweli,Senkadagala,Dumbara,Uva,Matale,Gampola,Trinco'),
]

def nation(index):
    name, port, ships = NATIONS[index % len(NATIONS)]
    return {'name':name, 'port':port, 'ships':ships.split(',')}

# Additional regional roots. Compound names below are explicitly fictional
# alternate-history fleet names; they are not historical ship registries.
EXTRA_ROOTS = [
 'Ark Royal,Illustrious,Indomitable,Renown,Repulse,Ajax,Achilles,Neptune,Orion,Dauntless',
 'Melbourne,Sydney,Newcastle,Parramatta,Yarra,Derwent,Torrens,Diamantina,Geelong,Bunbury',
 'Leander,Achilles,Dunedin,Taupo,Pukaki,Hawea,Manawanui,Kahu,Kiwi,Moa',
 'Godavari,Kaveri,Krishna,Sutlej,Jumna,Konkan,Chittagong,Cochin,Travancore,Assam',
 'Mrauk U,Martaban,Tenasserim,Sittang,Bassein,Dawei,Myeik,Hanthawaddy,Shwebo,Toungoo',
 'Apolinario,Mabini,Rizal,Bonifacio,Bataan,Corregidor,Ilocos,Batangas,Zambales,Tarlac',
 'Kortenaer,Piet Hein,Evertsen,Van Ghent,Witte de With,Banckert,Isaac Sweers,Abraham Crijnssen,Krakatau,Merapi',
 'Hiryu,Soryu,Shokaku,Zuikaku,Haruna,Kirishima,Myoko,Takao,Akizuki,Yukikaze',
 'Fuzhou,Xiamen,Guangzhou,Huangpu,Shantou,Keelung,Taiwan,Kinmen,Matsu,Haifeng',
 'Bangkok,Songkhla,Chumphon,Rayong,Trat,Chanthaburi,Krabi,Trang,Satun,Nakhon',
 'Yorktown,Hornet,Saratoga,Lexington,Northampton,New Orleans,Helena,Boise,Laffey,Johnston',
 'Dunkerque,Strasbourg,Algerie,Duquesne,Montcalm,Georges Leygues,Tourville,Suffren,Jeanne dArc,Primauguet',
 'Oecusse,Baucau,Viqueque,Lautem,Ermera,Aileu,Ainaro,Bobonaro,Covalima,Manufahi',
 'Kohala,Kona,Waimea,Hanalei,Waikiki,Kahala,Kaena,Mauna Kea,Mauna Loa,Puna',
 'Lifuka,Pangai,Neiafu,Hunga,Kao,Tofua,Nomuka,Foa,Uoleva,Tafahi',
 'Falealupo,Safotu,Salelologa,Aleipata,Lalomanu,Fagaloa,Leulumoega,Satupaitea,Palauli,Asau',
 'Fakarava,Rangiroa,Tikehau,Manihi,Ahe,Makemo,Hao,Reao,Tatakoto,Hikueru',
 'Levuka,Nausori,Savusavu,Labasa,Rewa,Tailevu,Nadroga,Macuata,Cakaudrove,Beqa',
 'Hokianga,Kaipara,Waitangi,Whangarei,Coromandel,Whakatane,Opotiki,Turanga,Whanganui,Kapiti',
 'Kerama,Tokashiki,Zamami,Aguni,Tarama,Irabu,Iriomote,Taketomi,Kohama,Hateruma',
 'Tuban,Gresik,Lasem,Pati,Kediri,Daha,Janggala,Kahuripan,Penanggungan,Arjuna',
 'Dapunta,Balaputra,Dharmasetu,Muara Takus,Karang Berahi,Batanghari,Kampar,Siak,Rupat,Karimun',
 'Tun Perak,Tun Kudu,Hang Lekir,Hang Lekiu,Hang Kasturi,Upeh,Bertam,Kesang,Merlimau,Jasin',
 'Batu Sawar,Kota Tinggi,Pekan,Pahang,Terengganu,Sedili,Tebrau,Skudai,Pulai,Kukup',
 'Sultanah Safiatuddin,Keumalahayati,Lhokseumawe,Takengon,Gayo,Alas,Singkil,Simeulue,Weh,Breueh',
 'Kampong Ayer,Berakas,Jerudong,Kiulap,Lumut,Panaga,Labi,Banggar,Temburong,Anduki',
 'Pata,Lugus,Siasi,Pandami,Luuk,Indanan,Maimbung,Pangutaran,Mapun,Bongao',
 'Datu Piang,Shariff Kabunsuan,Parang,Barira,Buldon,Matanog,Sultan Mastura,Datu Odin,Pagalungan,Talitay',
 'Sahul,Gamkonora,Dukono,Jailolo,Tobelo,Galela,Kao,Wasile,Dodinga,Sanana',
 'Mansur,Sultan Saifuddin,Fitu,Tuguiha,Tosa,Gurabati,Tome Lou,Akeguraci,Dowora,Rum',
 'Pattingalloang,Tumaparisi,Malino,Jeneponto,Selayar,Bulukumba,Sinjai,Pangkep,Barru,Spermonde',
 'Soppeng,Sengkang,Tempe,Luwu,Palopo,Parepare,Pinrang,Sidrap,Enrekang,Sawitto',
 'Batur,Besakih,Ulun Danu,Nusa Penida,Nusa Lembongan,Ceningan,Menjangan,Serangan,Sanur,Ubud',
 'Tarumanagara,Cirebon,Banten,Sumedang,Tasikmalaya,Garut,Ciamis,Kuningan,Cianjur,Sukabumi',
 'Amangkurat,Senopati,Plered,Kartasura,Surakarta,Yogyakarta,Imogiri,Wonogiri,Pacitan,Parangtritis',
 'Suryavarman,Indravarman,Yasovarman,Jayatataka,Bakong,Roluos,Koh Ker,Beng Mealea,Phnom Kulen,Preah Vihear',
 'Simhapura,Tra Kieu,Dong Duong,Phan Rang,Phan Ri,Binh Dinh,Quy Nhon,Cu Lao Cham,Phu Yen,Nha Trang',
 'Le Loi,Quang Trung,Nguyen Trai,Hue,Da Nang,Quang Ninh,Thanh Hoa,Nghe An,Quang Binh,Phu Quoc',
 'Borommaracha,Trailok,Prasat Thong,Phitsanulok,Kamphaeng Phet,Nakhon Sawan,Ang Thong,Sing Buri,Saraburi,Nonthaburi',
 'Vimaladharmasuriya,Rajasinha,Kundasale,Hanguranketha,Badulla,Welimada,Monaragala,Nuwara Eliya,Kurunegala,Anuradhapura',
]

# Each class follows its own naming convention, the way real navies do, so a
# name tells you what kind of ship you are looking at. Pools are large enough
# that a long campaign rarely repeats; when one is exhausted the next ship of
# that name takes a numeral, which is how navies reuse a name in practice.

BATTLE_HONOURS = (
 'Thunderer Conqueror Vanguard Sovereign Monarch Dominion Imperator Leviathan Colossus Goliath Titan Olympus '
 'Invincible Indomitable Irresistible Implacable Inflexible Formidable Redoubtable Magnificent Majestic Imperial '
 'Agamemnon Achilles Ajax Hector Perseus Orion Atlas Hyperion Theseus Odysseus Prometheus Hercules '
 'Warlord Overlord Paramount Supreme Regent Crown Scepter Diadem Bastion Citadel Rampart Keystone '
 'Avalanche Earthquake Volcano Maelstrom Cyclone Hurricane Typhoon Monsoon Tempest Thunderbolt Firestorm Ironside '
 'Resolution Revenge Retribution Vengeance Nemesis Reckoning Judgement Verdict Sentinel Warden Guardian Protector'
).split()

CITY_HONOURS = (
 'Ashford Bellhaven Carrowmore Dunbarton Eastmarch Fairhaven Goldport Harrowgate Ironhaven Jamestown Kingsbridge '
 'Lancaster Marchford Newhaven Oakhaven Pinebluff Queensport Ravenhall Stonegate Thornbury Ulverston Vinemont '
 'Westmarch Yorkhaven Amberfield Brightwater Crosshaven Deepwater Elmridge Foxhaven Greenmoor Highcastle '
 'Ivorygate Junipers Kestrelton Longreach Millbrook Northgate Orchards Palisade Quarryhill Redhaven Southmoor '
 'Templeton Underhill Valemont Whitestone Yewbridge Alderford Briarcliff Clearwater Dovecote Edgewater'
).split()

RIVER_HONOURS = (
 'Alder Brandywine Clearbrook Dovewater Eddystone Fallowbrook Greenwater Hazelbrook Inchbrook Jadewater Kingfisher '
 'Larkwater Mallowbrook Nightwater Otterbrook Pearlwater Quickwater Rushbrook Silverwater Thornwater Umberbrook '
 'Verdewater Willowbrook Yarrowbrook Amberflow Bluewater Coldspring Deepford Elmwater Foxwater Glimmerbrook '
 'Harrowwater Icebrook Junewater Kelpwater Lilywater Mistwater Northflow Oakwater Pineflow Quietwater Reedwater '
 'Stillwater Tidebrook Underflow Violetbrook Westflow Yellowbrook Ashwater Birchbrook Cedarflow Driftwater'
).split()

VIRTUE_HONOURS = (
 'Dauntless Valiant Vigilant Relentless Intrepid Audacious Resolute Tenacious Steadfast Undaunted Fearless Gallant '
 'Ardent Zealous Defiant Stalwart Unyielding Indefatigable Persistent Enduring Doughty Spirited Rousing Earnest '
 'Swift Nimble Fleet Rapid Headlong Hasty Quickstep Sprightly Lively Agile Deft Keen '
 'Falcon Hawk Osprey Kestrel Merlin Harrier Shrike Peregrine Gannet Petrel Skua Tern '
 'Sabre Cutlass Rapier Javelin Lance Halberd Partisan Glaive Broadsword Claymore Falchion Scimitar '
 'Lightning Comet Meteor Starfall Nova Pulsar Quasar Aurora Zenith Eclipse Twilight Daybreak '
 'Hussar Dragoon Lancer Grenadier Fusilier Cuirassier Rifleman Highlander Bowman Yeoman Ranger Scout'
).split()

SUMMIT_HONOURS = (
 'Highwatch Stormcrest Cloudspire Snowcrown Frostpeak Greyridge Ironcrest Silverspire Goldcrest Blackridge '
 'Whitecrown Redcrest Thunderpeak Eaglecrest Falconridge Ravencrest Wolfridge Bearcrest Lionridge Stagcrest '
 'Pineridge Cedarcrest Ashridge Elmcrest Oakridge Birchcrest Willowridge Alderpeak Hazelcrest Rowanridge '
 'Sunspire Moonridge Starcrest Dawnpeak Duskridge Nightcrest Mistpeak Rainridge Windcrest Skyreach'
).split()

TRADE_HONOURS = (
 'Northern Star,Southern Cross,Eastern Light,Western Wind,Morning Star,Evening Star,Polaris,Vega,Altair,Sirius,'
 'Rigel,Deneb,Antares,Arcturus,Capella,Procyon,Aldebaran,Bellatrix,Spica,Regulus,'
 'Providence,Endeavour,Enterprise,Industry,Commerce,Prosperity,Bounty,Harvest,Granary,Wellspring,'
 'Faithful Trader,Honest Merchant,Fair Exchange,Steady Keel,Full Measure,Safe Passage,Long Haul,Mainstay,'
 'Cornucopia,Abundance,Increase,Surplus,Reserve,Stockpile,Lifeline,Freehold,Keelson,Dockland,Quayside,Tidewater'
).split(',')

# A third tranche of names per nation, in the same order as NATIONS. Together
# with each nation's own two lists this gives every fleet its own vocabulary,
# so a Hawaiian fleet never sails under Cornish names.
FURTHER_ROOTS = [
 'Barham,Rodney,Nelson,Hood,Howe,Anson,Tiger,Lion,Dragon,Danae,Dauntless,Diomede,Emerald,Enterprise,Frobisher,Hawkins,Cornwall,Suffolk,Berwick,Devonshire',
 'Shropshire,Quiberon,Quickmatch,Bataan,Anzac,Tobruk,Vendetta,Voyager,Vampire,Stuart,Waterhen,Nizam,Nestor,Napier,Norman,Gascoyne,Barcoo,Lachlan,Hawkesbury,Murchison',
 'Achilles,Gambia,Black Prince,Bellona,Royalist,Kaniere,Rotoiti,Hautapu,Arahura,Matai,Maori,Tutanekai,Kahawai,Inverell,Stawell,Echuca,Tui,Kiwi,Moa,Arabis',
 'Jamuna,Kistna,Cauvery,Tir,Investigator,Clive,Lawrence,Pathan,Hindustan,Madras,Mysore,Nilgiri,Himalaya,Vindhya,Satpura,Aravalli,Chambal,Betwa,Tapti,Mahanadi',
 'Sittaung,Rangoon,Prome,Pyay,Magwe,Minbu,Thayet,Henzada,Danubyu,Myanaung,Kyaukse,Meiktila,Pakokku,Monywa,Katha,Bhamo,Myitkyina,Lashio,Kengtung,Moulmein',
 'Dagupan,Vigan,Laoag,Aparri,Tuguegarao,Baler,Daet,Naga,Legazpi,Sorsogon,Masbate,Roxas,Iloilo,Bacolod,Dumaguete,Tacloban,Ormoc,Surigao,Butuan,Zamboanga',
 'Soerabaja,Tjilatjap,Makassar,Ambon,Menado,Balikpapan,Tarakan,Pontianak,Palembang,Medan,Padang,Benkoelen,Semarang,Cheribon,Buitenzorg,Malang,Kediri,Madioen,Probolinggo,Besoeki',
 'Yamato,Musashi,Kongo,Hiei,Ise,Hyuga,Mutsu,Fuso,Yamashiro,Atago,Chokai,Maya,Nachi,Haguro,Ashigara,Aoba,Kinugasa,Furutaka,Yubari,Natori',
 'Chongqing,Nanjing,Wuhan,Jiujiang,Anqing,Wuhu,Zhenjiang,Yangzhou,Suzhou,Hangzhou,Ningbo,Wenzhou,Quanzhou,Zhangzhou,Shantou,Beihai,Qinzhou,Zhanjiang,Sanya,Haikou',
 'Prachuap,Hua Hin,Cha Am,Sichang,Samui,Phangan,Tao,Similan,Surin Islands,Lanta,Yao,Adang,Lipe,Racha,Chang,Kood,Mak,Samet,Lan,Khram',
 'Missouri,Iowa,Alabama,Indiana,Baltimore,Cleveland,Atlanta,Juneau,Denver,Columbia,Montpelier,Nashville,Phoenix,Honolulu,Brooklyn,Savannah,Quincy,Vincennes,Chicago,Salt Lake City',
 'Gloire,Marseillaise,Emile Bertin,Lamotte-Picquet,Primauguet,Duguay,Forbin,Fantasque,Terrible,Audacieux,Indomptable,Malin,Milan,Epervier,Vauquelin,Maille Breze,Cassard,Kersaint,Tartu,Chevalier Paul',
 'Suai,Same,Maliana,Liquica,Metinaro,Hera,Tibar,Atabae,Balibo,Laclubar,Turiscai,Alas,Soibada,Fatuberliu,Luro,Iliomar,Tutuala,Mehara,Laga,Baguia',
 'Kealakekua,Waialua,Kaneohe,Waianae,Haleiwa,Makapuu,Diamond Head,Koolau,Waipio,Nuuanu,Manoa,Palolo,Kalihi,Ewa,Lahaina,Wailuku,Hana,Kipahulu,Kaupo,Makena',
 'Nukuhetulu,Kolonga,Kolovai,Houma,Vaini,Lapaha,Mua,Talafoou,Niutoua,Haveluloto,Pea,Fatai,Masilamea,Fuaamotu,Hihifo,Falehau,Tuanuku,Leimatua,Holonga,Makave',
 'Faleolo,Mulifanua,Lotofaga,Lefaga,Siumu,Poutasi,Saleapaga,Lufilufi,Solosolo,Luatuanuu,Fagaloa,Uafato,Saoluafata,Matautu,Vailele,Vaitele,Faleasiu,Leulumoega,Nofoalii,Satapuala',
 'Arue,Mahina,Papenoo,Tiarei,Hitiaa,Taravao,Teahupoo,Vairao,Paea,Punaauia,Faaa,Pirae,Afareaitu,Haapiti,Papetoai,Maharepa,Fare,Fitii,Maeva,Uturoa',
 'Nasinu,Navua,Sigatoka,Nadi,Lautoka,Ba,Tavua,Rakiraki,Korovou,Nausori,Deuba,Pacific Harbour,Vatukoula,Momi,Natadola,Korolevu,Vuda,Saweni,Natovi,Nabouwalu',
 'Manukau,Tamaki,Orakei,Howick,Papakura,Pukekohe,Thames,Paeroa,Katikati,Tauranga,Maketu,Opotiki,Wairoa,Napier,Hastings,Porangahau,Masterton,Levin,Otaki,Paraparaumu',
 'Itoman,Chatan,Yomitan,Onna,Nago,Motobu,Kunigami,Ogimi,Higashi,Kin,Uruma,Katsuren,Yonabaru,Sashiki,Tamagusuku,Haebaru,Tomigusuku,Nishihara,Ginowan,Urasoe',
 'Majapahit,Tumapel,Singhasari,Kertanegara,Raden Wijaya,Jayanegara,Tribhuwana,Rajasanagara,Wikramawardhana,Suhita,Blambangan,Pasuruan,Probolinggo,Lumajang,Jember,Banyuwangi,Bondowoso,Situbondo,Mojokerto,Jombang',
 'Palembang,Jambi,Bengkulu,Lampung,Tulangbawang,Komering,Ogan,Lematang,Rawas,Rupit,Lakitan,Semangus,Pagaralam,Lahat,Baturaja,Martapura,Kayuagung,Sekayu,Betung,Pangkalan',
 'Muar,Batu Pahat,Pontian,Benut,Rengit,Senggarang,Parit Jawa,Sungai Mati,Lenga,Grisek,Panchor,Bukit Kepong,Pagoh,Jorak,Serom,Bakri,Sarang Buaya,Simpang Renggam,Layang,Kulai',
 'Mersing,Endau,Tenggaroh,Sedili,Jason Bay,Tanjung Resang,Pulau Sibu,Pulau Tinggi,Pulau Besar,Pulau Rawa,Pulau Aur,Pulau Pemanggil,Kukup,Pontian Kechil,Sungai Pulai,Tanjung Piai,Gelang Patah,Skudai,Senai,Kota Tinggi',
 'Lhokseumawe,Langsa,Idi,Peureulak,Bireuen,Sigli,Lamno,Calang,Meulaboh,Tapaktuan,Singkil,Subulussalam,Blangpidie,Kutacane,Takengon,Bener Meriah,Sabang,Lampuuk,Krueng Raya,Lhoknga',
 'Tutong,Seria,Kuala Belait,Muara,Jerudong,Sengkurong,Lumapas,Kilanas,Mentiri,Sungai Liang,Labi,Bukit Sawat,Melilas,Amo,Bokok,Batu Apoi,Bangar,Puni,Burong,Serasa',
 'Siasi,Pangutaran,Tapul,Lugus,Pata,Luuk,Parang,Maimbung,Talipao,Indanan,Omar,Panamao,Kalingalan,Banguingui,Tongkil,Hadji Panglima,Pandami,Marunggas,Teomabal,Manuk Mangkaw',
 'Kudarat,Pagalungan,Datu Paglas,Buluan,Mangudadatu,Columbio,Lutayan,Isulan,Bagumbayan,Esperanza,Kalamansig,Palimbang,Lebak,Kalanganan,Dulawan,Talayan,Guindulungan,Datu Anggal,Pandag,Sultan sa Barongis',
 'Jailolo,Sahu,Ibu,Loloda,Galela,Tobelo,Kao,Malifut,Wasile,Maba,Weda,Patani,Gebe,Bacan,Obi,Sanana,Mangole,Taliabu,Makian,Moti',
 'Soasio,Rum,Gurabati,Mareku,Tomalou,Gamtufkange,Akelamo,Kalaodi,Dowora,Tosa,Mafututu,Tongowai,Maitara,Mare,Tidore Utara,Payahe,Oba,Wayamiga,Akesahu,Gita',
 'Somba Opu,Barombong,Galesong,Takalar,Mangarabombang,Bontonompo,Bajeng,Pallangga,Sungguminasa,Limbung,Malakaji,Tompobulu,Bissappu,Bantaeng,Bulukumba,Kajang,Herlang,Sinjai,Tellulimpoe,Pattallassang',
 'Watampone,Bajoe,Palakka,Awangpone,Tellu Siattinge,Dua Boccoe,Cenrana,Ajangale,Ulaweng,Lappariaja,Lamuru,Bengo,Ponre,Libureng,Mare,Sibulue,Barebbo,Cina,Kahu,Salomekko',
 'Denpasar,Kuta,Nusa Dua,Jimbaran,Benoa,Sanur,Ubud,Gianyar,Klungkung,Bangli,Karangasem,Amlapura,Singaraja,Buleleng,Seririt,Negara,Gilimanuk,Tabanan,Kerambitan,Candidasa',
 'Pakuan,Galuh,Kawali,Pajajaran,Banten Girang,Pandeglang,Serang,Cilegon,Rangkasbitung,Malingping,Pelabuhanratu,Cisolok,Cibadak,Cibinong,Depok,Bogor,Puncak,Cipanas,Sumedang,Majalengka',
 'Kotagede,Plered,Kartasura,Pajang,Demak,Kudus,Jepara,Rembang,Lasem,Tuban,Pati,Blora,Grobogan,Salatiga,Boyolali,Klaten,Sleman,Bantul,Gunungkidul,Kulonprogo',
 'Angkor Thom,Angkor Wat,Ta Prohm,Banteay Srei,Preah Ko,Lolei,Bakheng,Pre Rup,East Mebon,West Baray,Neak Pean,Srah Srang,Phimeanakas,Baphuon,Terrace,Kbal Spean,Beng Mealea,Koh Ker,Sambor,Kampong Thom',
 'Vijaya,Kauthara,Panduranga,Amaravati,Indrapura,Simhapura,Virapura,Rajapura,Nha Trang,Phan Rang,Phan Thiet,Cam Ranh,Tuy Hoa,Quy Nhon,Hoi An,Tra Kieu,My Son,Dong Duong,Po Klong,Po Rome',
 'Bach Dang,Chi Lang,Dien Bien,Lam Son,Me Linh,Co Loa,Hoa Lu,Thang Long,Phu Xuan,Gia Dinh,Ha Tien,Rach Gia,Can Tho,My Tho,Ben Tre,Vinh Long,Soc Trang,Bac Lieu,Ca Mau,Con Son',
 'Lopburi,Suphanburi,Phetchaburi,Ratchaburi,Kanchanaburi,Nakhon Pathom,Samut Songkhram,Samut Sakhon,Chachoengsao,Prachinburi,Nakhon Nayok,Saraburi,Ang Thong,Sing Buri,Chai Nat,Uthai Thani,Nakhon Sawan,Kamphaeng Phet,Sukhothai,Phitsanulok',
 'Senkadagala,Dambadeniya,Yapahuwa,Kurunegala,Gampola,Kotte,Sitawaka,Ruhuna,Mahiyangana,Badulla,Bibile,Monaragala,Wellawaya,Buttala,Kataragama,Hambantota,Tangalle,Matara,Galle,Beruwala',
]

# Each class draws its own slice of the nation's names, so a battleship and a
# destroyer never sound alike, and nothing is ever borrowed from another fleet.
CLASS_ORDER = ['BB', 'CA', 'CL', 'DD', 'AP', 'AK']
CLASS_SCHEME = {
 'BB': "the realm's great names",
 'CA': 'its cities and provinces',
 'CL': 'its waters and lesser towns',
 'DD': 'its captains, peoples and places',
 'AP': 'its heights and landfalls',
 'AK': 'its harbours and trading posts',
}
def _roman(number):
    numerals = ((10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I'))
    text = ''
    for value, sign in numerals:
        while number >= value:
            text += sign; number -= value
    return text


# A reused name takes the next numeral, the way navies pass a name down to a
# successor. Enough of them that the smallest naming pool still clears 400.
SERIES = [''] + [f' {_roman(n)}' for n in range(2, 16)]


def national_roots(index):
    """Everything one nation can call a ship, in a stable order."""
    roots = nation(index)['ships']
    roots += EXTRA_ROOTS[index % len(EXTRA_ROOTS)].split(',')
    roots += FURTHER_ROOTS[index % len(FURTHER_ROOTS)].split(',')
    return list(dict.fromkeys(r.strip() for r in roots if r.strip()))


# What each nation calls each class of ship.
#
# There used to be one pool a nation drew from for everything, rotated by a
# class offset so that every class could reach every name. The offset only
# changed where a class started looking, which is how a destroyer came to
# be called Indiana and a battleship Petrel.
#
# Where a navy really had a convention it is followed: American states for
# battleships and cities for cruisers, Japanese provinces and mountains for
# the line and weather for destroyers, Dutch admirals for destroyers,
# British fighting words for the capital ships and classical names for the
# light cruisers. Where a name is a place and nothing more — which is most
# of the sector — the rule is the one small navies actually used: the realm
# and its rulers to the capital ships, the great provinces to the cruisers,
# the rivers and small towns to the destroyers, the rest to the auxiliaries.
CLASS_ROOTS = {
 0: {'BB': 'Warspite,Valiant,Barham,Rodney,Nelson,Hood,Howe,Anson,Renown,Repulse,Ark Royal,Illustrious,Indomitable',
     'CA': 'Exeter,Kent,Cornwall,Suffolk,Berwick,Devonshire,Frobisher,Hawkins',
     'CL': 'Ajax,Achilles,Neptune,Orion,Dauntless,Danae,Diomede,Emerald,Dragon,Enterprise',
     'DD': 'Defiant,Arrow,Tiger,Lion',
     'AP': 'Pioneer,Mercury', 'AK': 'Heron,Petrel'},
 1: {'BB': 'Australia,Anzac,Tobruk',
     'CA': 'Canberra,Shropshire,Melbourne,Brisbane',
     'CL': 'Sydney,Perth,Hobart,Adelaide,Newcastle',
     'DD': 'Arunta,Warramunga,Bataan,Vendetta,Voyager,Vampire,Stuart,Waterhen,Nizam,Nestor,Napier,Norman,Quiberon,Quickmatch',
     'AP': 'Swan,Geelong,Bunbury',
     'AK': 'Yarra,Parramatta,Derwent,Torrens,Diamantina,Gascoyne,Barcoo,Lachlan,Hawkesbury,Murchison,Darwin'},
 2: {'BB': 'Aotearoa,Black Prince,Royalist',
     'CA': 'Gambia,Bellona,Canterbury,Tasman',
     'CL': 'Leander,Achilles,Dunedin,Wellington',
     'DD': 'Tui,Kiwi,Moa,Kahu,Maori,Kahawai,Arabis,Inverell,Stawell,Echuca',
     'AP': 'Rakiura,Moana,Arahura,Matai,Tutanekai,Manawanui',
     'AK': 'Waikato,Otago,Taranaki,Taupo,Pukaki,Hawea,Kaniere,Rotoiti,Hautapu'},
 3: {'BB': 'Hindustan,Himalaya,Vindhya,Satpura,Aravalli',
     'CA': 'Bengal,Punjab,Rajputana,Deccan,Madras,Mysore',
     'CL': 'Malabar,Coromandel,Konkan,Assam,Travancore,Nilgiri',
     'DD': 'Indus,Ganges,Narmada,Godavari,Kaveri,Krishna,Sutlej,Jumna,Jamuna,Kistna,Cauvery,Chambal,Betwa,Tapti,Mahanadi',
     'AP': 'Clive,Lawrence,Investigator', 'AK': 'Chittagong,Cochin,Tir,Pathan'},
 4: {'BB': 'Mandalay,Bagan,Taungoo,Hanthawaddy,Shwebo',
     'CA': 'Rangoon,Pegu,Arakan,Tenasserim,Martaban,Mrauk U',
     'CL': 'Prome,Pyay,Bassein,Moulmein,Dawei,Myeik,Toungoo',
     'DD': 'Irrawaddy,Salween,Chindwin,Sittang,Sittaung,Thalwin,Inle,Danubyu,Myanaung',
     'AP': 'Magwe,Minbu,Thayet,Henzada,Kyaukse',
     'AK': 'Meiktila,Pakokku,Monywa,Katha,Bhamo,Myitkyina,Lashio,Kengtung'},
 5: {'BB': 'Luzon,Visayas,Mindanao,Rizal,Bonifacio,Mabini,Apolinario',
     'CA': 'Palawan,Cebu,Bohol,Leyte,Samar,Panay,Mayon',
     'CL': 'Bataan,Corregidor,Ilocos,Batangas,Zambales,Tarlac',
     'DD': 'Dagupan,Vigan,Laoag,Aparri,Tuguegarao,Baler,Daet,Naga,Legazpi,Sorsogon',
     'AP': 'Masbate,Roxas,Iloilo,Bacolod',
     'AK': 'Dumaguete,Tacloban,Ormoc,Surigao,Butuan,Zamboanga'},
 6: {'BB': 'De Zeven Provincien,Krakatau,Merapi',
     'CA': 'Java,Sumatra,Borneo,Bali',
     'CL': 'De Ruyter,Flores,Timor,Banda,Ternate',
     'DD': 'Kortenaer,Piet Hein,Evertsen,Van Ghent,Witte de With,Banckert,Isaac Sweers,Abraham Crijnssen',
     'AP': 'Soerabaja,Tjilatjap,Makassar,Ambon,Menado',
     'AK': 'Balikpapan,Tarakan,Pontianak,Palembang,Medan,Padang,Benkoelen,Semarang,Cheribon,Buitenzorg,Malang,Kediri,Madioen,Probolinggo,Besoeki'},
 7: {'BB': 'Yamato,Musashi,Nagato,Mutsu,Ise,Hyuga,Fuso,Yamashiro,Kongo,Hiei,Haruna,Kirishima,Akagi,Hiryu,Soryu,Shokaku,Zuikaku',
     'CA': 'Myoko,Nachi,Haguro,Ashigara,Takao,Atago,Chokai,Maya,Aoba,Kinugasa,Furutaka,Tone,Mikuma',
     'CL': 'Yubari,Natori',
     'DD': 'Shigure,Fubuki,Akizuki,Yukikaze',
     'AP': 'Chitose,Asahi', 'AK': 'Sakura,Hibiki'},
 8: {'BB': 'Zhongshan,Chongqing,Nanjing,Wuhan,Taiwan',
     'CA': 'Ninghai,Pinghai,Haiqi,Haichen,Guangzhou,Fuzhou',
     'CL': 'Yixian,Yongfeng,Haifeng,Xiamen,Keelung,Kinmen,Matsu',
     'DD': 'Minjiang,Yangtze,Pearl,Huangpu,Shantou,Jiujiang,Anqing,Wuhu,Zhenjiang',
     'AP': 'Yangzhou,Suzhou,Hangzhou,Ningbo,Wenzhou',
     'AK': 'Quanzhou,Zhangzhou,Beihai,Qinzhou,Zhanjiang,Sanya,Haikou'},
 9: {'BB': 'Chakri,Naresuan,Taksin,Ayutthaya,Sukhothai',
     'CA': 'Thonburi,Bangkok,Chao Phraya,Songkhla',
     'CL': 'Phuket,Pattani,Surin,Chumphon,Nakhon',
     'DD': 'Rayong,Trat,Chanthaburi,Krabi,Trang,Satun,Prachuap,Hua Hin,Cha Am',
     'AP': 'Sichang,Samui,Phangan,Tao,Similan',
     'AK': 'Surin Islands,Lanta,Yao,Adang,Lipe,Racha,Chang,Kood,Mak,Samet,Lan,Khram'},
 10: {'BB': 'Washington,Missouri,Iowa,Alabama,Indiana,Enterprise,Yorktown,Hornet,Saratoga,Lexington',
      'CA': 'Astoria,Portland,Northampton,New Orleans,Baltimore,Quincy,Vincennes,Chicago,Salt Lake City',
      'CL': 'Helena,Boise,Cleveland,Atlanta,Juneau,Denver,Columbia,Montpelier,Nashville,Phoenix,Honolulu,Brooklyn,Savannah',
      'DD': 'Fletcher,OBrien,Laffey,Johnston',
      'AP': 'McCawley,Elco', 'AK': 'Liberty,Curtiss'},
 11: {'BB': 'Richelieu,Dunkerque,Strasbourg,Bearn,Jeanne dArc',
      'CA': 'Algerie,Duquesne,Tourville,Suffren',
      'CL': 'La Galissonniere,Montcalm,Georges Leygues,Gloire,Marseillaise,Emile Bertin,Duguay-Trouin,Lamotte-Picquet,Primauguet,Duguay',
      'DD': 'Le Fantasque,Le Triomphant,Fantasque,Terrible,Audacieux,Indomptable,Malin,Milan,Epervier,Vauquelin,Maille Breze,Cassard,Kersaint,Tartu,Chevalier Paul,Forbin',
      'AP': 'Caledonie,Tahiti', 'AK': 'Surcouf,Alize'},
 12: {'BB': 'Lusitania,Afonso,Albuquerque,Vasco,Timor',
      'CA': 'Dili,Baucau,Lautem,Manatuto,Viqueque',
      'CL': 'Atauro,Lifau,Lorosae,Oecusse,Ermera',
      'DD': 'Aileu,Ainaro,Bobonaro,Covalima,Manufahi,Suai,Same,Maliana,Liquica',
      'AP': 'Metinaro,Hera,Tibar,Atabae,Balibo',
      'AK': 'Laclubar,Turiscai,Alas,Soibada,Fatuberliu,Luro,Iliomar,Tutuala,Mehara,Laga,Baguia'},
 13: {'BB': 'Kamehameha,Kalakaua,Liliuokalani,Mauna Kea,Mauna Loa',
      'CA': 'Oahu,Maui,Kauai,Molokai,Lanai',
      'CL': 'Hilo,Kohala,Kona,Waimea,Hanalei,Lehua',
      'DD': 'Waikiki,Kahala,Kaena,Puna,Kealakekua,Waialua,Kaneohe,Waianae,Haleiwa,Makapuu',
      'AP': 'Diamond Head,Koolau,Waipio,Nuuanu,Manoa',
      'AK': 'Palolo,Kalihi,Ewa,Lahaina,Wailuku,Hana,Kipahulu,Kaupo,Makena'},
 14: {'BB': 'Tupou,Taufaahau,Tongatapu,Fonua',
      'CA': 'Vavau,Haapai,Eua,Niuatoputapu,Niuafoou',
      'CL': 'Lifuka,Pangai,Neiafu,Moana,Kao,Tofua',
      'DD': 'Hunga,Nomuka,Foa,Uoleva,Tafahi,Nukuhetulu,Kolonga,Kolovai,Houma,Vaini',
      'AP': 'Lapaha,Mua,Talafoou,Niutoua,Haveluloto',
      'AK': 'Pea,Fatai,Masilamea,Fuaamotu,Hihifo,Falehau,Tuanuku,Leimatua,Holonga,Makave'},
 15: {'BB': 'Malietoa,Salamasina,Savaii,Upolu',
      'CA': 'Tutuila,Manono,Apolima,Aiga',
      'CL': 'Falealupo,Safotu,Salelologa,Asau,Palauli,Satupaitea',
      'DD': 'Vaiala,Matagi,Aleipata,Lalomanu,Fagaloa,Leulumoega,Lotofaga,Lefaga,Siumu,Poutasi',
      'AP': 'Faleolo,Mulifanua,Saleapaga,Lufilufi,Solosolo',
      'AK': 'Luatuanuu,Uafato,Saoluafata,Matautu,Vailele,Vaitele,Faleasiu,Nofoalii,Satapuala'},
 16: {'BB': 'Pomare,Tahiti,Moorea,Raiatea',
      'CA': 'Bora Bora,Huahine,Tahaa,Tuamotu',
      'CL': 'Maiao,Tetiaroa,Fakarava,Rangiroa,Tikehau,Manihi',
      'DD': 'Ahe,Makemo,Hao,Reao,Tatakoto,Hikueru,Arue,Mahina,Papenoo,Tiarei',
      'AP': 'Hitiaa,Taravao,Teahupoo,Vairao,Paea',
      'AK': 'Punaauia,Faaa,Pirae,Afareaitu,Haapiti,Papetoai,Maharepa,Fare,Fitii,Maeva,Uturoa'},
 17: {'BB': 'Cakobau,Viti Levu,Vanua Levu,Bau',
      'CA': 'Taveuni,Kadavu,Lau,Rotuma,Yasawa,Lomaiviti',
      'CL': 'Levuka,Nausori,Savusavu,Labasa,Rewa',
      'DD': 'Tailevu,Nadroga,Macuata,Cakaudrove,Beqa,Nasinu,Navua,Sigatoka,Nadi,Lautoka',
      'AP': 'Ba,Tavua,Rakiraki,Korovou,Deuba',
      'AK': 'Pacific Harbour,Vatukoula,Momi,Natadola,Korolevu,Vuda,Saweni,Natovi,Nabouwalu'},
 18: {'BB': 'Te Arawa,Tainui,Mataatua,Takitimu,Ranginui',
      'CA': 'Aotea,Tokomaru,Kurahaupo,Ngapuhi,Te Moana',
      'CL': 'Hokianga,Kaipara,Waitangi,Whangarei,Coromandel',
      'DD': 'Whakatane,Opotiki,Turanga,Whanganui,Kapiti,Manukau,Tamaki,Orakei,Howick,Papakura',
      'AP': 'Pukekohe,Thames,Paeroa,Katikati,Tauranga',
      'AK': 'Maketu,Wairoa,Napier,Hastings,Porangahau,Masterton,Levin,Otaki,Paraparaumu'},
 19: {'BB': 'Shuri,Okinawa,Naha,Nakijin',
      'CA': 'Miyako,Yaeyama,Amami,Kume,Ishigaki',
      'CL': 'Yonaguni,Kerama,Iriomote,Tarama,Irabu',
      'DD': 'Tokashiki,Zamami,Aguni,Taketomi,Kohama,Hateruma,Itoman,Chatan,Yomitan,Onna',
      'AP': 'Nago,Motobu,Kunigami,Ogimi,Higashi',
      'AK': 'Kin,Uruma,Katsuren,Yonabaru,Sashiki,Tamagusuku,Haebaru,Tomigusuku,Nishihara,Urasoe,Ginowan'},
 20: {'BB': 'Gajah Mada,Hayam Wuruk,Majapahit,Brawijaya,Kertanegara,Raden Wijaya',
      'CA': 'Singosari,Singhasari,Tumapel,Trowulan,Wilwatikta',
      'CL': 'Kediri,Daha,Janggala,Kahuripan,Jayanegara,Tribhuwana,Rajasanagara,Wikramawardhana,Suhita',
      'DD': 'Surya,Brantas,Panji,Kawi,Arjuna,Penanggungan,Tuban,Gresik,Lasem,Pati',
      'AP': 'Blambangan,Pasuruan,Probolinggo,Lumajang,Jember',
      'AK': 'Banyuwangi,Bondowoso,Situbondo,Mojokerto,Jombang'},
 21: {'BB': 'Sriwijaya,Suvarnadvipa,Sailendra,Dapunta,Balaputra,Dharmasetu',
      'CA': 'Jambi,Bangka,Belitung,Palembang,Kampar',
      'CL': 'Siak,Rupat,Karimun,Bengkulu,Lampung',
      'DD': 'Musi,Batanghari,Komering,Ogan,Lematang,Rawas,Rupit,Lakitan,Semangus,Tulangbawang',
      'AP': 'Kedukan,Talang,Minanga,Muara Takus,Karang Berahi',
      'AK': 'Pagaralam,Lahat,Baturaja,Martapura,Kayuagung,Sekayu,Betung,Pangkalan'},
 22: {'BB': 'Hang Tuah,Parameswara,Melaka,Laksamana,Bendahara',
      'CA': 'Hang Jebat,Tun Perak,Tun Kudu,Bintan,Riau',
      'CL': 'Hang Lekir,Hang Lekiu,Hang Kasturi,Johor,Muar',
      'DD': 'Upeh,Bertam,Kesang,Merlimau,Jasin,Batu Pahat,Pontian,Benut,Rengit,Senggarang',
      'AP': 'Parit Jawa,Sungai Mati,Lenga,Grisek,Panchor',
      'AK': 'Bukit Kepong,Pagoh,Jorak,Serom,Bakri,Sarang Buaya,Simpang Renggam,Layang,Kulai'},
 23: {'BB': 'Johor,Temasek,Batu Sawar,Kota Tinggi',
      'CA': 'Riau,Lingga,Bintan,Pahang,Terengganu',
      'CL': 'Muar,Batu Pahat,Pekan,Endau,Mersing',
      'DD': 'Tanjung,Pengerang,Sedili,Tebrau,Skudai,Pulai,Kukup,Tenggaroh,Jason Bay,Tanjung Resang',
      'AP': 'Pulau Sibu,Pulau Tinggi,Pulau Besar,Pulau Rawa,Pulau Aur',
      'AK': 'Pulau Pemanggil,Pontian Kechil,Sungai Pulai,Tanjung Piai,Gelang Patah,Senai'},
 24: {'BB': 'Iskandar Muda,Aceh,Samudera,Sultanah Safiatuddin,Keumalahayati',
      'CA': 'Pasai,Lamuri,Peureulak,Pidie',
      'CL': 'Sabang,Meulaboh,Lhokseumawe,Takengon,Langsa',
      'DD': 'Rencong,Gayo,Alas,Singkil,Simeulue,Weh,Breueh,Idi,Bireuen,Sigli',
      'AP': 'Lamno,Calang,Tapaktuan,Subulussalam',
      'AK': 'Blangpidie,Kutacane,Bener Meriah,Lampuuk,Krueng Raya,Lhoknga'},
 25: {'BB': 'Bolkiah,Brunei,Darussalam,Bandar',
      'CA': 'Muara,Temburong,Tutong,Belait',
      'CL': 'Seria,Labuan,Kampong Ayer,Berakas',
      'DD': 'Jerudong,Kiulap,Lumut,Panaga,Labi,Banggar,Anduki,Kuala Belait,Sengkurong,Lumapas',
      'AP': 'Kilanas,Mentiri,Sungai Liang,Bukit Sawat',
      'AK': 'Melilas,Amo,Bokok,Batu Apoi,Bangar,Puni,Burong,Serasa'},
 26: {'BB': 'Sulu,Jolo,Maimbung,Panglima',
      'CA': 'Tawi Tawi,Basilan,Simunul,Sibutu',
      'CL': 'Patikul,Balangingi,Tapul,Pata',
      'DD': 'Lugus,Siasi,Pandami,Luuk,Indanan,Pangutaran,Mapun,Bongao,Parang,Talipao',
      'AP': 'Omar,Panamao,Kalingalan,Banguingui',
      'AK': 'Tongkil,Hadji Panglima,Marunggas,Teomabal,Manuk Mangkaw'},
 27: {'BB': 'Kudarat,Maguindanao,Shariff Kabunsuan,Sultan Mastura',
      'CA': 'Cotabato,Buayan,Buluan,Illana',
      'CL': 'Pulangi,Tamontaka,Simuay,Taviran',
      'DD': 'Datu Piang,Parang,Barira,Buldon,Matanog,Datu Odin,Pagalungan,Talitay,Datu Paglas,Mangudadatu',
      'AP': 'Columbio,Lutayan,Isulan,Bagumbayan,Esperanza',
      'AK': 'Kalamansig,Palimbang,Lebak,Kalanganan,Dulawan,Talayan,Guindulungan,Datu Anggal,Pandag,Sultan sa Barongis'},
 28: {'BB': 'Baabullah,Ternate,Gamalama,Halmahera',
      'CA': 'Hiri,Moti,Makian,Bacan',
      'CL': 'Gane,Obi,Sula,Jailolo',
      'DD': 'Sahul,Gamkonora,Dukono,Tobelo,Galela,Kao,Wasile,Dodinga,Sanana,Sahu',
      'AP': 'Ibu,Loloda,Malifut,Maba',
      'AK': 'Weda,Patani,Gebe,Mangole,Taliabu'},
 29: {'BB': 'Nuku,Tidore,Sultan Saifuddin,Kie Matubu',
      'CA': 'Soasio,Seram,Mansur,Maitara',
      'CL': 'Mare,Patani,Weda,Maba',
      'DD': 'Gebe,Fitu,Tuguiha,Tosa,Gurabati,Tome Lou,Akeguraci,Dowora,Rum,Mareku',
      'AP': 'Tomalou,Gamtufkange,Akelamo,Kalaodi',
      'AK': 'Mafututu,Tongowai,Tidore Utara,Payahe,Oba,Wayamiga,Akesahu,Gita'},
 30: {'BB': 'Hasanuddin,Gowa,Somba Opu,Tumaparisi,Pattingalloang',
      'CA': 'Tallo,Makassar,Sulawesi,Selayar',
      'CL': 'Maros,Takalar,Bantaeng,Jeneponto,Bulukumba',
      'DD': 'Pinisi,Malino,Sinjai,Pangkep,Barru,Spermonde,Barombong,Galesong,Mangarabombang,Bontonompo',
      'AP': 'Bajeng,Pallangga,Sungguminasa,Limbung',
      'AK': 'Malakaji,Tompobulu,Bissappu,Kajang,Herlang,Tellulimpoe,Pattallassang'},
 31: {'BB': 'Arung Palakka,Bone,La Tenri,Watampone',
      'CA': 'Teluk Bone,Luwu,Wajo,Soppeng',
      'CL': 'Palopo,Parepare,Pinrang,Sidrap,Enrekang',
      'DD': 'Pallaka,Cenrana,Bajoe,Lamuru,Sengkang,Tempe,Sawitto,Palakka,Awangpone,Tellu Siattinge',
      'AP': 'Dua Boccoe,Ajangale,Ulaweng,Lappariaja',
      'AK': 'Bengo,Ponre,Libureng,Mare,Sibulue,Barebbo,Cina,Kahu,Salomekko'},
 32: {'BB': 'Bali,Agung,Besakih,Klungkung',
      'CA': 'Badung,Karangasem,Buleleng,Tabanan',
      'CL': 'Gianyar,Jembrana,Bangli,Denpasar',
      'DD': 'Barong,Batur,Ulun Danu,Menjangan,Serangan,Sanur,Ubud,Kuta,Jimbaran,Benoa',
      'AP': 'Nusa Penida,Nusa Lembongan,Ceningan,Nusa Dua',
      'AK': 'Amlapura,Singaraja,Seririt,Negara,Gilimanuk,Kerambitan,Candidasa'},
 33: {'BB': 'Siliwangi,Pajajaran,Sunda,Tarumanagara,Pakuan',
      'CA': 'Galuh,Parahyangan,Cirebon,Banten',
      'CL': 'Sumedang,Tasikmalaya,Garut,Ciamis,Kuningan',
      'DD': 'Citarum,Cisadane,Salak,Gede,Cianjur,Sukabumi,Kawali,Banten Girang,Pandeglang,Serang',
      'AP': 'Cilegon,Rangkasbitung,Malingping,Pelabuhanratu',
      'AK': 'Cisolok,Cibadak,Cibinong,Depok,Bogor,Puncak,Cipanas,Majalengka'},
 34: {'BB': 'Agung,Mataram,Senopati,Amangkurat,Kotagede',
      'CA': 'Surakarta,Yogyakarta,Kartasura,Pajang',
      'CL': 'Demak,Jepara,Kudus,Rembang,Prambanan',
      'DD': 'Merapi,Lawu,Menoreh,Progo,Plered,Imogiri,Wonogiri,Pacitan,Parangtritis,Lasem',
      'AP': 'Tuban,Pati,Blora,Grobogan',
      'AK': 'Salatiga,Boyolali,Klaten,Sleman,Bantul,Gunungkidul,Kulonprogo'},
 35: {'BB': 'Angkor,Jayavarman,Suryavarman,Indravarman,Yasovarman',
      'CA': 'Angkor Wat,Angkor Thom,Bayon,Preah Khan,Preah Vihear',
      'CL': 'Banteay,Banteay Srei,Ta Prohm,Bakong,Phimeanakas',
      'DD': 'Baray,Tonle Sap,Mekong,Phnom,Koh Kong,Jayatataka,Roluos,Koh Ker,Beng Mealea,Phnom Kulen',
      'AP': 'Preah Ko,Lolei,Bakheng,Pre Rup',
      'AK': 'East Mebon,West Baray,Neak Pean,Srah Srang,Baphuon,Terrace,Kbal Spean,Sambor,Kampong Thom'},
 36: {'BB': 'Vijaya,Indrapura,Simhapura,Virapura,Rajapura',
      'CA': 'Panduranga,Kauthara,Amaravati,Cham',
      'CL': 'Po Nagar,My Son,Tra Kieu,Dong Duong',
      'DD': 'Thi Nai,Truong Son,Phan Rang,Phan Ri,Binh Dinh,Quy Nhon,Cu Lao Cham,Phu Yen',
      'AP': 'Nha Trang,Phan Thiet,Cam Ranh',
      'AK': 'Tuy Hoa,Hoi An,Po Klong,Po Rome'},
 37: {'BB': 'Dai Viet,Tran Hung Dao,Ly Thai To,Le Loi,Quang Trung,Nguyen Trai',
      'CA': 'Bach Dang,Thang Long,Chi Lang,Dien Bien,Lam Son',
      'CL': 'Hue,Da Nang,Phu Xuan,Gia Dinh,Hoa Lu,Co Loa,Me Linh',
      'DD': 'Red River,Ha Long,Viet Hai,Van Don,Quang Ninh,Thanh Hoa,Nghe An,Quang Binh,Phu Quoc,Con Son',
      'AP': 'Ha Tien,Rach Gia,Can Tho,My Tho',
      'AK': 'Ben Tre,Vinh Long,Soc Trang,Bac Lieu,Ca Mau'},
 38: {'BB': 'Ayutthaya,Naresuan,Narai,Borommaracha,Trailok,Si Ayutthaya',
      'CA': 'Sukhothai,Phitsanulok,Lopburi,Suphanburi',
      'CL': 'Kamphaeng Phet,Nakhon Sawan,Phetchaburi,Ratchaburi',
      'DD': 'Pasak,Chao Phraya,Prasat,Prasat Thong,Ang Thong,Sing Buri,Saraburi,Nonthaburi,Kanchanaburi,Nakhon Pathom',
      'AP': 'Samut Songkhram,Samut Sakhon,Chachoengsao',
      'AK': 'Prachinburi,Nakhon Nayok,Chai Nat,Uthai Thani'},
 39: {'BB': 'Kandy,Senarath,Sri Vikrama,Vimaladharmasuriya,Rajasinha',
      'CA': 'Senkadagala,Anuradhapura,Kotte,Sitawaka,Ruhuna',
      'CL': 'Dumbara,Uva,Matale,Gampola,Kurunegala',
      'DD': 'Mahaweli,Kundasale,Hanguranketha,Badulla,Welimada,Monaragala,Nuwara Eliya,Dambadeniya,Yapahuwa,Mahiyangana',
      'AP': 'Trinco,Hambantota,Galle,Beruwala',
      'AK': 'Bibile,Wellawaya,Buttala,Kataragama,Tangalle,Matara'},
}


def class_names(index, kind):
    """The name bank for one nation and one class: its own first.

    A class that outlives its own bank falls back on the rest of the
    nation's names rather than running out, so the partition decides what
    a ship is *likely* to be called, not what is possible.
    """
    roots = national_roots(index)
    listed = CLASS_ROOTS.get(index % len(NATIONS), {}).get(kind, '')
    bank = [n.strip() for n in listed.split(',') if n.strip()]
    known = set(bank)
    return bank+[r for r in roots if r not in known]


def pick_name(index, kind, used):
    """Next free name for this class, falling back to numbered successors."""
    bank = class_names(index, kind)
    for suffix in SERIES:
        for name in bank:
            candidate = name+suffix
            if candidate not in used:
                return candidate
    return f'{nation(index)["ships"][0]} {len(used)+1}'


def ship_names(index):
    """Every name this nation can field, successors included."""
    roots = national_roots(index)
    return [name+suffix for suffix in SERIES for name in roots]
