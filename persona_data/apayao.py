"""The Apayao city-state (root: British). One jetty, one export.

Persona A, The Raider Coast-Watch    (+ Tausug, Burmese)      destroyers: beasts
Persona B, The Spice Jetty           (+ Ternate, Thai)        destroyers: spices
Persona C, The Penal Settlement      (+ Formosan, Caribbean)  destroyers: fish

British, Tausug, Burmese, Ternate (Maluku) and Thai officers come from
`officer_names`; their ship names are written below. Formosan and Caribbean
are new.
"""

CULTURES = {

 'british': {
  'officers': 'british',
  'BB':
    'Britannia Albion Victory Warspite Dreadnought Ben~Nevis Snowdon Trafalgar Agincourt Jutland '
    'Camelot Stonehenge Windsor',
  'CA':
    'London Edinburgh Cardiff Belfast Manchester Liverpool Birmingham Leeds York Bath Oxford '
    'Cambridge Durham Norwich Lincoln Exeter Canterbury Thames Severn Cornwall Yorkshire',
  'CL':
    'Nelson Drake Raleigh Cook Shakespeare Newton Darwin Churchill Wellington Marlborough Anson '
    'Collingwood Hawke Rodney Cunningham Jane~Austen Florence~Nightingale Boudicca Byron Milton',
  'harbours':
    'Portsmouth Plymouth Chatham Scapa~Flow Rosyth Falmouth Southampton Dover Greenwich Devonport '
    'Harwich Portland Bristol Hull',
  'themes': {
    'beasts': 'Lion Tiger Leopard Panther Lynx Unicorn Stag Wolf Boar Griffin Dragon Bulldog',
    'spices': 'Saffron Ginger Pepper Mace Nutmeg Cassia Cinnamon Clove Cardamom Turmeric',
    'fish': 'Pike Salmon Trout Sturgeon Herring Mackerel Cod Haddock Turbot Pilchard Sole Plaice',
  },
 },

 'tausug': {
  'officers': 'tausug',
  'BB':
    'Sulu Sultanate~of~Sulu Bud~Dajo Bud~Bagsak Bud~Tumatangis Tawi-Tawi Maimbung Bud~Talipao '
    'Bud~Langpas Tapul Sulu~Archipelago Basilan',
  'CA':
    'Jolo Patikul Indanan Parang Luuk Siasi Pata Kalingalan~Caluang Panamao Lugus Tongkil '
    'Pangutaran Banguingui Balimbing Languyan Tabawan Talipao Kapatagan',
  'CL':
    'Sharif~Abubakar Rajah~Baguinda Sultan~Azim-ud-Din Sultan~Jamalul~Kiram Hadji~Butu Datu~Kalbi '
    'Sultan~Badaruddin Panglima~Hassan Sultan~Mawallil~Wasit Princess~Tarhata~Kiram '
    'Sultan~Jamalul~Alam',
  'harbours':
    'Bongao Sitangkai Tandubas Simunul Lamitan Zamboanga Sandakan Lahad~Datu Semporna Tawau '
    'Cagayan~de~Sulu',
  'themes': {
    'beasts': 'Kuda Kabaw Buaya Pusa Kambing',
  },
 },

 'burmese': {
  'officers': 'burmese',
  'BB':
    'Burma Myanmar Pagan Konbaung Toungoo Hanthawaddy Mrauk-U Hkakabo~Razi Arakan Pyu Sri~Ksetra '
    'Tagaung',
  'CA':
    'Mandalay Pegu Prome Ava Sagaing Magwe Taunggyi Myitkyina Bhamo Lashio Irrawaddy Chindwin '
    'Salween Sittang Pakokku Meiktila Henzada Monywa',
  'CL':
    'Aung~San Maha~Bandula Shin~Arahan Shin~Saw~Pu Thakin~Kodaw~Hmaing U~Ottama Saya~San U~Thant '
    'U~Nu Ledi~Sayadaw Padethayaza',
  'harbours':
    'Rangoon Moulmein Bassein Akyab Mergui Tavoy Kyaukpyu Victoria~Point Sandoway Syriam',
  'themes': {
    'beasts': 'Kya Hsin Kywe Myin Chinthe Manokthiha',
  },
 },

 'ternate': {
  'officers': 'maluku',
  'BB':
    'Ternate Maluku Moluccas Gamalama Halmahera Jailolo Bacan Dukono Gamkonora Kie~Raha Makian '
    'Sultanate~of~Ternate',
  'CA':
    'Sofifi Tobelo Galela Morotai Weda Maba Kao Obi Sula Taliabu Mangole Ambon Seram Buru Kayoa '
    'Saparua',
  'CL':
    'Khairun Babullah Zainal~Abidin Pattimura Martha~Christina~Tiahahu Paulus~Tiahahu '
    'Anthony~Rhebok Latuharhary Leimena Mudaffar~Sjah',
  'harbours':
    'Dufa-Dufa Bastiong Sidangoli Labuha Sanana Namlea Banda~Neira Tual Dobo Saumlaki',
  'themes': {
    'spices': 'Cengkih Pala Fuli Lada Kayu~Manis Jahe',
  },
 },

 'thai': {
  'officers': 'thai',
  'BB':
    'Siam Thailand Ayutthaya Sukhothai Rattanakosin Chakri Doi~Inthanon Lanna Dvaravati Phimai '
    'Phanom~Rung Thonburi',
  'CA':
    'Bangkok Chiang~Mai Phitsanulok Lopburi Nakhon~Ratchasima Khon~Kaen Udon~Thani '
    'Nakhon~Si~Thammarat Phuket Songkhla Chiang~Rai Lampang Kanchanaburi Surat~Thani '
    'Chao~Phraya Mekong Hat~Yai',
  'CL':
    'Sunthorn~Phu Suriyothai Thao~Suranari Phraya~Phahon Pridi~Banomyong Anuman~Rajadhon '
    'Damrong~Rajanubhab Prince~Chumphon Phra~Pinklao Kukrit~Pramoj Si~Burapha',
  'harbours':
    'Sattahip Laem~Chabang Pattani Trat Ranong Satun Krabi Pak~Nam Samut~Prakan Chanthaburi Rayong',
  'themes': {
    'spices': 'Phrik Khing Kha Yira Kanphlu Chan~Thet Krawan Phrik~Thai',
  },
 },

 'formosan': {
  'given_m':
    'Mona Temu Walis Nawi Pawan Tado Pihu Bakan Mayaw Kacaw Lafin Sera Dongi Aki Baki Umin Behuy '
    'Iwan Watan Biho Tali Ado Pasuya Kolas Lekal Alang Icyang Kimi Yosi Hola',
  'given_f':
    'Panay Yawi Biyang Sayun Ciwas Awi Ukan Lisin Dowa Omi Tuni Ciwidian',
  'short_m': 'Mona Temu Walis Nawi Tado Pihu Aki Baki Umin Ado Tali Iwan',
  'short_f': 'Panay Yawi Awi Ukan Omi Tuni',
  'surnames':
    'Atayal Amis Paiwan Bunun Puyuma Rukai Tsou Saisiyat Tao Kavalan Truku Sakizaya Seediq Siraya '
    'Pazeh Thao Hoanya Ketagalan Taokas Babuza Papora Basay Kulon Maolin Taimali Sinvaudjan '
    'Kulalao Tamalakaw Madawdaw Nataoran Kiwit Cirakayan Pasikau Fata~an Tafalong Tapang '
    'Kakacawan Mukumuku Rikavung Kasavakan Katratripul Dakubai Kanakanavu Saaroa Hlaalua Wushe '
    'Mahuy Tjaljamaw Pulima Rudao Parod Yotaka Nokan Ahronglong Isqaqavut Masou Takasago Puli '
    'Sapo Tungku Lalauya Takituduh Kalimuan',
  'BB':
    'Taiwan Formosa Yushan Xueshan Taroko Alishan Dabajian Siraya Kavalan Ketagalan Wushe Beinan',
  'CA':
    'Hualien Taitung Pingtung Nantou Chiayi Tainan Kaohsiung Taichung Yilan Miaoli Hsinchu '
    'Taoyuan Changhua Yunlin Lanyu Tamsui Zhuoshui Lanyang Kenting',
  'CL':
    'Mona~Rudao Tado~Mona Pihu~Walis Temi~Walis Pasuya~Mao Sakinu~Ahronglong Walis~Nokan '
    'Icyang~Parod Kolas~Yotaka Mayaw~Biho',
  'harbours':
    'Keelung Suao Chenggong Wushi Anping Budai Fugang Magong Linyuan Dapeng',
  'themes': {
    'fish': 'Arayo Rayon',
  },
 },

 'caribbean': {
  'given_m':
    'Winston Clive Desmond Garfield Everton Courtney Delroy Lennox Rohan Trevor Vivian Errol Hubert '
    'Wesley Cuthbert Lloyd Linton Nigel Cecil Roy Neville Orlando Carlton Leroy Dwight Kenroy '
    'Marlon Basil Calvin Elvis Hamilton Ivan Keith Lester Mervyn Oswald Rudolph Seymour',
  'given_f':
    'Marcia Beverley Pearline Cherry Hyacinth Merle Yvonne Sonia Winsome Gloria Dorcas Lorna Enid '
    'Esmie Joycelyn Marva Paulette Verona',
  'short_m': 'Roy Lloyd Clive Cecil Errol Linton Wes Del Rudy Neil Ray Lee',
  'short_f': 'Merle Enid Pearl Dee Joy Lola Lorna',
  'surnames':
    'Williams Brown Campbell Clarke Henry Thomas Edwards Marshall Bailey Gordon Walker Grant '
    'Barrow Alleyne Brathwaite Greaves Haynes Forde Blackman Gittens Cumberbatch Layne Skeete '
    'Springer Weekes Worrell Walcott Headley Richards Roberts Francis Phillips Lewis Samuels '
    'Charles Joseph Daniel Baptiste Alexander Benjamin Mitchell Simmons Rawlins Hinds Hunte '
    'Inniss Jordan Knight Lashley Nurse Pilgrim Proverbs Straker Trotman Yearwood Austin Bynoe '
    'Griffith Peters Rollins Sealy Thompson Warner Wiltshire',
  'BB':
    'Caribbean Antilles Jamaica Barbados Trinidad Blue~Mountain Pitons Soufriere Port~Royal '
    'Brimstone~Hill Saintes Windward~Islands',
  'CA':
    'Kingston Bridgetown Castries Roseau Basseterre Montego~Bay Spanish~Town Mandeville '
    'Scarborough Tobago Antigua Grenada Dominica Nevis Montserrat Anguilla Tortola Port~of~Spain '
    'Nassau',
  'CL':
    'Marcus~Garvey Bob~Marley Norman~Manley Alexander~Bustamante Nanny~of~the~Maroons '
    'Mary~Seacole Paul~Bogle Errol~Barrow Eric~Williams Derek~Walcott Garry~Sobers Frank~Worrell '
    'Learie~Constantine Louise~Bennett',
  'harbours':
    'Port~Antonio Ocho~Rios Carlisle~Bay Point~Lisas Port~Maria Old~Harbour Black~River '
    'Speightstown Oistins Gros~Islet',
  'themes': {
    'fish': 'Dolphin Kingfish Snapper Grouper Barracuda Bonito Tarpon Flying~Fish Wahoo Marlin '
            'Parrotfish',
  },
 },
}

