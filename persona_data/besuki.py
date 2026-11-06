"""Besuki (root: Dutch). The smallest power: a Dutch-forms residency on one jetty.

Persona A, The Clove-and-Frangipani Station  (+ Tidore, Tahitian)   birds
Persona B, The Reef Station                  (+ Gowa, Torres Strait) winds
Persona C, The Boat-Builders' Station        (+ Sundanese, Chamorro) coins

The Dutch bank lives in banyumas.py; it already offers winds, coins and birds.
Tidore, Gowa and Sundanese officers come from `officer_names`.
"""

CULTURES = {

 'tidore': {
  'officers': 'maluku',
  'BB':
    'Tidore Kie~Raha Kie~Matubu Gamalama Jailolo Moti Makian Kadato~Kie Banau Tahula Kolano Foramadiahi',
  'CA':
    'Soasio Sofifi Ternate Halmahera Morotai Bacan Kayoa Mareku Weda Maba Tobelo Galela Loloda Obi '
    'Sula Taliabu',
  'CL':
    'Nuku Baabullah Khairun Boki~Nukila Jamaluddin Saifuddin Iskandar~Djabir Kaicil~Paparangan '
    'Mandarsyah Hamzah Zainal~Abidin',
  'harbours':
    'Labuha Dodinga Buli Daruba Bastiong Bobong Sanana Kao Subaim Wasile Falabisahaya',
  'themes': {
    'birds': 'Cenderawasih Nuri Kakatua Elang Rajawali Merpati Kasuari Maleo',
  },
 },

 'tahitian': {
  'officers': 'tahitian',
  'BB':
    'Tahiti~Nui Orohena Aorai Taaroa Oro Pomare Taputapuatea Mahaiatea Arahurahu Havaiki Temehani '
    'Tahiti~Iti',
  'CA':
    'Raiatea Tahaa Huahine Moorea Bora~Bora Maupiti Tetiaroa Rangiroa Tikehau Fakarava Tubuai Rurutu '
    'Rimatara Raivavae Makatea Mataiea Punaauia Faaa Paea Papara Taravao',
  'CL':
    'Pomare~II Pomare~IV Tupaia Omai Pouvanaa Teuira~Henry Marau Tati~Salmon Hitoti Tamatoa '
    'Teriitaria Vairaumati',
  'harbours':
    'Papeete Matavai Uturoa Fare Vaitape Afareaitu Papenoo Avatoru Rotoava Mataura Moerai',
  'themes': {
    'birds': 'Manu Torea Ruro',
  },
 },

 'gowa': {
  'officers': 'bugis',
  'BB':
    'Gowa Tallo Somba~Opu Lompobattang Bawakaraeng Balla~Lompoa Tamalate Bungaya '
    'Tumapakrisika~Kallonna Makassar Kale~Gowa Benteng~Somba~Opu',
  'CA':
    'Bantaeng Jeneponto Takalar Maros Pangkep Sinjai Bulukumba Selayar Barru Pinrang Wajo Luwu '
    'Sungguminasa Malino Enrekang Toraja',
  'CL':
    'Hasanuddin Alauddin Pattingalloang Galesong Syekh~Yusuf Tunipalangga Matoaya Tunijallo '
    'Karaeng~Bontomarannu Abdul~Jalil',
  'harbours':
    'Paotere Parepare Bira Garongkong Palopo Bajoe Siwa Majene Pangkajene Tanjung~Bira',
  'themes': {
    'winds': 'Angin Bayu Taufan Badai Barat Timur',
  },
 },

 'torres_strait': {
  'given_m':
    'Eddie Koiki Getano George Dennis Ephraim Reuben Ben Joseph Paul Fred Pedro Tom Mark Ronnie Ned '
    'Frank Peter Daniel Gabriel Thomas Michael Stanley Willie Henry Luke Jim Sam Walter Albert Segar '
    'Alick David',
  'given_f':
    'Bonita Ethel Margaret Nancy Rose Maria Mary Anna Ruth Sarah Dolly Martha Lena Elizabeth',
  'short_m': 'Ned Ben Fred Tom Sam Jim Eddie Koiki Walt',
  'short_f': 'Dolly Rose Mary Anna Ruth Lena Nancy',
  'surnames':
    'Mabo Passi Sambo Pitt Nona Mosby Mooka Elisala Kris Mills Ah~Mat Fauid Warusam Gela Pearson Mau '
    'Namok Nawia Majid Newie Tamwoy Tabuai Akiba Akee Aniba Bani Barsa Billy Bon Bero Dorante Elu '
    'Eseli Garnier Getano Idagi Kaddy Kabai Lui Mamoose Maza Mye Nai Nakata Ponga Sailor Salee Seden '
    'Stephen Tapim Tomu Tuiba Waia Wailu Waiyoth Warria Wasaga Whap Yorkston Lowah Dau Dewis Kebisu '
    'Gebadi Ketchell Bowie Tipoti Day Rice',
  'BB':
    'Zenadth~Kes Waiben Kaurareg Meriam Maluilgal Kulkalgal Gudamalulgal Kala~Lagaw~Ya Mer '
    'Mer~Gedkem~Le Torres~Strait Bunda',
  'CA':
    'Boigu Dauan Saibai Badu Mua Iama Masig Poruma Warraber Erub Ugar Mabuiag Yam Murray Dungeness '
    'Mawai',
  'CL':
    'Eddie~Mabo Getano~Lui Bonita~Mabo Sam~Passi David~Passi George~Mye Ephraim~Bani Dennis~Nona '
    'Segar~Passi Alick~Tipoti',
  'harbours':
    'Port~Kennedy Thursday~Island Horn~Island Hammond~Island Goode~Island Seisia Bamaga Kubin '
    'Ngurupai Wasaga~Bay',
  'themes': {
    'winds': 'Sager Naigai Kuki',
  },
 },

 'sundanese': {
  'officers': 'sundanese',
  'BB':
    'Pajajaran Tarumanagara Galuh Kawali Salakanagara Gunung~Padang Galunggung Tangkuban~Parahu '
    'Pangrango Ciremai Papandayan Cikuray',
  'CA':
    'Bandung Bogor Cirebon Sukabumi Cianjur Garut Tasikmalaya Ciamis Kuningan Majalengka Sumedang '
    'Subang Purwakarta Karawang Indramayu Pandeglang Cimahi Pangandaran Citarum Cisadane Ciliwung',
  'CL':
    'Siliwangi Purnawarman Dewi~Sartika Otto~Iskandar~Dinata Ajip~Rosidi Hasan~Mustapa Tarusbawa '
    'Surawisesa Wangsakerta Rangga~Gempol Mohammad~Toha Kian~Santang',
  'harbours':
    'Banten Merak Sunda~Kelapa Anyer Pelabuhan~Ratu Cilegon Karangantu Muara~Angke Eretan Karangsong '
    'Labuan Ciwandan',
  'themes': {
    'coins': 'Uang Kepeng Gobang Benggol Picis Ringgit Perak Sen',
  },
 },

 'chamorro': {
  'given_m':
    'Antonio Jose Juan Francisco Manuel Pedro Vicente Jesus Joaquin Ramon Carlos Felix Tomas Ignacio '
    'Luis Gregorio Agapito Eduardo Ricardo Rafael Roberto Edward Frank Joseph Paul Peter Ben Henry '
    'Ron Joe Gerald Larry Angel Dennis Ambrosio',
  'given_f':
    'Maria Rosa Ana Josefina Dolores Carmen Elena Margarita Concepcion Isabel Lourdes Lucia Teresita '
    'Rita Cecilia',
  'short_m': 'Joe Ben Ron Pete Tony Ray Gil Frank Tom',
  'short_f': 'Rosa Ana Rita Lola Mari Lucy',
  'surnames':
    'Taitano Cruz Perez Guerrero Santos Blas Quitugua Camacho Aguon Cepeda Cabrera Calvo Torres '
    'Flores Leon~Guerrero Taimanglo Pangelinan Muna Sablan Tenorio Concepcion Mendiola Rosario '
    'San~Nicolas Babauta Limtiaco Manibusan Duenas Lujan Castro Reyes Diaz Gogue Benavente Tedtaotao '
    'Untalan Tajalle Salas Franquez Artero Atoigue Unpingco Borja Manglona Meno Baza Charfauros '
    'Sanchez Ada Bamba Barcinas Pablo Quinata Terlaje Aflague Atalig Iriarte Rivera Salaverria '
    'Tudela Ulloa Won~Pat',
  'BB':
    'Guahan Marianas Lamlam Tapochau Alutom Santa~Rosa Jumullong~Manglo Ladrones Orote Fena '
    'Ritidian Tenjo',
  'CA':
    'Hagatna Tamuning Dededo Yigo Barrigada Mangilao Chalan~Pago Santa~Rita Agat Umatac Merizo '
    'Inarajan Talofofo Yona Piti Sinajana Asan Tinian Rota Saipan Pagan Aguijan Anatahan Sarigan '
    'Alamagan',
  'CL':
    'Quipuha Hurao Matapang Gadao Taga Agueda~Johnston Antonio~Won~Pat Ricardo~Bordallo '
    'Carlos~Camacho Joseph~Flores Pale~Duenas',
  'harbours':
    'Apra Tanapag Garapan Songsong Tumon Achugao Sunharon Cetti~Bay Cocos~Lagoon Pago~Bay',
  'themes': {
    'coins': 'Salape',
  },
 },
}

