"""The Kelabit Confederacy (root: Maori). Upland communities, no king; a speaker chosen by council.

Persona A, The Longhouse Canoes          (+ Ryukyuan, Basque)      theme: trees
Persona B, The Dreaming Confederacy      (+ Inuit, Tuareg)         theme: moons
Persona C, The Contract League           (+ Nepali, Cossack)       theme: beasts

Maori and Ryukyuan officers come from `officer_names`; their ship names are
written below. Basque, Inuit, Tuareg, Nepali and Cossack are new.
"""

CULTURES = {

 'maori': {
  'officers': 'maori',
  'BB':
    'Aotearoa Tongariro Ruapehu Taranaki Aoraki Ngauruhoe Tarawera Hikurangi Whakaari Rangitoto '
    'Rangiriri Orakau Puketutu Hawaiki',
  'CA':
    'Auckland Wellington Rotorua Taupo Whanganui Dunedin Invercargill Hamilton Tauranga Whangarei '
    'Kaitaia Waikato Waitaki Clutha Manawatu Hokianga Kaikoura Christchurch Nelson',
  'CL':
    'Hone~Heke Hongi~Hika Te~Rauparaha Te~Puea Apirana~Ngata Te~Rangi~Hiroa Whina~Cooper Tawhiao '
    'Kupe Te~Whiti Titokowaru Rewi~Maniapoto Wiremu~Tamihana Te~Rangihaeata Hinemoa Tutanekai',
  'harbours':
    'Bluff Lyttelton Port~Chalmers Onehunga Opua Akaroa Kaipara Whangaroa Russell Napier Gisborne '
    'Westport Thames Timaru',
  'themes': {
    'trees': 'Rimu Totara Kauri Matai Rata Miro Kahikatea Pohutukawa Tawa Kowhai Rewarewa Tanekaha Nikau Manuka',
    'moons': 'Marama Hina Whiro Rakaunui Tamatea Mutuwhenua Hoata Tirea',
    'beasts': 'Taniwha Kuri Tuatara Kiwi Pekapeka Kekeno Moko Weka',
  },
 },

 'ryukyuan': {
  'officers': 'ryukyuan',
  'BB':
    'Ryukyu Chuzan Hokuzan Nanzan Okinawa Nakijin Katsuren Zakimi Nakagusuku Nanjo Tamaudun Shurijo',
  'CA':
    'Shuri Nago Ishigaki Kume Yonaguni Iriomote Tokashiki Amami Tokunoshima Okinoerabu Urasoe '
    'Ginowan Uruma Taketomi Hateruma Miyako',
  'CL':
    'Sho~Hashi Sho~Shin Sho~Tai Sho~Sei Sai~On Gosamaru Amawari Oyake~Akahachi Tei~Junsoku '
    'Nakasone~Genwa Haneji~Choshu Sai~Taku',
  'harbours':
    'Naha Tomari Unten Motobu Yonabaru Itoman Hirara Kadena Henza Sashiki',
  'themes': {
    'trees': 'Gajumaru Fukugi Deigo Akagi Sooki Kuba',
  },
 },

 'basque': {
  'given_m':
    'Iker Unai Asier Aitor Mikel Joseba Xabier Gorka Ander Jon Koldo Imanol Josu Eneko Inaki Patxi '
    'Txomin Kepa Benat Aritz Ekain Julen Gaizka Urko Haritz Peio Xalbador Ibon Inigo Jokin Oier '
    'Endika Mattin Andoni Eder Kerman',
  'given_f':
    'Amaia Itziar Nerea Maite Ainhoa Garazi Izaskun Leire Miren Arantxa Idoia Estibaliz Edurne '
    'Naiara Uxue Ane',
  'short_m': 'Iker Unai Jon Josu Kepa Peio Ibon Oier Eder Ander Julen Koldo',
  'short_f': 'Ane Amaia Nerea Leire Miren Uxue Idoia Maite',
  'surnames':
    'Etxeberria Goikoetxea Garmendia Urrutia Ibarra Aguirre Mendizabal Zubiri Arrieta Olaizola '
    'Larranaga Uriarte Elorza Arana Zabala Legarreta Bengoetxea Otegi Iturbe Irigoyen Mendia '
    'Aranburu Lasa Ugarte Arrate Berasategi Elizalde Gorostiza Zuloaga Mugika Olano Ormaetxea '
    'Telleria Zubizarreta Azkue Amezaga Barrena Etxarri Iraola Jauregi Lizarraga Mendiola '
    'Odriozola Sagastume Txurruka Urkiola Urdangarin Alberdi Arostegi Arteaga Beitia Eizaguirre '
    'Gaztelu Igartua Intxaurraga Lekuona Maiztegi Oyarzabal Pagola Saralegi Uranga Uribe Zumalde '
    'Zugasti Ansola Bidaurre',
  'BB':
    'Euskadi Euskal~Herria Navarra Aralar Gorbea Anboto Txindoki Aizkorri Larrun Orhi Roncesvalles '
    'Gernika Zuberoa',
  'CA':
    'Bilbo Gasteiz Iruna Lizarra Tolosa Azpeitia Eibar Durango Elorrio Mauleon Hazparne '
    'Donibane~Garazi Azkoitia Bergara Onati Ordizia Bidasoa',
  'CL':
    'Elkano Urdaneta Legazpi Churruca Blas~de~Lezo Oquendo Mazarredo Chillida Oteiza Etxepare '
    'Aresti Iparragirre Mikel~Laboa Juana~de~Albret',
  'harbours':
    'Donostia Pasaia Getaria Hondarribia Bermeo Mundaka Lekeitio Ondarroa Santurtzi Zarautz Baiona '
    'Donibane~Lohizune',
  'themes': {
    'trees': 'Haritz Pago Urki Gaztain Hurritz Lizar Sahats Zumar Aritz',
  },
 },

 'inuit': {
  'given_m':
    'Aqqaluk Kuupik Nuka Aput Iqaluk Kiviaq Ujarak Nanuq Tukak Atuk Aka Anaq Avataq Kunuk Siku '
    'Hans Jens Lars Kristian Peter Mads Niels Karl Jonas Ole Poul Erik Mikkel Anders Frederik '
    'Simon Paul Joamie',
  'given_f':
    'Aviaq Aleqa Navarana Kallik Pipaluk Ivalu Nivi Naja Sassuna Aqqa Tuluga Aaja',
  'short_m': 'Aka Nuka Aput Atuk Hans Jens Lars Ole Poul Karl Siku',
  'short_f': 'Aviaq Nivi Naja Aaja Aqqa Ivalu',
  'surnames':
    'Kleist Egede Lynge Berthelsen Olsen Hansen Petersen Lund Motzfeldt Enoksen Hammond Kristiansen '
    'Moller Jensen Heilmann Poulsen Rosing Rasmussen Kielsen Lyberth Qujaukitsoq Kleemann Brandt '
    'Lennert Frederiksen Heinrich Isaksen Josefsen Larsen Mathiassen Akpalialuk Amagoalik Arnakak '
    'Ipeelie Kilabuk Qaunaq Tagak Pitseolak Ashevak Tunnillie Nutaraq Sivuarapik Angnatok '
    'Anaviapik Qumaq Ootoova Ejesiak Akeeagok Nungak Okpik Itulu Qamaniq Idlout Kublu Irniq '
    'Kusugak Tapardjuk Aglukkaq Aariak Kakkik Evaluarjuk Kadloo Pudlat',
  'BB':
    'Kalaallit~Nunaat Nunavut Nunavik Nunatsiavut Inuit~Nunangat Sermersuaq Sermilik Uummannaq '
    'Ilulissat Qeqertarsuaq Nuussuaq Tasermiut Kangerlussuaq',
  'CA':
    'Rankin~Inlet Cambridge~Bay Kuujjuaq Inuvik Igloolik Pangnirtung Arviat Hopedale Kugluktuk '
    'Cape~Dorset Resolute Pond~Inlet Baker~Lake Gjoa~Haven Taloyoak Clyde~River Kimmirut Salluit',
  'CL':
    'Mikak Tuglavina Tookoolito Ebierbing Hans~Hendrik Kenojuak~Ashevak Pitseolak~Ashoona '
    'Alootook~Ipellie Jonathan~Motzfeldt Aqqaluk~Lynge Igjugarjuk Aua',
  'harbours':
    'Nuuk Sisimiut Aasiaat Qaqortoq Paamiut Maniitsoq Narsaq Upernavik Tasiilaq Qaanaaq Iqaluit Nain',
  'themes': {
    'moons': 'Taqqiq Qaammat Aningaaq',
  },
 },

 'tuareg': {
  'given_m':
    'Amastan Mano Intalla Iyad Ghali Alghabass Attaher Akli Moussa Ibrahim Mohamed Ahmed Hamadi '
    'Bilal Rhissa Intahmadou Alhassane Boubacar Tahar Tanimoune Elkhir Aghali Alhousseini '
    'Ahmoudou Abdoulaye Mahmoud Almoctar Bajan Ikhlou Khalil Zeyd Illias',
  'given_f':
    'Fadimata Aicha Tahra Aminata Mariama Hawa Zahra Tafat Tilelli Tamenza Tanamt Takamat Talhat',
  'short_m': 'Mano Akli Bilal Ghali Iyad Amastan Hamadi Tahar Moussa Zeyd',
  'short_f': 'Hawa Tafat Zahra Aicha Tahra',
  'surnames':
    'Ag~Ghali Ag~Attaher Ag~Najim Ag~Mohamed Ag~Intalla Ag~Alhassan Ag~Mossa Ag~Ibrahim Ag~Ahmed '
    'Ag~Hamadi Ag~Bilal Ag~Akli Ag~Moussa Ag~Illias Ag~Sidi Ag~Rhissa Ag~Almoctar Ag~Tahar '
    'Ag~Alhousseini Ag~Elkhir Ag~Khalil Ag~Zeyd Ag~Amastan Ag~Ikhlou Ag~Boubacar Ag~Abdoulaye '
    'Ag~Mahmoud Ag~Bajan Ag~Aghali Ag~Mano Ag~Tanimoune Ifoghas Imghad Idnan Ihaggaren Imajeghen '
    'Imrad Iklan Inadan Kel~Ahaggar Kel~Ayr Kel~Adagh Kel~Ulli Kel~Tademekka Kel~Gress '
    'Kel~Antessar Kel~Intessar Kel~Dinnik Kel~Rela Kel~Ewey Iwellemmedan Ouelliminden Dayak '
    'Ult~Ghali Ult~Attaher Ult~Mohamed Ult~Intalla Ult~Ibrahim Ult~Akli Ag~Intahmadou Ag~Mahmoud~Ali Ag~Alghabass Ag~Efad',
  'BB':
    'Azawad Ahaggar Air Tenere Tassili Adagh Tamgak Tefedest Amadror Tadrart Tamasheq Sahara Abalessa',
  'CA':
    'Tamanrasset Agadez Timbuktu Gao Kidal Tessalit Menaka Arlit Djanet Ghat Ghadames Tahoua Zinder '
    'In~Salah Tchirozerine Iferouane Ansongo',
  'CL':
    'Tin~Hinan Kaocen Fihrun Mano~Dayak Moussa~ag~Amastan Ibrahim~ag~Alhabib Intalla~ag~Attaher '
    'Omara~Moctar Hawad Tinariwen Tamikrest',
  'harbours':
    'Kabara Mopti Segou Koulikoro Niamey Tillaberi Bourem Tosaye Dire Say Tonka Diafarabe',
  'themes': {
    'moons': 'Ayyur Ayor',
  },
 },

 'nepali': {
  'given_m':
    'Bishal Bikram Binod Dinesh Ganesh Kiran Manoj Naresh Pawan Rabin Sagar Sudip Umesh Yubaraj '
    'Bhupendra Tilak Hem Ram Bikash Rajesh Sunil Anil Prakash Sanjay Dipak Ramesh Suresh Bishnu '
    'Kamal Narayan Gopal Hari Krishna Mohan Rajan Santosh Subash Nabin Pramod Ashok Bhim Dhan '
    'Karna Lal Purna',
  'given_f':
    'Sita Gita Sunita Anita Kamala Laxmi Mina Radha Sarita Rita Puja Sabina Binita Maya Parbati '
    'Kalpana Sangita Samjhana',
  'short_m': 'Ram Hem Hari Bhim Dhan Lal Anil Kiran Sagar Dipak Kamal Mohan Ashok',
  'short_f': 'Sita Gita Mina Rita Puja Maya Radha',
  'surnames':
    'Gurung Thapa Rana Shrestha Sharma Adhikari Khadka Karki Basnet Bhandari Gautam Dhakal Poudel '
    'Pandey Acharya Koirala Bista Magar Rai Limbu Tamang Sherpa Thakuri Shah Chhetri Bohara Oli '
    'Subedi Regmi Neupane Ghimire Khanal Lamichhane Bhattarai Dahal Joshi Upreti Mishra Jha '
    'Yadav Mahato Pun Ale Thakali Newar Maharjan Tuladhar Pradhan Manandhar Bajracharya Shakya '
    'Dangol Sunuwar Kunwar Pariyar Budhathoki Basyal Gharti Rawal Giri Puri Malla Pant Pokhrel',
  'BB':
    'Nepal Sagarmatha Annapurna Dhaulagiri Kanchenjunga Makalu Manaslu Himalchuli Langtang Gorkha '
    'Nalapani Makwanpur',
  'CA':
    'Kathmandu Pokhara Lalitpur Bhaktapur Biratnagar Birgunj Dharan Butwal Nepalgunj Dhangadhi '
    'Hetauda Dhankuta Ilam Bandipur Koshi Gandaki Karnali',
  'CL':
    'Prithvi~Narayan Bhimsen~Thapa Amar~Singh~Thapa Balbhadra~Kunwar Tenzing~Norgay Bhanubhakta '
    'Devkota Araniko Amshuvarma Bhrikuti Parijat Balkrishna~Sama Gaje~Ghale Lakhan~Thapa '
    'Siddhicharan',
  'harbours':
    'Phewa Begnas Rupa Rara Phoksundo Narayanghat Kakarbhitta Bhairahawa Sunauli Trishuli Kohalpur '
    'Birtamod',
  'themes': {
    'beasts': 'Bagh Singha Hati Bhalu Ghoda Chituwa Yak Gaida',
  },
 },

 'cossack': {
  'given_m':
    'Ivan Ostap Taras Bohdan Danylo Yaroslav Mykola Petro Hryhoriy Stepan Semen Oleksa Vasyl '
    'Maksym Pavlo Dmytro Ilya Yemelyan Yermak Kondrat Fedir Andriy Ihor Roman Zakhar Kyrylo '
    'Lavrentiy Nazar Prokip Vlas Matvey Savva Tymofiy Yurko',
  'given_f':
    'Oksana Halyna Olena Natalka Marusia Darka Sofia Kateryna Maria Yaryna Solomia Hanna Uliana '
    'Paraska Domna',
  'short_m': 'Ivan Ostap Taras Petro Vasyl Stepan Semen Fedir Ihor Roman Yurko Vlas',
  'short_f': 'Olena Hanna Darka Maria Sofia Domna Oksana',
  'surnames':
    'Kovalenko Shevchenko Bondarenko Tkachenko Kravchenko Melnyk Boyko Marchenko Savchenko Rudenko '
    'Lysenko Moroz Honchar Petrenko Doroshenko Sirko Holub Havrylenko Pavlenko Kharchenko Panchenko '
    'Yushchenko Zinchenko Zhuk Bilyk Chuprina Shapoval Pavlyuk Hrytsak Hnatyuk Karpenko Klymenko '
    'Kuzmenko Lytvynenko Mazur Nechai Onyshchenko Prokopenko Romanenko Stetsenko Tarasenko '
    'Ustymenko Yatsenko Zaporozhets Platov Denisov Lukyanov Kharlamov Samsonov Kalmykov Krasnov '
    'Mamontov Shkuro Kuchma Revuha Hurko Tymoshenko Bohun Kulish Pidhirny Husak Dovzhenko Hlushko '
    'Sydorenko',
  'BB':
    'Zaporozhia Khortytsia Hetmanshchyna Zhovti~Vody Korsun Pyliavtsi Berestechko Konotop Batih '
    'Chyhyryn Baturyn Zaporizka~Sich',
  'CA':
    'Dnipro Don Kuban Terek Ural Volga Yaik Kyiv Poltava Kharkiv Chernihiv Pereyaslav Katerynoslav '
    'Novocherkassk Rostov Cherkasy Krasnodar Stavropol Kamianets',
  'CL':
    'Bohdan~Khmelnytsky Ivan~Sirko Petro~Sahaidachny Ivan~Mazepa Yermak Matvei~Platov '
    'Taras~Shevchenko Lesya~Ukrainka Olha~Kobylianska Hryhorii~Skovoroda Ivan~Franko '
    'Marusia~Churai Pylyp~Orlyk Mykhailo~Hrushevsky Ivan~Bohun Maksym~Kryvonis',
  'harbours':
    'Azov Taganrog Berdiansk Mariupol Odessa Kherson Ochakiv Sevastopol Kerch Anapa Temryuk Yeysk '
    'Kinburn Taman',
  'themes': {
    'beasts': 'Vovk Orel Sokil Kin Vedmid Tur Kaban Lev',
  },
 },
}

