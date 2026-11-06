"""The Kelantan Sultanate (root: Acehnese). Palu, a small sultanate on one fine harbour.

Persona A, The Chiefs' Sultanate         (+ Zulu, Swiss)
Persona B, The Wayfinder Sultanate       (+ Maldivian, Norwegian)
Persona C, The Sea-Law Sultanate         (+ Omani, Danish)

Acehnese officers come from `officer_names`; its ship names are written below.
Zulu, Swiss, Maldivian, Norwegian, Omani and Danish are new.
"""

CULTURES = {

 'acehnese': {
  'officers': 'acehnese',
  'BB':
    'Aceh~Darussalam Meukuta~Alam Samudera~Pasai Peureulak Lamuri Pedir Linge Seulawah Leuser '
    'Gunongan Pinto~Khop Daya Tamiang',
  'CA':
    'Banda~Aceh Lhokseumawe Langsa Meulaboh Calang Sigli Bireuen Takengon Tapaktuan Kutacane '
    'Blangpidie Idi Lhoksukon Jantho Sinabang Singkil Subulussalam Krueng~Aceh Peusangan Gayo',
  'CL':
    'Iskandar~Muda Iskandar~Thani Sultanah~Safiatuddin Malahayati Cut~Nyak~Dhien Cut~Meutia '
    'Teuku~Umar Teungku~Chik~di~Tiro Hamzah~Fansuri Nuruddin~ar-Raniri Syiah~Kuala '
    'Ali~Mughayat~Syah Ratu~Nahrasiyah Sultanah~Nurul~Alam Pocut~Meurah~Intan',
  'harbours':
    'Sabang Ulee~Lheue Krueng~Raya Lhoknga Kuala~Langsa Susoh Kuala~Batee Lampulo Teluk~Sinabang '
    'Pulau~Weh Kuala~Simpang Kuala~Bubon',
  'themes': {
    'beasts': 'Harimau Gajah Badak Rusa Kerbau Enggang Beruang Kijang',
    'fish': 'Ikan Hiu Tongkol Tenggiri Kakap Pari Todak Lumba',
    'trees': 'Cemara Kelapa Pinang Bakau Jati Meranti Nangka Ketapang',
  },
 },

 'zulu': {
  'given_m':
    'Sipho Themba Bongani Mandla Sibusiso Thulani Nkosinathi Mthokozisi Siyabonga Sandile Vusi '
    'Jabulani Musa Zakhele Bheki Dumisani Sizwe Muzi Lwazi Thembinkosi Nhlanhla Khulekani '
    'Mzwandile Msizi Bhekithemba Ndumiso Velaphi Sabelo Sifiso Mduduzi Senzo Thando Andile Vukani '
    'Mbongeni',
  'given_f':
    'Nomsa Thandiwe Zodwa Nokuthula Busisiwe Lindiwe Zanele Nomvula Ntombi Sibongile Thandeka Nandi '
    'Phumzile Nomusa Zinhle Hlengiwe Ayanda',
  'short_m': 'Musa Vusi Sipho Themba Bheki Muzi Senzo Sabelo Thulani Mandla',
  'short_f': 'Nandi Zodwa Nomsa Zinhle Ntombi Ayanda',
  'surnames':
    'Dlamini Zulu Khumalo Mkhize Ndlovu Nxumalo Mthembu Zungu Buthelezi Ngcobo Shabalala Cele '
    'Mhlongo Mazibuko Gumede Ngubane Sithole Mbatha Zondo Biyela Msomi Mdletshe Mntambo Magwaza '
    'Majola Ntuli Nzimande Hlongwa Shange Dube Mthethwa Ndwandwe Msimang Langa Mchunu Ntombela '
    'Vilakazi Radebe Masuku Gwala Nkosi Mabaso Mkhwanazi Ximba Zikalala Cebekhulu Mnguni Ngwenya '
    'Madonsela Khanyile Sibiya Mdluli Hadebe Maphumulo Mavundla Qwabe Dladla Gcabashe Jele Manqele '
    'Mngadi Nene Ntshangase Sokhela Zuma Mkhabela Shezi Bhengu Gabela Luthuli',
  'BB':
    'Kwazulu Zululand Ukhahlamba Isandlwana Ulundi Khambula Ndondakusuka Ncome Mgungundlovu Ondini '
    'Emakhosini Nobamba KwaBulawayo',
  'CA':
    'Durban Pietermaritzburg Ladysmith Eshowe Vryheid Newcastle Pongola Nongoma Empangeni Melmoth '
    'Mtubatuba KwaDukuza Greytown Estcourt Tugela Umgeni Umzimkulu Umfolozi Mkhuze Mhlatuze',
  'CL':
    'Cetshwayo Dinuzulu Bambatha Mpande Dingiswayo Senzangakhona Nandi Mkabayi Albert~Luthuli '
    'John~Dube Princess~Magogo Mazisi~Kunene Benedict~Vilakazi Credo~Mutwa',
  'harbours':
    'Richards~Bay Port~Shepstone Mtunzini Sodwana St~Lucia Umdloti Umhlanga Scottburgh Kosi~Bay '
    'Sezela Isipingo Amanzimtoti Port~Natal',
  'themes': {
    'beasts': 'Ingwe Ibhubesi Indlovu Inyathi Ingonyama Imvubu Ingwenya Impisi Ubhejane Inkunzi',
  },
 },

 'swiss': {
  'given_m':
    'Hans Peter Urs Beat Ruedi Fritz Kurt Walter Heinz Jakob Ueli Stefan Markus Andreas Daniel '
    'Thomas Martin Christian Samuel Niklaus Werner Rolf Max Franz Josef Kaspar Reto Gian Andri '
    'Luzi Mario Claudio',
  'given_f':
    'Anna Verena Ursula Barbara Margrit Elisabeth Heidi Regula Vreni Trudi Gertrud Sabine '
    'Franziska Lisbeth Marlies Rosmarie',
  'short_m': 'Hans Urs Beat Ruedi Fritz Kurt Max Reto Gian Ueli Peter',
  'short_f': 'Anna Heidi Vreni Trudi Lisa Verena',
  'surnames':
    'Muller Meier Schmid Keller Weber Huber Schneider Meyer Steiner Fischer Gerber Brunner Baumann '
    'Frei Zimmermann Moser Widmer Wyss Graf Roth Suter Studer Hofmann Bachmann Kaufmann Berger '
    'Lehmann Egger Kunz Zurcher Haller Ackermann Burri Hess Gasser Gut Kessler Amstutz Arnold Aebi '
    'Blaser Bieri Bucher Burkhalter Eggimann Furrer Gilgen Gisler Imhof Jost Kohler Lauber Luthi '
    'Marti Nyffeler Probst Ruegg Scherrer Schwab Stalder Tanner Vogel Wenger Zbinden Zaugg Wyler '
    'Walder Zumbrunn',
  'BB':
    'Helvetia Matterhorn Jungfrau Eiger Monch Gotthard Rutli Morgarten Sempach Marignano Bernina '
    'Pilatus Titlis Grandson',
  'CA':
    'Bern Zurich Basel Geneva Lausanne Lucerne Winterthur St~Gallen Lugano Chur Schaffhausen Thun '
    'Fribourg Neuchatel Sion Zug Aarau Solothurn Bellinzona Aare Rhone Reuss Limmat',
  'CL':
    'Winkelried Zwingli Paracelsus Euler Bernoulli Pestalozzi Dunant Dufour Guisan Haller Agassiz '
    'Hodler Piccard Giacometti Johanna~Spyri Gottfried~Keller',
  'harbours':
    'Romanshorn Rorschach Montreux Vevey Nyon Morges Kreuzlingen Stansstad Fluelen Brunnen Spiez '
    'Locarno Ascona Rapperswil Arbon',
  'themes': {
    'beasts': 'Steinbock Gemse Murmeltier Luchs Baer Adler Wolf Hirsch Fuchs Dachs',
  },
 },

 'maldivian': {
  'given_m':
    'Mohamed Ahmed Ibrahim Hassan Hussain Ali Abdulla Ismail Adam Yoosuf Moosa Shafeeu Ilyas Naseem '
    'Waheed Nasheed Shiyam Rilwan Ziyad Aslam Hamdhan Imran Yameen Anwar Rasheed Hamid Saeed Zahir '
    'Thoriq Mausoom Shareef Nizar',
  'given_f':
    'Aminath Fathimath Mariyam Aishath Khadheeja Hawwa Zeenath Naseera Shifa Nazima Raudha Sofiya '
    'Haleema Shaheeda Nazla',
  'short_m': 'Ali Adam Musa Ziyad Imran Hamid Thoriq Zahir Nizar Anwar',
  'short_f': 'Shifa Hawwa Raudha Nazla Nazima Sofiya',
  'surnames':
    'Didi Maniku Kilegefaan Kaleyfaanu Faamuladeyri Hassan Rasheed Hussain Naseem Shareef Waheed '
    'Latheef Zaki Moosa Saeed Adam Ismail Shakir Fulhu Nasir Hameed Ghafoor Jameel Rilwan Shiyam '
    'Fahmy Riyaz Rameez Thaufeeq Shihab Solih Jaleel Naeem Mohamed Ali Ibrahim Abdulla Ahmed Yameen '
    'Gayoom Nasheed Zahir Amin Hilmy Luthfee Manik Rasheedh Shafeeg Fazul Hakeem Qasim Najeeb Nazim '
    'Naushad Ameen Aboobakuru Mausoom Mahir Imaad Hamza Anwar Athif Firaq Idris Saleem Thakurufaanu',
  'BB':
    'Dhivehi~Raajje Maldives Huvadhu Suvadiva Addu Fuvahmulah Thiladhunmathi Kolhumadulu '
    'Ihavandhippolhu Utheemu~Ganduvaru Mulee~Aage Dhiyamigili Hilaaly',
  'CA':
    'Male Hulhumale Thinadhoo Hithadhoo Gan Kudahuvadhoo Naifaru Eydhafushi Funadhoo Ungoofaaru '
    'Manadhoo Dhidhdhoo Kulhudhuffushi Felidhoo Mahibadhoo Rasdhoo Thulusdhoo Fonadhoo Veymandoo',
  'CL':
    'Mohamed~Thakurufaanu Hasan~Thakurufaanu Ibrahim~Kalaafaan Rehendi~Khadeeja Raadhafathi '
    'Mohamed~Amin~Didi Ibrahim~Nasir Dhovemi Koimala Abu~al~Barakat',
  'harbours':
    'Thilafushi Hulhule Vilingili Dhoonidhoo Gulhi Guraidhoo Himmafushi Dhangethi Dharavandhoo '
    'Kandholhudhoo Hanimaadhoo Maamigili',
  'themes': {
    'fish': 'Kandu Miyaru Kalhubilamas Mas',
  },
 },

 'norwegian': {
  'given_m':
    'Ole Lars Per Jan Knut Erik Olav Sverre Torstein Magnus Hakon Harald Bjorn Arne Geir Trygve '
    'Anders Nils Odd Rolf Halvor Gunnar Leif Trond Stein Tore Kristian Sigurd Eirik Vidar Henrik Einar',
  'given_f':
    'Ingrid Astrid Sigrid Kari Solveig Liv Randi Gunhild Ragnhild Thea Marit Hilde Tone Berit Ane',
  'short_m': 'Ole Per Jan Leif Odd Knut Geir Stein Arne Tore Erik',
  'short_f': 'Liv Kari Tone Thea Ane Ida Randi',
  'surnames':
    'Hansen Johansen Olsen Larsen Andersen Pedersen Nilsen Kristiansen Jensen Karlsen Johnsen '
    'Pettersen Eriksen Berg Haugen Hagen Johannessen Andreassen Jacobsen Dahl Jorgensen Halvorsen '
    'Henriksen Lund Sorensen Jakobsen Moen Gundersen Iversen Strand Solberg Svendsen Eide Knutsen '
    'Martinsen Paulsen Bakken Kristoffersen Mathisen Lie Amundsen Rasmussen Lunde Solheim '
    'Kristensen Fredriksen Bakke Moe Holm Nygard Berge Aas Myhre Hauge Haugland Aasen Brekke Lien '
    'Sandvik Tangen Opsahl Dalen Fjeld Vik Sunde Rognes',
  'BB':
    'Norge Galdhopiggen Jotunheimen Hardangervidda Stiklestad Hafrsfjord Svolder Gokstad Oseberg '
    'Fram Eidsvoll Glittertind Folgefonna Jostedalsbreen',
  'CA':
    'Oslo Bergen Trondheim Stavanger Tromso Kristiansand Drammen Alesund Bodo Hammerfest Narvik '
    'Lillehammer Skien Molde Kirkenes Haugesund Tonsberg Sandefjord Gjovik Namsos Glomma Sognefjord',
  'CL':
    'Roald~Amundsen Fridtjof~Nansen Edvard~Grieg Henrik~Ibsen Edvard~Munch Leif~Eriksson '
    'Harald~Fairhair Olav~Tryggvason Sigrid~Undset Kirsten~Flagstad Thor~Heyerdahl Otto~Sverdrup '
    'Tordenskjold Niels~Henrik~Abel',
  'harbours':
    'Vardo Honningsvag Kristiansund Floro Mandal Farsund Egersund Svolvaer Mosjoen Harstad '
    'Flekkefjord Arendal Larvik',
  'themes': {
    'fish': 'Torsk Laks Sild Makrell Hyse Sei Hai Hval Steinbit Kveite Brosme',
  },
 },

 'omani': {
  'given_m':
    'Said Qaboos Sultan Khalid Salim Hamad Hilal Nasser Mohammed Ahmed Abdullah Saif Salem Suleiman '
    'Rashid Mansoor Hamdan Badr Majid Yaqoob Issa Harib Talib Zahir Humaid Ali Hussain Ibrahim '
    'Faisal Thuwaini Azzan Turki Haitham',
  'given_f':
    'Fatma Aisha Maryam Zainab Khawla Salma Muna Buthaina Shamsa Thuraya Hanan Wafa Jokha Najwa Rahma',
  'short_m': 'Ali Said Saif Badr Hilal Azzan Turki Salim Majid Issa',
  'short_f': 'Muna Wafa Salma Hanan Jokha Rahma',
  'surnames':
    'Busaidi Harthy Hinai Rawahi Balushi Kindi Siyabi Amri Habsi Shukaili Maamari Hosni Riyami '
    'Lawati Zadjali Hashmi Mahrouqi Salmi Shanfari Kalbani Jabri Wahaibi Farsi Ghafri Shehhi '
    'Nabhani Raisi Mandhari Rashdi Battashi Mazroui Bakri Badi Abri Alawi Harrasi Saadi Mukhaini '
    'Ruzaiqi Jahwari Mamari Khusaibi Rumhi Sinani Toobi Saidi Ajmi Jamoudi Hajri Tamimi Lamki Qasmi '
    'Kharusi Dhahri Nuaimi Ghailani Maawali Mughairi Kumzari Hadabi Kaabi Wahibi Mashani Hikmani '
    'Rajhi',
  'BB':
    'Oman Magan Zanzibar Dhofar Jabal~Akhdar Jabal~Shams Jalali Mirani Bahla Jabrin Sumhuram Ubar '
    'Qalhat Wahiba',
  'CA':
    'Muscat Nizwa Sohar Salalah Rustaq Ibri Ibra Bidbid Buraimi Samail Sinaw Haima Khasab Yanqul '
    'Barka Seeb Mutrah Quriyat Shinas Izki Manah Adam',
  'CL':
    'Ahmad~bin~Majid Sulayman~al~Mahri Nasir~bin~Murshid Ahmad~bin~Said Saif~bin~Sultan '
    'Sultan~bin~Saif Said~bin~Sultan Jabir~bin~Zayd Khalil~al~Farahidi Salme~bint~Said '
    'Julanda~bin~Masud Ibn~Duraid Ibn~Ruzayq',
  'harbours':
    'Sur Duqm Mirbat Taqah Sadah Shuwaymiyah Masirah Ras~al~Hadd Dibba Bandar~Khairan Bandar~Jissah '
    'Ras~Madrakah Kumzar',
  'themes': {
    'trees': 'Sidr Ghaf Nakhl Laban Samar Tala',
  },
 },

 'danish': {
  'given_m':
    'Anders Lars Jens Niels Peder Soren Henrik Mads Rasmus Kristian Morten Thomas Jesper Bent Erik '
    'Hans Poul Knud Ole Svend Torben Flemming Jorgen Kim Carsten Claus Allan Bo Finn Mikkel '
    'Frederik Valdemar Magnus Bjarne Esben Rune',
  'given_f':
    'Anne Mette Kirsten Hanne Lone Susanne Birgit Karen Inge Helle Pernille Camilla Sofie Ingrid '
    'Signe Freja Astrid',
  'short_m': 'Jens Ole Bo Kim Hans Niels Lars Erik Poul Finn',
  'short_f': 'Anne Inge Lone Signe Freja Karen Hanne Mette',
  'surnames':
    'Jensen Nielsen Hansen Pedersen Andersen Christensen Larsen Sorensen Rasmussen Jorgensen '
    'Petersen Madsen Kristensen Olsen Thomsen Christiansen Poulsen Johansen Moller Mortensen Knudsen '
    'Jakobsen Jacobsen Mikkelsen Olesen Frederiksen Lauridsen Henriksen Lund Holm Schmidt Eriksen '
    'Kristiansen Simonsen Clausen Svendsen Andreasen Iversen Ostergaard Norgaard Vestergaard Skov '
    'Bruun Hoffmann Winther Dam Bech Kjaer Brandt Friis Toft Munk Bang Krogh Juul Nygaard Lindberg '
    'Damgaard Hviid Skou Bundgaard Thorsen Gregersen',
  'BB':
    'Danmark Dannebrog Kronborg Rosenborg Frederiksborg Jelling Trelleborg Fyrkat Aggersborg '
    'Himmelbjerget Dybbol Dannevirke Yding~Skovhoj',
  'CA':
    'Kobenhavn Aarhus Odense Aalborg Esbjerg Randers Kolding Horsens Vejle Roskilde Herning '
    'Silkeborg Viborg Ribe Naestved Slagelse Sonderborg Fredericia Holbaek Skive Thisted Svendborg '
    'Hillerod Hjorring',
  'CL':
    'Niels~Juel Vitus~Bering Tycho~Brahe Niels~Bohr Karen~Blixen Hans~Christian~Andersen '
    'Margrete~I Absalon Knud~Rasmussen Ole~Romer Peter~Willemoes Olfert~Fischer Thorvaldsen '
    'Carl~Nielsen',
  'harbours':
    'Helsingor Skagen Frederikshavn Korsor Nyborg Grenaa Ebeltoft Marstal Aero Rodby Gedser '
    'Hirtshals Thyboron',
  'themes': {
    'trees': 'Eg Bog Birk Ask Lind Poppel Hassel Ronne',
  },
 },
}