PERSONAS = {

 'apayao_a': {
  'power': 'Apayao',
  'title': 'Apayao A, The Raider Coast-Watch',
  'leader': 'Governor Hugh Panglima',
  'root': 'british',
  'extras': ['tausug', 'burmese'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Hassanel Jamalton Amirley Saidrick Kiramton Rashwell Aunglan Kyawley Maungel Tunwell '
    'Thanford Zawrick Myinton Winley Hamidson Aungford Kyawdon Tunley Maungton Saidwell',
  'fused_given_f':
    'Thidalyn Hlaline Aliceaye Suhella Nurmary Tarhaline Nandalyn Hajarell',
  'fused_surnames':
    'Hassanby Jamalson Kiramby Maungley Aungford Saidham Thanwick Zawfield Kyawton Tunwell '
    'Datuworth Sulustone',
  'fused_left':
    'Hassan Jamal Kiram Said Maung Aung Tun Than Zaw Win Kyaw Htay Myint Soe Butu Datu Sulu Jolo '
    'Amir',
  'fused_right': 'ton ley ford wick by field worth stone well son ham',
  'fused_given_left': 'Hass Jam Kir Said Amir Aung Kyaw Tun Zaw Win Hug Alan Ron Than',
  'fused_given_right': 'el ton ley rick an in ford',
 },

 'apayao_b': {
  'power': 'Apayao',
  'title': 'Apayao B, The Spice Jetty',
  'leader': 'Governor Alan Nuku-Somchai',
  'root': 'british',
  'extras': ['ternate', 'thai'],
  'dd_theme': 'spices',
  'fused_given_m':
    'Somwell Chaiton Narongby Surinton Kasemley Boonford Zainwell Khairon Babulton Usmanley '
    'Yusufel Prasley Wichton Somerik Chaiwell Ananton Boonley Narongel Surinley Kasemton',
  'fused_given_f':
    'Maleeann Ploylyn Siriann Daoella Areelyn Sitiann Nokella Hawalyn Aminalyn Sriella',
  'fused_surnames':
    'Chaiton Boonley Wongford Sakwick Kasemby Ananfield Narongton Surinworth Gamaley Babulton '
    'Usmanby Zainwell',
  'fused_left':
    'Chai Boon Wong Sak Kasem Anan Narong Surin Gama Babul Usman Zain Khair Sidang Kayoa Dufa '
    'Siam Pala',
  'fused_right': 'ton ley ford wick by field worth stone well son ham',
  'fused_given_left': 'Som Chai Boon Surin Kasem Anan Zain Khair Usman Yusuf Alan Ron Hugh Nok',
  'fused_given_right': 'el ton ley rick an in ford wick',
 },

 'apayao_c': {
  'power': 'Apayao',
  'title': 'Apayao C, The Penal Settlement',
  'leader': 'Governor Ronald "Digger" Pan',
  'root': 'british',
  'extras': ['formosan', 'caribbean'],
  'dd_theme': 'fish',
  'fused_given_m':
    'Walisby Mayawton Pihuley Temuel Lafinton Kacawley Monaford Walisel Clivewis Errolan Lennoxan '
    'Trevonel Desmon Garfel Rohanel Wesley Carlton Mayawel Lafinley Kacawton',
  'fused_given_f':
    'Panayella Yawilyn Biyanne Sayunell Ciwasia Awilyn Marcialyn Merlette Beverlyn Gloriay',
  'fused_surnames':
    'Walison Nawiton Pihuley Monaford Temuby Bakanwell Tadoby Nokanley Alleyton Laynefield '
    'Skeetwick Springley',
  'fused_left':
    'Walis Nawi Pihu Mona Temu Bakan Tado Nokan Alley Layne Skeet Spring Week Hind Cumber Forde '
    'Greav',
  'fused_right': 'ton ley ford by field well son wick',
  'fused_given_left': 'Walis Mayaw Pihu Temu Lafin Kacaw Mona Clive Errol Trev Wes Carl Des Rohan',
  'fused_given_right': 'el ton ley an by ford',
 },
}