PERSONAS = {

 'kelabit_a': {
  'power': 'Kelabit Confederacy',
  'title': 'Kelabit A, The Longhouse Canoes',
  'leader': "Speaker Tama Oyong, 'Old Heron'",
  'root': 'maori',
  'extras': ['ryukyuan', 'basque'],
  'dd_theme': 'trees',
  'fused_given_m':
    'Aitoru Ikeriwi Unairu Mikeru Koruan Tamiker Rawiaitor Honeiker Kepatama Josuhemi Andaru '
    'Enekoru Ibonui Tamasho Hemiko Peiotu Mattinui Kiriaitor Patxiwi Oierama Sekoru Tamaiban',
  'fused_given_f':
    'Nereihina Aneriwai Itziara Leirani Ainhoana Garaziwa Mirenmoa Uxuehine Naiahine Hinaneru '
    'Mereaina',
  'fused_surnames':
    'Mendirangi Urrutiwhiti Ibarrahiro Zubitama Aguirrenga Elorzahiko Aranmatua Larrawai Zabalnui '
    'Ugarterua Iturbemoa Garmendiwi',
  'fused_left':
    'Mendi Urru Ibar Zubi Agui Elor Aran Larra Zaba Ugar Garme Etxe Arri Olai Goi Berasa',
  'fused_right': 'nui ra tea rangi hiro tama moa wai shima',
  'fused_given_left': 'Tama Hone Rawi Pita Kepa Iker Mika Aito Unai Ando Josu Peio Oier Kena Sho Tai',
  'fused_given_right': 'ru ri mi ko ren ho nui wai',
 },

 'kelabit_b': {
  'power': 'Kelabit Confederacy',
  'title': 'Kelabit B, The Dreaming Confederacy',
  'leader': 'Speaker Tu Anuk',
  'root': 'maori',
  'extras': ['inuit', 'tuareg'],
  'dd_theme': 'moons',
  'fused_given_m':
    'Tamaput Nukamoa Kiviamo Ujarahe Amastama Intanuka Ghalirua Atukoru Aputiri Manonuk Hemiaka '
    'Rawinuk Kaosenui Mosanuk Akliora Iyadnuk Nanuhone Peretuk Aghalimi Intalara Tamatuk Hoanuka '
    'Ikumari',
  'fused_given_f':
    'Aviahina Navaranga Kallihine Hawamere Ivaluana Tahrahine Fadimere Pipamere Nivirua Tilelmoa',
  'fused_surnames':
    'Agrangi Kelwhiti Imghadnui Kleistama Egedetua Ngatanuk Pitsetama Kelrangi Idnanui Amagorua '
    'Kilabuka Ashevaki Atamatua Ifoghnuk',
  'fused_left':
    'Kel Ifogh Imgh Idn Ahag Kleist Egede Lyng Ashev Pitse Amago Kilab Nung Okpi Idlou Kusug Tagak '
    'Qaun',
  'fused_right': 'nui rangi tama hiro moa wai tua ra',
  'fused_given_left': 'Tama Hone Rawi Pita Nuka Aput Kivi Ujar Atuk Ghal Amast Intal Mano Akli Mosa Iyad',
  'fused_given_right': 'nuk ru ri mi ko ren hu wai',
 },

 'kelabit_c': {
  'power': 'Kelabit Confederacy',
  'title': 'Kelabit C, The Contract League',
  'leader': 'War-Speaker Tamati Gurung',
  'root': 'maori',
  'extras': ['nepali', 'cossack'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Rawibhim Tamataras Bohdanui Stepanui Karnatama Pitaostap Honebhir Bishmoa Kiranui Ostapira '
    'Danyloru Yermahem Pawanui Rabinui Tarasiri Petruhi Maksiri Bhimrawi Hariostap Dineshui Tekmoa '
    'Sagarui Ilyamoa',
  'fused_given_f':
    'Oksahine Halymere Sitamere Gitahina Marushine Kamalara Laxmihina Uliamere Sabinhine Minahine '
    'Radhamere',
  'fused_surnames':
    'Thaparangi Gurunui Kovalnui Thapawai Ranahiro Karkitama Melnyrangi Magarua Limbutama Boykotua '
    'Tamangui Lysenui Rudenga Khadkarua',
  'fused_left':
    'Thapa Guru Rana Karki Khadka Basne Magar Limbu Tamang Kovalen Shevch Bonda Tkache Melny Boyko '
    'Savch Rude Moroz',
  'fused_right': 'nui rangi tama hiro moa wai tua ra',
  'fused_given_left': 'Tama Hone Rawi Pita Bhim Hari Kiran Sagar Taras Ostap Petr Bohd Maks Dani Yaro Ilya',
  'fused_given_right': 'nui ru ri mi ko ren hu wai',
 },
}
