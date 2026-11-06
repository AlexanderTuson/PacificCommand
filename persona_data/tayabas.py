"""Tayabas (root: Filipino). A creole provincial administration, highland capital.

Persona A, The Fiddle-and-Drum Commonwealth   (+ Hungarian, Yoruba)
Persona B, The Clan Federation                (+ Korean, Scottish)
Persona C, The Frontier Captaincy             (+ Brazilian, Mongolian)

Filipino officers come from `officer_names`; its ship names are written below.
The other six cultures are new. Destroyer themes: A instruments, B trees,
C beasts.
"""

CULTURES = {

 'filipino': {
  'officers': 'filipino',
  'BB':
    'Filipinas Maharlika Mayon Pinatubo Banahaw Pulag Kanlaon Taal Bataan Corregidor Katipunan '
    'Balintawak Tirad~Pass Banaue Mount~Apo Cordillera',
  'CA':
    'Manila Cebu Iloilo Bacolod Vigan Naga Legazpi Tuguegarao Cabanatuan Baguio Tagaytay Tarlac '
    'Lucena Dagupan Laoag Ormoc Tacloban Dumaguete Pasig Cavite Batangas',
  'CL':
    'Rizal Bonifacio Aguinaldo Luna Mabini Del~Pilar Jacinto Gabriela~Silang Diego~Silang Lapu-Lapu '
    'Sikatuna Magat~Salamat Tandang~Sora Gregoria~de~Jesus Balagtas Lakandula Humabon Dagohoy',
  'harbours':
    'Subic Olongapo Aparri Puerto~Galera Puerto~Princesa Masbate Tagbilaran Cagayan~de~Oro Davao '
    'Calapan Catbalogan Sual Currimao Mariveles',
  'themes': {
    'instruments': 'Kulintang Gangsa Dabakan Kudyapi Bandurria Agung Gandingan Subing Tambor',
    'trees': 'Narra Molave Kamagong Yakal Balete Tindalo Bakawan Lauan Apitong Ipil Almaciga Tanguile',
    'beasts': 'Tamaraw Tarsier Kalabaw Pawikan Musang Usa Buwaya Pilandok',
  },
 },

 'hungarian': {
  'given_m':
    'Istvan Laszlo Janos Gyorgy Ferenc Zoltan Tibor Bela Gabor Attila Miklos Peter Andras Karoly '
    'Jozsef Imre Sandor Zsigmond Gergely Balazs Csaba Domokos Endre Geza Kalman Lajos Mate Nandor '
    'Odon Pal Szabolcs Tamas Viktor Arpad',
  'given_f':
    'Katalin Erzsebet Ilona Maria Zsofia Judit Eszter Anna Agnes Orsolya Margit Klara Reka '
    'Zsuzsanna Hajnalka Eva Edit',
  'short_m': 'Bela Geza Imre Pal Gabor Tibor Odon Mate Lajos Miki',
  'short_f': 'Ilka Reka Eva Edit Klara Anna Judit Agi',
  'surnames':
    'Nagy Kovacs Toth Szabo Horvath Varga Kiss Molnar Nemeth Farkas Balogh Papp Takacs Juhasz '
    'Meszaros Simon Racz Fekete Szilagyi Torok Feher Gal Balazs Kis Szucs Kocsis Pinter Fodor Orosz '
    'Szalai Sipos Magyar Lukacs Gulyas Biro Szekely Kiraly Katona Lakatos Vincze Jakab Bognar Boros '
    'Illes Lengyel Hegedus Deak Fazekas Kerekes Antal Szanto Vass Somogyi Bodnar Halasz Olah '
    'Kelemen Barta Szoke Vari Mezei Orban Hajdu Csonka Kardos Banyai Peto',
  'BB':
    'Hungaria Pannonia Karpat Tatra Balaton Matra Mohacs Buda Visegrad Hortobagy Kekes Danubia '
    'Szigetvar Szent~Korona',
  'CA':
    'Budapest Debrecen Szeged Pecs Gyor Miskolc Eger Sopron Veszprem Kecskemet Szolnok Tokaj '
    'Szekesfehervar Nyiregyhaza Szombathely Tisza Duna Zala Kaposvar Esztergom',
  'CL':
    'Hunyadi Rakoczi Kossuth Szechenyi Petofi Bartok Kodaly Liszt Semmelweis Bolyai Arany Jokai '
    'Zrinyi Munkacsy Ady',
  'harbours':
    'Fiume Csepel Komarom Baja Paks Szob Siofok Balatonfured Keszthely Tihany Fonyod Dunaujvaros Vac',
  'themes': {
    'instruments': 'Cimbalom Tarogato Citera Duda Furulya Koboz Hegedu Doromb',
  },
 },

 'yoruba': {
  'given_m':
    'Adewale Babatunde Olumide Oluwaseun Ayodele Tunde Femi Kayode Segun Kolawole Adebayo Olusegun '
    'Oladele Akinwale Folarin Ayinde Gbenga Rotimi Sola Bayo Kunle Dayo Tayo Wale Yinka Lekan Akin '
    'Bode Dapo Jide Kehinde Taiwo Idowu Seyi Bolaji Niyi',
  'given_f':
    'Folake Yetunde Abiola Bukola Funmilayo Adenike Titilayo Omolara Morenike Ronke Damilola '
    'Temitope Yemisi Aduni',
  'short_m': 'Femi Tunde Segun Dayo Tayo Wale Bayo Sola Jide Bode Dapo Kunle',
  'short_f': 'Bola Yemi Ronke Tola Kemi Nike Funmi',
  'surnames':
    'Adeyemi Adebayo Ogunleye Olawale Balogun Adeleke Ajayi Akintola Awolowo Fashola Ogunbanjo '
    'Oyelaran Olatunji Adewale Alabi Bamidele Fagbemi Ogundipe Oladipo Adebisi Akinwumi Ojo '
    'Okunola Olaniyan Salami Adeniyi Ayoola Bello Folarin Odunsi Oyewole Adesina Agbaje Akande '
    'Aderibigbe Afolabi Ajibola Akinsanya Babalola Dosunmu Falana Fagbamigbe Ige Jaiyeola Lawal '
    'Makinde Ogunsanya Olaosebikan Olorunfemi Oshodi Oyinlola Shonekan Soyinka Tinubu Adegoke '
    'Adewuyi Ajao Alao Ashiru Badejo Bankole',
  'BB':
    'Yorubaland Oyo Olumo Idanre Eredo Ketu Egba Ijebu Owu Ijesha Ekiti Kiriji Ikogosi Oke~Ona',
  'CA':
    'Lagos Ibadan Abeokuta Ogbomosho Osogbo Akure Ondo Iseyin Saki Sagamu Iwo Ede Ikirun Ikeja '
    'Ilorin Oshun Ogun Ado-Ekiti Ilesa Ikire',
  'CL':
    'Moremi Efunsetan~Aniwura Funmilayo~Ransome-Kuti Obafemi~Awolowo Ajayi~Crowther Herbert~Macaulay '
    'Wole~Soyinka Fela~Kuti Hubert~Ogunde Ogedengbe Kurunmi Afonja Latosisa Madam~Tinubu '
    'Samuel~Johnson',
  'harbours':
    'Badagry Epe Apapa Lekki Ikorodu Ilaje Mahin Okitipupa Itebu Ajase Ode~Irele',
  'themes': {
    'instruments': 'Bata Dundun Gangan Sekere Agogo Omele Aro Igbin',
  },
 },

 'korean': {
  'given_m':
    'Minjun Seojun Jiho Hyunwoo Jaewon Sungmin Donghyun Joonho Taeyang Youngho Jinwoo Seunghyun '
    'Minho Woojin Kangdae Hyungseok Jihun Sangwoo Junghoon Daeho Byunghun Chulsoo Yongsik Gitae '
    'Seokjin Haewon Doyun Junseo Eunwoo Hajun Siwoo Kyungsoo Hyunjin Taemin Jaehyun',
  'given_f':
    'Seoyeon Jiwoo Minseo Haeun Subin Yejin Eunji Sooah Hyejin Mirae Daeun Yuna Jiyeon Nari Bora Hana',
  'short_m': 'Jiho Joon Minho Woojin Dohyun Hajun Siwoo Jinwoo',
  'short_f': 'Yuna Hana Nari Bora Eunji Sua Jiwoo Miyeon',
  'surnames':
    'Kim Lee Park Choi Jung Kang Cho Yoon Jang Lim Han Oh Seo Shin Kwon Hwang Ahn Song Yoo Hong '
    'Jeon Ko Moon Yang Son Bae Baek Heo Nam Sim Noh Ha Kwak Sung Cha Joo Woo Gu Na Min Jin Ji Ma '
    'Gil Yeon Wi Pyo Myeong Ki Ban Wang Geum Ok Bang Gong Seol Eom Tak Do Dong Hyeon Pi Yu',
  'BB':
    'Joseon Goryeo Silla Baekje Goguryeo Baekdu Halla Seorak Jiri Taebaek Geumgang Myeongnyang '
    'Hansan Noryang Haengju Changdeok Gyeongbok Hwaseong',
  'CA':
    'Seoul Busan Incheon Daegu Daejeon Gwangju Ulsan Suwon Jeonju Gyeongju Chuncheon Gangneung '
    'Jinju Mokpo Pohang Cheongju Andong Gaeseong Pyongyang Hamhung Han Nakdong Yalu Geum Imjin',
  'CL':
    'Yi~Sun-sin Sejong Jang~Yeong-sil Heo~Jun Jeong~Yak-yong Shin~Saimdang Yu~Gwan-sun Kim~Yu-sin '
    'Eulji~Mundeok Gwanggaeto Gang~Gam-chan Yi~Hwang Yi~I Hwang~Jini Heo~Nanseolheon Yun~Dong-ju',
  'harbours':
    'Masan Yeosu Gunsan Donghae Sokcho Tongyeong Wonsan Hungnam Mukho Jemulpo Chongjin Nampo Haeju',
  'themes': {
    'trees': 'Sonamu Daenamu Eunhaeng Beotnamu Gamnamu Bamnamu Daechu',
  },
 },

 'scottish': {
  'given_m':
    'Angus Alasdair Callum Duncan Fergus Hamish Iain Lachlan Malcolm Murdo Ruairidh Struan Torquil '
    'Alistair Douglas Gregor Kenneth Neil Ross Euan Fraser Gordon Donald Ewan Finlay Archibald Rory '
    'Magnus Niall Dougal Cameron Bruce Kerr',
  'given_f':
    'Morag Isla Fiona Catriona Ailsa Mairi Eilidh Kirsty Shona Elspeth Flora Mhairi Una Ishbel Jean',
  'short_m': 'Ian Rory Neil Ewan Ross Gus Don Fin Alec',
  'short_f': 'Isla Una Mairi Jean Flora Kirsty Nell Ailsa',
  'surnames':
    'MacDonald Campbell Stewart Murray Fraser Cameron MacKenzie MacLeod Gordon Grant Ross Sinclair '
    'Ogilvie Lindsay Douglas Hamilton Buchanan MacGregor MacKay MacLean MacNeil Menzies Robertson '
    'Drummond Maxwell Munro Forbes Gunn Kerr Scott Elliot Armstrong Johnstone Graham Bruce Wallace '
    'Carnegie Erskine Kennedy Cunningham Hay Leslie Napier Ramsay Rutherford Urquhart Matheson '
    'MacMillan MacIntosh MacPherson MacRae Ferguson Boyd Home Lamont Morrison Nicolson Anderson '
    'Henderson Mitchell',
  'BB':
    'Caledonia Alba Ben~Nevis Ben~Lomond Cairngorm Bannockburn Stirling~Bridge Largs Holyrood '
    'Dunnottar Scone Hebrides Orkney Skye',
  'CA':
    'Edinburgh Glasgow Aberdeen Dundee Inverness Perth Stirling Dunfermline Paisley Ayr Kilmarnock '
    'Elgin Oban Fort~William Kirkcaldy Dumfries Galloway Lothian Clyde Tay Spey Tweed Forth',
  'CL':
    'Wallace Robert~the~Bruce Robert~Burns Walter~Scott James~Watt Adam~Smith David~Hume '
    'Alexander~Fleming Flora~MacDonald Mary~Slessor John~Paul~Jones Thomas~Telford Andrew~Carnegie '
    'Lord~Cochrane',
  'harbours':
    'Leith Greenock Rosyth Scapa~Flow Invergordon Lerwick Stornoway Kirkwall Peterhead Ullapool '
    'Troon Granton',
  'themes': {
    'trees': 'Rowan Birch Oak Hazel Alder Elm Yew Holly Willow Pine Aspen Hawthorn',
  },
 },

 'brazilian': {
  'given_m':
    'Joao Pedro Lucas Gabriel Rafael Mateus Gustavo Felipe Carlos Eduardo Rodrigo Thiago Bruno '
    'Diego Leandro Marcelo Fernando Ricardo Paulo Antonio Jose Luiz Henrique Caio Vinicius Renato '
    'Sergio Fabio Murilo Otavio Anderson Caua',
  'given_f':
    'Maria Ana Beatriz Juliana Camila Fernanda Luciana Mariana Larissa Patricia Aline Carolina '
    'Renata Tatiana',
  'short_m': 'Beto Dudu Zeca Juca Edu Tiago Caio Rui Pedro',
  'short_f': 'Ana Bia Duda Cacau Nina Mari Lu',
  'surnames':
    'Silva Santos Oliveira Souza Rodrigues Ferreira Alves Pereira Lima Gomes Costa Ribeiro Martins '
    'Carvalho Almeida Lopes Soares Fernandes Vieira Barbosa Rocha Dias Nascimento Andrade Moreira '
    'Nunes Marques Machado Mendes Freitas Cardoso Ramos Goncalves Santana Teixeira Araujo Pinto '
    'Moura Cavalcanti Castro Campos Correia Azevedo Monteiro Barros Medeiros Siqueira Borges '
    'Guimaraes Tavares Bezerra Leite Miranda Duarte Melo Fonseca Xavier Rezende Coelho Pires '
    'Batista Amaral Franco',
  'BB':
    'Brasil Amazonas Pantanal Iguacu Corcovado Guararapes Palmares Neblina Itatiaia Mantiqueira '
    'Pao~de~Acucar Riachuelo Cerrado Caatinga Serra~do~Mar',
  'CA':
    'Rio~de~Janeiro Sao~Paulo Salvador Recife Fortaleza Belem Manaus Curitiba Porto~Alegre Brasilia '
    'Goiania Olinda Ouro~Preto Natal Maceio Florianopolis Vitoria Cuiaba Teresina Sao~Luis Campinas '
    'Parana Tocantins Madeira',
  'CL':
    'Tamandare Barroso Tiradentes Zumbi Dandara Santos-Dumont Machado~de~Assis Villa-Lobos '
    'Oswaldo~Cruz Rui~Barbosa Jose~Bonifacio Princesa~Isabel Joaquim~Nabuco Cecilia~Meireles '
    'Rondon Carlos~Gomes',
  'harbours':
    'Santos Paranagua Rio~Grande Itajai Suape Ilheus Paraty Angra~dos~Reis Cabo~Frio Aratu Tubarao '
    'Sepetiba Macapa Porto~Seguro',
  'themes': {
    'beasts': 'Onca Capivara Tamandua Tatu Anta Boto Sucuri Jacare Guara Mico',
  },
 },

 'mongolian': {
  'given_m':
    'Batbayar Enkhbat Ganbaatar Naranbaatar Temuulen Tsogt Munkhbat Tumur Bayar Dorj Bold Altan '
    'Batsukh Gantulga Amar Bilguun Davaa Nergui Tuvshin Zorigt Ganzorig Baatar Dashzeveg Erdenebat '
    'Lkhagva Tsend Sodnom Batmunkh Byambaa Gerel Khishig Otgonbayar Sukh',
  'given_f':
    'Bolormaa Narantsetseg Oyuun Sarnai Altantsetseg Enkhtuya Khulan Odgerel Tsetseg Solongo Uyanga '
    'Munkhtsetseg Saran Ariunaa Nomin',
  'short_m': 'Bat Bold Amar Tumur Dorj Tsogt Baatar Bayar',
  'short_f': 'Saran Khulan Nomin Sarnai Tuya Oyun',
  'surnames':
    'Borjigin Khorchin Baarin Jalair Uriankhai Khalkha Durbed Oirat Torghut Khoshut Buryat Zakhchin '
    'Barga Tumed Naiman Merkit Kereid Tayichiud Khongirad Mangud Besud Dungid Olkhonud Arulad '
    'Jajirad Kiyat Yisut Darligin Choros Khoid Barlas Suldus Arlad Menggut Tatar Sakhait Bayaud '
    'Telengit Dzungar Chakhar Ordos Abaga Aohan Khuuchid Uzemchin Sunid Jarud Khishigten Gorlos '
    'Noyon Taiji Beile Beise Darkhan Bagatur Mergen Setsen Tusheet Zasag Janjin Khuntaiji Jinong '
    'Tayisi Ikires',
  'BB':
    'Mongolia Altai Khangai Khentii Gobi Khovsgol Karakorum Yuan Kalka Mohi Shangdu Khalkhin~Gol '
    'Sayan',
  'CA':
    'Ulaanbaatar Darkhan Erdenet Choibalsan Khovd Ulaangom Mandalgovi Sainshand Dalanzadgad Murun '
    'Bayankhongor Arvaikheer Tsetserleg Olgii Zuunmod Orkhon Selenge Tuul Kherlen Onon',
  'CL':
    'Sukhbaatar Kublai Hoelun Borte Subutai Jebe Mukhali Mandukhai Dayan~Khan Natsagdorj Rinchen '
    'Tolui Ogedei Jamukha Khasar',
  'harbours':
    'Khatgal Khankh Khyargas Uvs Achit Buir Terkhiin Ugii Orog Telmen Khar-Us Sangiin~Dalai',
  'themes': {
    'beasts': 'Arslan Bars Chono Irbis Khulan Takhi Argali Buga',
  },
 },
}