PERSONAS = {

 'kelantan_a': {
  'power': 'Kelantan Sultanate',
  'title': "Kelantan A, The Chiefs' Sultanate",
  'leader': 'Sultan Iskandar Dlamini',
  'root': 'acehnese',
  'extras': ['zulu', 'swiss'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Sipoldan Thembeat Mandlurs Bongurs Zwelhans Bhekurs Vusiruedi Musafritz Teukurs Iskanbeat '
    'Meurahans Banduri Alibeat Tengkuran Muhdurs Lungurs Sandurs Dumiruedi Senzohans Habibeat Cekurs',
  'fused_given_f':
    'Nandiyah Zodwaani Nomsaura Vrenisha Heidiah Cutnomsa Ursulani Zinhlane Nurulani Thandina',
  'fused_surnames':
    'Khumalbach Dlamimann Mkhizer Ndlovli Zungerli Teukumann Cutbach Banduler Aceberg Keurlinger '
    'Buthelmann Gumedli',
  'fused_left':
    'Dlam Khumal Mkhiz Ndlov Nxum Mthemb Zung Buthel Ngcob Shabal Gumed Sithol Mbath Zond Teuku '
    'Iskan Meura Alam Tengk',
  'fused_right': 'er li mann bach berg ler ing matt',
  'fused_given_left':
    'Sipo Bheki Musa Vusi Themba Mandla Teuku Hans Urs Beat Fritz Ruedi Sandi Zwel Cut Sul',
  'fused_given_right': 'li an en ur ik os mir',
 },

 'kelantan_b': {
  'power': 'Kelantan Sultanate',
  'title': 'Kelantan B, The Wayfinder Sultanate',
  'leader': "Sultanah Safiyya Didi, 'the Navigator Queen'",
  'root': 'acehnese',
  'extras': ['maldivian', 'norwegian'],
  'dd_theme': 'fish',
  'fused_given_m':
    'Alisen Adamsen Musasen Zahirsen Imransen Hamidsen Ziyadsen Leifali Knutali Geirmusa Steinadam '
    'Arneadam Toreimran Bjornali Svenzahir Nizarsen Teukuleif Iskanodd Cutlars Olavmusa',
  'fused_given_f':
    'Liviyah Shifakari Hawwatone Thearaudha Karisofia Nazlaing Randisha Astrimah',
  'fused_surnames':
    'Didisen Manikuhaug Kilegeberg Thakursen Rasheedlund Naseemberg Hassanvik Teukulund Cutberg '
    'Iskansen Alamhaug Shareefsen',
  'fused_left':
    'Did Manik Hass Rashee Hussa Naseem Shaah Waheed Latheef Zak Moos Saeed Ismail Fulh Jameel '
    'Teuku Iskan Meura Alam',
  'fused_right': 'sen berg lund haug vik dal strand',
  'fused_given_left':
    'Ali Adam Musa Zahir Nizar Hamid Ziyad Imran Leif Knut Geir Stein Arne Tore Odd Teuku Cut',
  'fused_given_right': 'sen li an ar ud im ik',
 },

 'kelantan_c': {
  'power': 'Kelantan Sultanate',
  'title': 'Kelantan C, The Sea-Law Sultanate',
  'leader': "Sultan Mansur Syah, 'the Toll-Keeper'",
  'root': 'acehnese',
  'extras': ['omani', 'danish'],
  'dd_theme': 'trees',
  'fused_given_m':
    'Saifhans Badrjens Hilalole Azzanbo Turkilars Salimniels Majidkim Issajens Teukujens Iskanole '
    'Cutlars Alihans Zahirbo Hamadkim Rashidbo Badrniels Saifole',
  'fused_given_f':
    'Munasigne Wafaanne Salmainge Hananfreja Jokhalone Rahmakaren Muniette Anneraya Signemuna Freyawa',
  'fused_surnames':
    'Busaidsen Harthmand Hinaigaard Rawahsen Balushgaard Kindiholm Siyabsen Amrigaard Habsiholm '
    'Teukugaard Cutsen Alamholm Shukailsen',
  'fused_left':
    'Busaid Harth Hinai Rawah Balush Kind Siyab Amri Habs Shukail Maam Hosn Riyam Lawat Zadj Salm '
    'Kalban Teuku Iskan Meura',
  'fused_right': 'sen gaard holm lund strup bjerg dal by',
  'fused_given_left':
    'Saif Badr Hilal Azzan Turki Salim Majid Issa Said Jens Ole Bo Niels Lars Poul Teuku Cut',
  'fused_given_right': 'ud an ar ik in os el',
 },
}
