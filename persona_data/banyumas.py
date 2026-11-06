"""The Banyumas Republic (root: Dutch). Belitung, a home island.

Persona A, The Guild-and-Stone Republic   (+ Srivijaya, Micronesian)
Persona B, The Elders' Assembly           (+ Ainu, Tongan)
Persona C, The Highland Republic          (+ Cham, Melanesian)

Dutch is also the root of Besuki, so it is defined here once.
Dutch, Tongan and Cham officers come from `officer_names`; their ship names
are written below.
"""

CULTURES = {

 'dutch': {
  'officers': 'dutch',
  'BB':
    'Nederland Oranje Nassau Zeven~Provincien Eendracht Hollandia Batavier Gouden~Leeuw Texel '
    'Doggersbank Solebay Vrijheid',
  'CA':
    'Amsterdam Rotterdam Utrecht Haarlem Leiden Delft Groningen Middelburg Dordrecht Nijmegen Arnhem '
    'Zwolle Maastricht Breda Zeeland Friesland Gelderland Drenthe Limburg Brabant',
  'CL':
    'De~Ruyter Tromp Piet~Hein Witte~de~With Evertsen Banckert Van~Galen Rembrandt Vermeer Erasmus '
    'Spinoza Huygens Grotius Van~Leeuwenhoek Willem~Barentsz Abel~Tasman Jan~Coen Cornelis~Houtman',
  'harbours':
    'Harlingen Den~Oever Terneuzen IJmuiden Scheveningen Zierikzee Veere Enkhuizen Hoorn Medemblik '
    'Kampen Delfzijl Vlissingen Den~Helder',
  'themes': {
    'winds': 'Wind Storm Orkaan Bries Passaat Tyfoon Windstoot Noordenwind Zuidenwind Westenwind '
             'Oostenwind Zeewind',
    'coins': 'Gulden Dukaat Stuiver Daalder Dubbeltje Kwartje Rijksdaalder Florijn Duit Reaal',
    'birds': 'Havik Sperwer Valk Arend Buizerd Torenvalk Kiekendief Gier Reiger Zwaluw Stern Meeuw',
  },
 },

 'srivijaya': {
  'given_m':
    'Ahmad Hasan Rahman Zainal Yusuf Ibrahim Ismail Amir Hamid Syarif Umar Rustam Taher Mansur Gani '
    'Anwar Daud Rizal Syahrul Ridwan Yahya Basri Faisal Hendra Irwan Joni Kamal Lukman Mahyuddin '
    'Nazar Rusli Sofyan Tarmizi Zulkifli',
  'given_f':
    'Siti Aminah Fatimah Halimah Khadijah Nurhayati Rahmah Salma Zainab Aisyah Mariam Rukiah Hayati',
  'short_m': 'Ali Amir Gani Hamid Umar Daud Anwar Ridwan Basri Rusli',
  'short_f': 'Siti Nur Ani Ida Ina',
  'surnames':
    'Lubis Nasution Harahap Siregar Pane Hasibuan Rangkuti Tanjung Piliang Chaniago Sikumbang Koto '
    'Melayu Jambak Pohan Daulay Matondang Batubara Dalimunthe Parinduri Pulungan Hutasuhut Damanik '
    'Sinaga Purba Saragih Tarigan Ginting Sitepu Surbakti Sihombing Manurung Panjaitan Simanjuntak '
    'Sitorus Tampubolon Marpaung Napitupulu Pasaribu Hutagalung Situmorang Silalahi Siahaan Gultom '
    'Hutabarat Lumbantoruan Nainggolan Sirait Simbolon Sembiring Perangin Barus Bangun Meliala '
    'Ketaren Sebayang Tambunan Aritonang Hutapea Sihite Munthe Girsang',
  'BB':
    'Sriwijaya Suvarnadvipa Sailendra Bukit~Siguntang Kedukan~Bukit Talang~Tuwo Muaro~Jambi '
    'Muara~Takus Telaga~Batu Karang~Berahi Kota~Kapur Malayu',
  'CA':
    'Palembang Jambi Bengkulu Lampung Bangka Kampar Siak Batanghari Musi Ogan Komering Lematang '
    'Rawas Padang Medan Lahat Pagaralam Pangkalpinang',
  'CL':
    'Balaputradewa Dapunta~Hyang Dharmakirti Yijing Atisha Mahmud~Badaruddin Imam~Bonjol '
    'Sisingamangaraja Hamka Hatta Sjahrir Tan~Malaka Raja~Ali~Haji',
  'harbours':
    'Muntok Dumai Bengkalis Kuala~Tungkal Sungsang Belawan Panjang Telukbetung Bagansiapiapi '
    'Tanjung~Pinang Sekupang Kijang',
  'themes': {
    'coins': 'Dinar Dirham Kepeng Picis Ringgit Sen Pitis Tahil Mas Keping',
    'winds': 'Angin Bayu Taufan Badai Ribut Angin~Barat Angin~Timur Sepoi',
  },
 },

 'micronesian': {
  'given_m':
    'Mau Tosiwo Amata Kuniwo Bailey Jacob Isaac Moses Lazarus Benjamin Leo Raymond Alfonso Santos '
    'Carlos Emilio Manuel Peter Joseph Titus Ieremia Johnson Nick Elias Marcus Daniel Hiroshi',
  'given_f':
    'Maria Rosa Elena Ana Lydia Dolores Lois Hannah Ruth Rita Marlene Tessie',
  'short_m': 'Mau Leo Moses Peter Isaac Jacob Titus Nick Elias',
  'short_f': 'Ana Rita Lois Ruth Rosa Elena',
  'surnames':
    'Remengesau Ngiraked Tmetuchl Salii Kabua Heine Note Zedkaia Anson Capelle Nakayama Olter Mori '
    'Panuelo Falcam Sigrah Etscheit Pretrick Remeliik Whipps Toribiong Ngirmang Gibbons Kintoki '
    'Rechucher Ongesii Sakuma Obak Tellei Uherbelau Adelbai Ikelap Nena Nakamura Silk Kramer Moses '
    'Samuel Hadley Kilma Jetnil Loeak Ngirchechol Ngiratkel Ngirturong Ngiralmau Rengiil Ulechong '
    'Tkel Aisek Aten Sasao Rudolph Jibas Lanwi Kijiner Lemari Reimers De~Brum Muller Ioanis Raatior '
    'Mongkeya Gilmar',
  'BB':
    'Nan~Madol Leluh Saudeleur Nahnalaud Sokehs Belau Chelbacheb Ngerulmud Bai Tonowas Pohnpei '
    'Namonuito',
  'CA':
    'Yap Kosrae Chuuk Ulithi Satawal Woleai Majuro Jaluit Arno Kwajalein Ebon Mili Pingelap Mokil '
    'Ngatik Nukuoro Kapingamarangi Peleliu Angaur Kayangel',
  'CL':
    'Mau~Piailug Lee~Boo Abba~Thulle Luelen~Bernart Amata~Kabua Isokelekel Haruo~Remeliik '
    'Tosiwo~Nakayama Lazarus~Salii Bailey~Olter Kuniwo~Nakamura Jacob~Nena Kessai~Note',
  'harbours':
    'Kolonia Weno Tofol Lelu Koror Malakal Airai Ebeye Dublon Moen Utwe',
  'themes': {
    'coins': 'Fei Rai Gaw Yar Mmbul',
  },
 },

 'ainu': {
  'given_m':
    'Shigeru Mashiho Kiyoshi Tadashi Masao Hiroshi Yoshio Takeshi Isamu Setsuo Taro Ken Sentaro Koji '
    'Noboru Minoru Hideo Mitsuru Yasunosuke Kosaku Jinsaku Kazuo Seiji Tomio',
  'given_f':
    'Yukie Yaeko Kane Fuyu Haru Kiku Matsu Tomi Sumi Hisa Chie Ito',
  'short_m': 'Ken Taro Koji Hideo Isamu Seiji Tomio Noboru',
  'short_f': 'Kane Fuyu Haru Kiku Matsu Tomi Sumi Hisa Chie Ito',
  'surnames':
    'Kayano Chiri Kaizawa Sunazawa Yamabe Nitani Tahara Kimura Kanazawa Kitamura Akibe Hirasawa '
    'Nomura Hamaya Shirayama Sakurai Kuzuno Sonohara Tsuji Hiramura Kikuchi Okada Takahashi '
    'Nakamura Ogawa Kanno Sato Suzuki Tanaka Watanabe Ito Yamamoto Kobayashi Kato Yoshida Yamada '
    'Sasaki Matsumoto Inoue Shimizu Hayashi Mori Ikeda Hashimoto Abe Ishikawa Hasegawa Fujita Maeda '
    'Goto Ono Murakami Takeda Ueda Harada Kondo Saito Endo Aoki Nishimura Fukuda Miura Ota',
  'BB':
    'Ainu~Mosir Kamuy~Mintara Shiretoko Rishiri Rebun Akan Mashu Kussharo Shikotsu Daisetsu Poroto '
    'Erimo',
  'CA':
    'Sapporo Ishikari Tokachi Teshio Saru Kushiro Nemuro Abashiri Wakkanai Noboribetsu Shiraoi '
    'Biratori Nibutani Asahikawa Obihiro Kitami Furano Shari',
  'CL':
    'Shakushain Koshamain Ikitoi Onibishi Kayano~Shigeru Chiri~Yukie Chiri~Mashiho Yamabe~Yasunosuke '
    'Kannari~Matsu Sunazawa~Bikki Yaeko~Batchelor',
  'harbours':
    'Otaru Hakodate Muroran Tomakomai Esashi Matsumae Monbetsu Rumoi Rausu Shibetsu Akkeshi Hiroo '
    'Urakawa',
  'themes': {
    'winds': 'Rera',
  },
 },

 'tongan': {
  'officers': 'tongan',
  'BB':
    'Haamonga~a~Maui Langi Lapaha Tuitonga Tuihaatakalaua Tuikanokupolu Fonuafoou Tofua Kao Tafahi '
    'Kolovai Mounu',
  'CA':
    'Tongatapu Vavau Haapai Eua Niuatoputapu Niuafoou Nukualofa Neiafu Pangai Nomuka Foa Lifuka '
    'Hunga Vaini Houma Mua',
  'CL':
    'Taufaahau Salote Finau~Ulukalala Mumui Mailefihi Tuipelehake Latukefu Hauofa Futa~Helu '
    'Helu~Thaman Tevita~Unga Tungi',
  'harbours':
    'Falehau Holonga Haveluloto Pea Hihifo Vaipoa Kolonga Fatumu Ohonua Hofoa Utungake Ovaka',
  'themes': {
    'winds': 'Matangi Afa Tokelau',
    'coins': 'Paanga Seniti',
  },
 },

 'cham': {
  'officers': 'cham',
  'BB':
    'Champa Vijaya Indrapura Amaravati Simhapura Kauthara Panduranga My~Son Po~Nagar Po~Klong~Garai '
    'Po~Rome Dong~Duong Tra~Kieu',
  'CA':
    'Nha~Trang Phan~Rang Quy~Nhon Hoi~An Da~Nang Phan~Thiet Tuy~Hoa Binh~Dinh Phu~Yen Khanh~Hoa '
    'Ninh~Thuan Binh~Thuan Pleiku Kon~Tum Da~Lat Buon~Ma~Thuot',
  'CL':
    'Che~Bong~Nga Che~Man Jaya~Harivarman Jaya~Indravarman Harivarman Bhadravarman Rudravarman '
    'Sri~Mara Fan~Wen Prithivindravarman Jaya~Paramesvaravarman Inrasara',
  'harbours':
    'Thi~Nai Vung~Ro Van~Phong Cam~Ranh Ninh~Hoa Dai~Lanh Sa~Huynh Tam~Quan Phu~Hai Mui~Ne '
    'Phan~Ri Cua~Dai Cu~Lao~Cham',
  'themes': {},
 },

 'melanesian': {
  'given_m':
    'John Peter Michael Joseph Paul Simon Tony Moses Jacob Samuel Luke Gideon Joel Kevin Noah '
    'Daniel Isaac Thomas Philip Andrew Nelson Francis Albert Ben Joe Walter Barak Donald',
  'given_f':
    'Mary Anna Rose Grace Ruth Rebecca Dorothy Margaret Lucy Elizabeth Sarah Naomi',
  'short_m': 'John Peter Paul Simon Tony Moses Luke Joel Noah Ben Joe Kevin Ham',
  'short_f': 'Mary Anna Rose Ruth Lucy Naomi Sarah Grace',
  'surnames':
    'Somare Wingti Namaliu Morauta Chan Skate Okuk Pokawin Kaputin Narokobi Eri Kiki Yali Maloat '
    'Kabui Ona Kilman Natuman Vohor Kalpokas Lini Kenilorea Sogavare Mamaloni Lilo Zinihite Rini '
    'Hilly Ulufaalu Wale Philip Kemakeza Sikua Moses Mauri Korman Sope Natapei Carcasses Carlot '
    'Vurobaravu Abbil Marape Abel Pruaitch Temu Parkop Mirisim Lus Pato Duma Kauage Kila Kaupa '
    'Maino Mondo Nombri Karo Tumbuna Waigani',
  'BB':
    'Papua Melanesia Mount~Wilhelm Giluwe Bosavi Tavurvur Kokoda Guadalcanal Malaita Vanuatu '
    'Bougainville Sepik',
  'CA':
    'Goroka Mendi Popondetta Wabag Kundiawa Hagen Tari Daru Kikori Tabubil Namatanai Santo Tanna '
    'Efate Choiseul Makira Isabel Rennell New~Britain New~Ireland Manus Buka',
  'CL':
    'Michael~Somare Walter~Lini Peter~Kenilorea Bernard~Narokobi Vincent~Eri Albert~Maori~Kiki '
    'Mathias~Kauage Yali Paliau~Maloat Julius~Chan Jonathan~Fifii Moana~Carcasses',
  'harbours':
    'Rabaul Madang Lae Wewak Kimbe Alotau Kavieng Lorengau Honiara Gizo Auki Port~Moresby Port~Vila '
    'Luganville Samarai Kieta',
  'themes': {
    'birds': 'Kumul Muruk Kokomo Balus Kakaruk',
  },
 },
}