PERSONAS = {

 'tayabas_a': {
  'power': 'Tayabas',
  'title': 'Tayabas A, The Fiddle-and-Drum Commonwealth',
  'leader': "Gobernador Rafael 'Paeng' Dimasalang",
  'root': 'filipino',
  'extras': ['hungarian', 'yoruba'],
  'dd_theme': 'instruments',
  'fused_given_m':
    'Laszlon Istvano Zoltano Gaboran Tiborin Belasco Tundero Femiano Segundo Bayoran Adeyemo '
    'Kunlero Dayomar Jidenor Rafayemi Miklosan Andrasco Gergelio Karolito Balazar Jandrian',
  'fused_given_f':
    'Katalina Zsofiana Ilonita Yetunde Folakita Marisol Rekayemi Judita Esterola Adenika',
  'fused_surnames':
    'De~Kovacs Dela~Nagy Dela~Toth Delos~Balogh Szaboyemi Ogunvarga Adeszabo Kovacsyemi Toth~Reyes '
    'Santos~Nagy Varga~Cruz Molnar~Bello Farkas~Alabi Bautista~Szabo Cruz~Farkas',
  'fused_left':
    'Kovac Nagy Szab Varg Molnar Farkas Balog Takac Torok Kiss Garc Ramir Mend Santi Bautis Villan '
    'Ogun Ade Ola Bam Alab',
  'fused_right': 'ez ano ales ova ini eke ar ayo',
  'fused_given_left': 'Laz Tib Zol Gab Bel Imr Seg Tund Fem Bay Day Kun Raf Mig Ram Jos Ton Isa',
  'fused_given_right': 'o an ino ero ito ade ayo ando',
 },

 'tayabas_b': {
  'power': 'Tayabas',
  'title': 'Tayabas B, The Clan Federation',
  'leader': 'Gobernador Don Esteban Kang-Villar',
  'root': 'filipino',
  'extras': ['korean', 'scottish'],
  'dd_theme': 'trees',
  'fused_given_m':
    'Kangus Dongald Minrory Seoneil Taeduncan Woomalcom Hyunlach Sungordon Jinhamish Junfergus '
    'Jaedonal Hanangus Sooneil Dohyunroy Gilmalcom Leeroy Kimcallum Hoduncan Wooneil Yoonroy '
    'Jikenneth',
  'fused_given_f':
    'Eunisla Seoflora Soomairi Haeunell Yunaisla Jimorag Bokflora Sunmorag',
  'fused_surnames':
    'MacKim MacPark MacChoi MacShin MacLim MacHan MacSeo MacJang MacKwon Kimgregor Parkmuir '
    'Villakim Delapark Choimore Kangmuir',
  'fused_left':
    'Kim Park Choi Jung Kang Cho Yoon Jang Lim Han Seo Shin Kwon Hwang Ahn Song Villa Delos Santo '
    'Reyes Bauti Garcia',
  'fused_right': 'mac more muir son craig ford ton lan',
  'fused_given_left': 'Min Jun Dong Jae Tae Woo Hyun Sung Jin Hoo Seo Ho',
  'fused_given_right': 'angus duncan donald roy neil craig hamish gordon lach',
 },

 'tayabas_c': {
  'power': 'Tayabas',
  'title': 'Tayabas C, The Frontier Captaincy',
  'leader': "Capitan-General Sonny 'Tigre' Batbold-Alcantara",
  'root': 'filipino',
  'extras': ['brazilian', 'mongolian'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Batiago Bayarito Tumurito Bolduardo Dorjinho Amarinho Batrico Tsogtino Baatarico Davaldo '
    'Zorigto Ganbato Tuvshino Rafabat Pedrobat Luizbold Caiobat Tiagobat Enkhrico Altandro '
    'Nergito Batmarco Marcobat',
  'fused_given_f':
    'Saranita Khulanita Nominara Sarnaela Oyuniara Solonguita Marisaran Anasarnai',
  'fused_surnames':
    'Batsilva Khanalves Tumursantos Bolsouza Dorjalves Amarlima Bayarcosta Sukhsilva Altanrocha '
    'Nergomes Gantulgores Kharsilva Santos~Noyon Silva~Noyon Costa~Taiji',
  'fused_left':
    'Bat Bold Bayar Tumur Dorj Amar Altan Ganbat Davaa Zorig Tsogt Sukh Erden Enkh Naran Tuvshin '
    'Silv Alm Cost Ribe Sant Garc',
  'fused_right': 'inho es eiro ada ez ola ante',
  'fused_given_left': 'Bat Bold Bayar Tumur Dorj Amar Altan Ganbat Zorig Tsogt Davaa Ped Joa Luiz Caio Marc Ric Raf',
  'fused_given_right': 'o ino inho aldo ito ico',
 },
}