PERSONAS = {

 'besuki_a': {
  'power': 'Besuki',
  'title': 'Besuki A, The Clove-and-Frangipani Station',
  'leader': 'Resident Hendrik Nuku',
  'root': 'dutch',
  'extras': ['tidore', 'tahitian'],
  'dd_theme': 'birds',
  'fused_given_m':
    'Piettane Joostnuku Dirkmanu Kareloro Teunsaif Janzain Wimteva Gerritoa Evertane Bramnuku '
    'Floristoa Joosthiro Karelmai Teunmanu Gerrimai Sandermai Hamzajan Zainjoost Nukujoost Jamaljan '
    'Tanejoost Tevajan',
  'fused_given_f':
    'Annahina Mariavai Saskivai Maritiare Hinamarie Vaianna Lysatiare Nurhina',
  'fused_surnames':
    'Van~Nuku Van~Tidore Van~Manu Ter~Hina Van~Soasio Van~Gamalama Nukuveld Tidoredorp Sofifihoek '
    'Tiarehof Matavaidijk Pomarehof Kayoabroek Makianstein',
  'fused_left':
    'Nuku Moti Makian Gama Soasio Sofifi Kayoa Weda Maba Pomare Tiare Matavai Hina Tane Oro Manu '
    'Tahaa Vai Teva Taaroa',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Piet Joost Dirk Karel Teun Jan Wim Gerrit Evert Bram Floris Hein Cees Rik Sander',
  'fused_given_right': 'nuku saif zain manu hiro teva toa mai',
 },

 'besuki_b': {
  'power': 'Besuki',
  'title': 'Besuki B, The Reef Station',
  'leader': 'Resident Pieter Daeng Mabo',
  'root': 'dutch',
  'extras': ['gowa', 'torres_strait'],
  'dd_theme': 'winds',
  'fused_given_m':
    'Pietalau Joostned Dirkeddie Karelned Teunkoiki Janalick Wimsegar Gerrited Evertalau Bramkoiki '
    'Pieterned Hasanjan Alauwim Basojoost Syamdirk Mallowim Daengjan Daengwim Nedpiet Eddiejan '
    'Segarpiet Dennisjan',
  'fused_given_f':
    'Marisiti Sitianne Saskisiti Bonimarie Annanona Nonaanne Sitimarie Lysasiti',
  'fused_surnames':
    'Van~Mabo Van~Passi Van~Bira Ter~Gowa Van~Tallo Passihof Mabodijk Bontohof Gowadorp Talloveld '
    'Samalonadijk Paoterekamp Kaurareghof Masigstein',
  'fused_left':
    'Mabo Passi Gowa Tallo Bira Lompo Samalona Paotere Mer Masig Erub Badu Saibai Boigu Waiben '
    'Kaurar Bantaeng Maros Selayar Takalar',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Piet Joost Dirk Karel Teun Jan Wim Gerrit Evert Bram Hein Cees Rik',
  'fused_given_right': 'ned alick eddie koiki segar daeng alau hasan',
 },

 'besuki_c': {
  'power': 'Besuki',
  'title': "Besuki C, The Boat-Builders' Station",
  'leader': 'Resident Joost Cakra-Taitano',
  'root': 'dutch',
  'extras': ['sundanese', 'chamorro'],
  'dd_theme': 'coins',
  'fused_given_m':
    'Joostade Pietujang Dirkasep Karelade Teunagus Janujang Wimasep Gerritade Evertdede Bramagus '
    'Cakrajan Agusjoost Asepwim Ujangjan Tomasjan Pedrojan Tomaspiet Teunpedro Joostdede Dadangjan '
    'Pietasep Karelagus',
  'fused_given_f':
    'Annaratna Marisari Saskidewi Rosadewi Dewimarie Sarirosa Ratnaanna Lysadewi',
  'fused_surnames':
    'Van~Tarum Van~Galuh Van~Cikuray Ter~Apra Van~Guahan Cakrahof Taitandijk Lamlamdijk Cianjurhof '
    'Galunghof Quipuveld Tumonstein Bandungdorp',
  'fused_left':
    'Cakra Tarum Galuh Galung Cikur Salak Papan Ciremai Bandung Bogor Garut Sumedang Guahan Lamlam '
    'Apra Tumon Quipu Hurao Latte Taitan',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Piet Joost Dirk Karel Teun Jan Wim Gerrit Evert Bram Hein Cees Rik',
  'fused_given_right': 'asep ujang agus dede ade tomas pedro',
 },
}