PERSONAS = {

 'banyumas_a': {
  'power': 'Banyumas',
  'title': 'Banyumas A, The Guild-and-Stone Republic',
  'leader': 'Chairman Willem Sailendra',
  'root': 'dutch',
  'extras': ['srivijaya', 'micronesian'],
  'dd_theme': 'coins',
  'fused_given_m':
    'Willemuddin Pietersyah Hendriyusuf Joostanwar Dirkamin Evertsyah Karelrahman Corneldin Jacobmau '
    'Gerritan Adriamat Florimau Teunismat Reinirahman Maartenzain Lodewijkan Bastiyan Nicodaud '
    'Sandermau Joostmau',
  'fused_given_f':
    'Annasiti Marianur Saskianur Margriyah Elisiti Hendrikah Annamau Johannur',
  'fused_surnames':
    'Van~Musi Van~Siak Van~Ogan Van~Jambi Van~Tirta Van~Kampar Van~Rawas Van~Lahat Ter~Fei Ter~Rai '
    'Sailendorp Siguntang Kabuhof Remengaard Remenhof Palemdijk Komerhof Bangkahof',
  'fused_left':
    'Musi Ogan Siak Jambi Tirta Kampar Rawas Lahat Siguntang Batang Rai Fei Kabu Remen Sailen '
    'Palem Komer Lematang Bangka Belit',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Willem Pieter Hendrik Joost Dirk Evert Karel Cornel Jacob Gerrit Adri Floris Teun Reinier Maarten Lodewijk Bastiaan Sander Nico',
  'fused_given_right': 'uddin syah yusuf anwar amin rahman din zain',
 },

 'banyumas_b': {
  'power': 'Banyumas',
  'title': "Banyumas B, The Elders' Assembly",
  'leader': 'Chairman Jan Kamui',
  'root': 'dutch',
  'extras': ['ainu', 'tongan'],
  'dd_theme': 'winds',
  'fused_given_m':
    'Willemi Pieteri Hendriko Joosto Siaosijan Tevitwim Sionewim Viliamjan Pitajoost Mosesdirk '
    'Tanieljan Semiswim Lopetdirk Paulajan Kamuijan Rerajoost Evertu Karelo Cornelio Shigerujan',
  'fused_given_f':
    'Annalupe Marialosa Saskiamele Selaanna Seinimarie Ofalies Meleanna Yukieke',
  'fused_surnames':
    'Van~Rera Van~Kamui Van~Tupou Van~Vaea De~Kayano Ter~Tuita Kamuihoek Tupoustein Rerahof '
    'Vaeadijk Fifitaveld Chiristein Latuhof Tokachidijk Ishikarihof Havilidorp',
  'fused_left':
    'Rera Kamui Tupou Vaea Kayano Chiri Tuita Havili Fifita Lavu Moala Kaho Latu Manu Ishikari '
    'Tokachi Shiretok Yamabe Kaizawa Mashi',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Willem Pieter Hendrik Joost Dirk Evert Karel Cornel Jacob Gerrit Adri Floris Teun Reinier Maarten Lodewijk Bastiaan Sander Nico',
  'fused_given_right': 'mi ko jan wim ku moa tou ke',
 },

 'banyumas_c': {
  'power': 'Banyumas',
  'title': 'Banyumas C, The Highland Republic',
  'leader': 'Chairman Pieter Kila',
  'root': 'dutch',
  'extras': ['cham', 'melanesian'],
  'dd_theme': 'birds',
  'fused_given_m':
    'Wimjaya Pietjaya Hendrisim Joostan Dirkrome Evertkila Karelgar Cornelrom Jacobkila Gerritjay '
    'Adrihari Florijaya Teunsimha Sanderjay Maartkila Louiswan Johnjaya Pauljan Simvarman Petrus',
  'fused_given_f':
    'Annalaksmi Mariakila Saskiajaya Hendrikalaksmi Marylaksmi Annarome Rosejaya Ruthkila',
  'fused_surnames':
    'Van~Kila Van~Garai Van~Rome Van~Somare Ter~Jaya Ter~Simha Kilahof Garaidijk Romeveld '
    'Jayahof Simhadorp Kumulstein Vijayaveld Panduranhof Lakshmidijk Wilhelmjaya',
  'fused_left':
    'Kila Jaya Simha Rome Garai Kumul Muruk Kokomo Somare Wari Pato Indra Rudra Vijaya Panduran '
    'Kauthara Wingti Lini Kenil Chan',
  'fused_right': 'dijk veld hoven dorp stein broek kamp hof berg man',
  'fused_given_left':
    'Willem Pieter Hendrik Joost Dirk Evert Karel Cornel Jacob Gerrit Adri Floris Teun Reinier Maarten Lodewijk Bastiaan Sander Nico',
  'fused_given_right': 'jaya simha varman rome garai kila hari',
 },
}
