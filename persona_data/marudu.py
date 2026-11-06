"""Greater Marudu (root: Bruneian). Natuna, the greater half.

Persona A, The Ancestor Claim      (+ Mandinka, Icelandic)
Persona B, The Gold-Stool Court    (+ Ashanti, Chinese)
Persona C, The Orators' Court      (+ Greek, Punjabi)

Bruneian and Chinese officers come from `officer_names`; their ship names are
written below. Mandinka, Icelandic, Ashanti, Greek and Punjabi are new.
"""

CULTURES = {

 'bruneian': {
  'officers': 'bruneian',
  'BB':
    'Brunei~Darussalam Kinabalu Teluk~Marudu Borneo Bolkiah Kota~Batu Mulu Trusmadi Tambuyukon Poni '
    'Kinabatangan Nurul~Iman Kerajaan~Brunei Temburong',
  'CA':
    'Bandar~Seri~Begawan Kuala~Belait Tutong Muara Kota~Kinabalu Sandakan Tawau Keningau Kudat '
    'Lahad~Datu Papar Beaufort Labuan Limbang Miri Kuching Sibu Bintulu Sipitang',
  'CL':
    'Nakhoda~Ragam Awang~Alak~Betatar Abdul~Kahar Sharif~Ali Saiful~Rijal Mat~Salleh Ontoros~Antanum '
    'Rentap Rosli~Dhobi Omar~Ali~Saifuddien Hashim~Jalilul~Alam Muhammad~Hasan',
  'harbours':
    'Semporna Kunak Kuala~Penyu Menumbok Pitas Tanjung~Aru Jesselton Bangar Lumut Seria Kuala~Baram '
    'Tanjung~Batu Mukah',
  'themes': {
    'beasts': 'Harimau Gajah Buaya Enggang Badak Rusa Beruang Tenggiling',
    'drums': 'Gendang Gong Tawak Kompang Rebana Bedug',
    'virtues': 'Setia Berani Adil Bijak Hormat Taat Jujur Sabar Murni Mulia',
  },
 },

 'mandinka': {
  'given_m':
    'Lamin Musa Sidi Modou Bakary Sulayman Demba Famara Ousman Ebrima Mamadou Alieu Yahya Kemo Karamo '
    'Sheriff Kebba Landing Dawda Ismaila Omar Pa Burama Saikou Babucarr Fode Sekou Brima Buba Jarra '
    'Fakoli Sunkaru',
  'given_f':
    'Fatou Aminata Isatou Binta Mariama Awa Jainaba Kadijatou Haddy Nyima Sainabou Fanta Sira Kumba '
    'Sokna Tida Olimata',
  'short_m': 'Pa Buba Demba Lamin Musa Sidi Kebba Karamo Omar Brima',
  'short_f': 'Awa Fatou Binta Haddy Fanta Sira Nyima Kumba',
  'surnames':
    'Keita Camara Jallow Sanneh Touray Jobe Sonko Darboe Njie Jawara Conteh Kanteh Sillah Bojang '
    'Ceesay Jammeh Colley Drammeh Fofana Dibba Badjie Bah Barrow Cham Fatty Gaye Gibba Jabbie Jatta '
    'Jarju Jaiteh Kinteh Kuyateh Manneh Marong Minteh Sagnia Samateh Saidy Sambou Saho Sanyang Sarr '
    'Sawaneh Senghore Sisawo Sowe Sisse Suso Tamba Trawally Waggeh Mendy Danso Dampha Janneh Jammeh '
    'Kassama Kujabi Bayo Badjan Konteh',
  'BB':
    'Mali Manden Kaabu Kangaba Niani Kirina Kurukan~Fuga Bambuk Wuli Niumi Mandinka Mansaya Bure',
  'CA':
    'Bamako Banjul Kankan Siguiri Kayes Segou Kita Brikama Farafenni Janjanbureh Kolda Sedhiou '
    'Gambia Niger Faleme',
  'CL':
    'Sundiata~Keita Sogolon~Kedjou Balla~Fasseke Fakoli~Koroma Mansa~Musa Mansa~Sulayman Abubakari~II '
    'Kunta~Kinte Kankou~Musa Tiramakhan~Traore Dawda~Jawara Nana~Triban',
  'harbours':
    'Albreda Juffureh Bathurst Kartong Tendaba Kuntaur Bintang Barra Gunjur Bakau Ziguinchor Cacheu',
  'themes': {
    'beasts': 'Jata Jara Sama Bamba',
    'drums': 'Jembe Dununba Sangban Kenkeni',
  },
 },

 'icelandic': {
  'given_m':
    'Jon Gudmundur Sigurdur Olafur Magnus Einar Gunnar Bjorn Thor Karl Haraldur Hjalmar Ingvar '
    'Kristjan Palmi Runar Snorri Stefan Sveinn Thorvaldur Valdimar Arni Baldur Egill Eirikur Finnur '
    'Halldor Helgi Jakob Leifur Orn Ragnar Sindri',
  'given_f':
    'Gudrun Sigridur Helga Katrin Margret Anna Kristin Ingibjorg Johanna Solveig Thora Vigdis Audur '
    'Ragnheidur Hallgerdur Asa',
  'short_m': 'Jon Orn Karl Bjorn Thor Egill Arni Helgi Finnur Einar',
  'short_f': 'Anna Thora Helga Asa Eva Ida Sif Una',
  'surnames':
    'Jonsson Gudmundsson Sigurdsson Olafsson Magnusson Einarsson Gunnarsson Bjornsson Thorsson '
    'Hallgrimsson Stefansson Kristjansson Haraldsson Arnason Helgason Palsson Petursson Ragnarsson '
    'Sveinsson Eiriksson Johannsson Karlsson Halldorsson Egilsson Snorrason Thorvaldsson '
    'Valdimarsson Baldursson Eyjolfsson Ingvarsson Finnsson Runarsson Sigfusson Skulason Bragason '
    'Brynjolfsson Jakobsson Andresson Benediktsson Axelsson Vilhjalmsson Hjaltason Gislason '
    'Hafsteinsson Hauksson Hordarson Ingason Kolbeinsson Larusson Leifsson Njalsson Oddsson '
    'Orlygsson Ottarsson Ormsson Steinsson Thorgilsson Thordarson Bergsson Gretarsson Sturluson',
  'BB':
    'Island Althing Thingvellir Hekla Katla Vatnajokull Snaefellsjokull Herdubreid Askja Surtsey '
    'Eyjafjallajokull Hofsjokull Langjokull',
  'CA':
    'Reykjavik Akureyri Isafjordur Seydisfjordur Husavik Hafnarfjordur Keflavik Selfoss Egilsstadir '
    'Borgarnes Vik Siglufjordur Stykkisholmur Holar Skalholt Thjorsa Olfusa Hvita',
  'CL':
    'Ingolfur~Arnarson Leifur~Eiriksson Snorri~Sturluson Egill~Skallagrimsson '
    'Gudrid~Thorbjarnardottir Jon~Sigurdsson Halldor~Laxness Hallgrimur~Petursson '
    'Thorfinnur~Karlsefni Audur~Djupudga Vigdis~Finnbogadottir Ari~Thorgilsson Jon~Arason '
    'Bjarni~Herjolfsson',
  'harbours':
    'Grindavik Vestmannaeyjar Eskifjordur Neskaupstadur Hofn Patreksfjordur Grundarfjordur Olafsvik '
    'Dalvik Raufarhofn Thorlakshofn Grimsey',
  'themes': {
    'beasts': 'Ulfur Bjorn Orn Refur Hvalur Hreindyr Falki Selur Hrutur',
  },
 },

 'ashanti': {
  'given_m':
    'Kwame Kofi Kwasi Kwadwo Kwabena Yaw Kwaku Akwasi Kojo Kobina Kweku Fiifi Osei Opoku Agyeman '
    'Nana Baffour Ofori Boakye Asare Appiah Kyei Amoako Yeboah Ansah Gyasi Frimpong Owusu Darko '
    'Boadu Poku Antwi Danso Ampofo',
  'given_f':
    'Akosua Adwoa Abena Akua Yaa Afua Ama Efua Esi Adjoa Araba Abenaa Maame Serwaa Pokua Konadu',
  'short_m': 'Kofi Kojo Yaw Kwesi Kweku Fiifi Osei Kwame Kwasi Poku',
  'short_f': 'Ama Esi Yaa Efua Abena Akua Afua Araba',
  'surnames':
    'Mensah Owusu Boateng Asante Appiah Agyemang Ofori Boakye Osei Amoah Asare Frimpong Gyamfi '
    'Danquah Adjei Amponsah Antwi Badu Bonsu Darko Donkor Duah Fosu Gyasi Kyei Manu Nkansah Nyarko '
    'Opoku Oppong Poku Quaye Sarpong Tawiah Twum Yeboah Ansah Amankwah Agyei Acheampong Addo Aidoo '
    'Amoako Anokye Aning Atta Baah Boadi Bempah Dankwa Essien Fordjour Gyan Kufuor Kwarteng Larbi '
    'Minta Nti Obeng Okyere Prempeh Sakyi Sefa Tutu Wiredu Yamoah Ampadu Annan Afriyie Ankrah',
  'BB':
    'Asanteman Sika~Dwa Manhyia Feyiase Katamanso Atewa Kwahu Adansi Denkyira Akwamu Bonoman Odwira',
  'CA':
    'Kumasi Accra Tamale Sunyani Koforidua Obuasi Techiman Mampong Konongo Ejisu Bekwai Offinso '
    'Nkawkaw Tarkwa Volta Pra Tano Offin',
  'CL':
    'Osei~Tutu Okomfo~Anokye Opoku~Ware Yaa~Asantewaa Prempeh~I Kwame~Nkrumah Kofi~Annan Ephraim~Amu '
    'Efua~Sutherland Kwegyir~Aggrey Osei~Bonsu Ama~Ata~Aidoo Kofi~Busia Osei~Kwadwo',
  'harbours':
    'Takoradi Tema Elmina Cape~Coast Axim Winneba Sekondi Keta Anomabo Shama Dixcove Apam',
  'themes': {
    'drums': 'Atumpan Fontomfrom Apentemma Kete Mpintin Dawuro Petia Donno',
  },
 },

 'chinese': {
  'officers': 'chinese',
  'BB':
    'Zhonghua Kunlun Huangshan Han Tang Ming Song Zijincheng Changcheng Chibi Qin Liangzhu Qinling',
  'CA':
    'Beijing Nanjing Shanghai Xian Luoyang Hangzhou Suzhou Chengdu Guangzhou Wuhan Chongqing Kaifeng '
    'Yangtze Huanghe Zhujiang Guilin Kunming Fuzhou',
  'CL':
    'Zheng~He Zhuge~Liang Yue~Fei Qi~Jiguang Li~Bai Du~Fu Su~Shi Sima~Qian Zu~Chongzhi Zhang~Heng '
    'Qiu~Jin Li~Qingzhao Liu~Hui Lin~Zexu Shen~Kuo Wang~Zhenyi',
  'harbours':
    'Xiamen Quanzhou Ningbo Qingdao Dalian Shantou Zhanjiang Haikou Wenzhou Zhoushan Yantai Weihai',
  'themes': {
    'drums': 'Tonggu Zhonggu Taigu Bangu Paigu Jiegu',
  },
 },

 'greek': {
  'given_m':
    'Georgios Dimitrios Nikolaos Konstantinos Ioannis Panagiotis Christos Vasilis Alexandros Stavros '
    'Theodoros Michalis Spyros Giorgos Yannis Kostas Nikos Thanasis Manolis Lefteris Andreas Petros '
    'Pavlos Stelios Antonis Haris Sotiris Apostolos Aristotelis Periklis Odysseas Themis Evangelos '
    'Kyriakos',
  'given_f':
    'Maria Eleni Katerina Georgia Sofia Ioanna Dimitra Anastasia Vasiliki Christina Despina Angeliki '
    'Evgenia Zoe Eirini Athina Penelope',
  'short_m': 'Nikos Kostas Yannis Giorgos Takis Stelios Haris Themis Petros Manos',
  'short_f': 'Zoe Eleni Rena Roula Lena Nena Voula Eva',
  'surnames':
    'Papadopoulos Georgiou Nikolaou Dimitriou Pappas Karagiannis Vasileiou Konstantinou Ioannou '
    'Alexiou Papadakis Stavrou Kyriakou Antoniou Makris Mavros Leventis Oikonomou Vlachos Kalogeras '
    'Theodorou Michailidis Petrou Papanikolaou Karras Galanis Zervas Zografos Laskaris Kokkinos '
    'Lambrou Marinos Nikolaidis Pavlidis Panagiotou Sakellariou Souliotis Tsakiris Voulgaris '
    'Xenakis Anagnostou Andreou Apostolou Bakas Bouras Chatzis Christodoulou Daskalakis Diamantis '
    'Economou Fotiou Gerakis Iliopoulos Kostopoulos Louizos Margaritis Metaxas Mitsotakis Moraitis '
    'Pantazis Rallis Samaras Spiliotis Tzanakis',
  'BB':
    'Hellas Olympus Marathon Salamis Thermopylae Plataea Parthenon Acropolis Mycenae Knossos Navarino '
    'Byzantium Macedon Delphi',
  'CA':
    'Athens Sparta Thebes Corinth Thessaloniki Patras Heraklion Larissa Ioannina Volos Kalamata '
    'Chania Argos Olympia Epirus Thessaly Attica Peloponnese',
  'CL':
    'Themistocles Pericles Leonidas Aristotle Sappho Archimedes Hypatia Konstantinos~Kanaris '
    'Andreas~Miaoulis Laskarina~Bouboulina Theodoros~Kolokotronis Eleftherios~Venizelos '
    'Nikos~Kazantzakis Constantine~Cavafy',
  'harbours':
    'Piraeus Nafplio Kavala Mytilene Hermoupolis Souda Rhodes Corfu Spetses Hydra Salamina Gytheio '
    'Monemvasia',
  'themes': {
    'virtues': 'Arete Sophia Dike Eirene Eunomia Nike Philia Sophrosyne Andreia Aletheia',
  },
 },

 'punjabi': {
  'given_m':
    'Gurpreet Harjit Amarjit Balwinder Jaswinder Manpreet Surinder Rajinder Kuldeep Davinder Gurdev '
    'Tarlochan Baljit Jagdev Ranjit Sukhdev Mohinder Charanjit Hardev Karamjit Parminder Navjot '
    'Inderjit Satnam Iqbal Tariq Imran Aslam Javed Nawaz Rashid Zafar',
  'given_f':
    'Harpreet Gurpreet Manjit Simran Jasleen Amrit Kiran Navneet Paramjit Rajwant Sukhwinder '
    'Baljinder Mehnaz Nasreen Surinder Jaspal',
  'short_m': 'Raj Pal Dev Sat Iqbal Tariq Imran Javed Aslam Jas',
  'short_f': 'Kiran Amrit Nur Zeba Simran Preet',
  'surnames':
    'Singh Gill Sandhu Sidhu Dhillon Grewal Bajwa Cheema Randhawa Virk Sekhon Brar Aulakh Bhullar '
    'Chahal Johal Mann Pannu Toor Waraich Gondal Chattha Kang Dosanjh Khaira Bains Atwal Sohal Samra '
    'Jandu Ahluwalia Bedi Sodhi Anand Arora Bhatia Chopra Kapoor Khanna Malhotra Mehra Sethi Sahni '
    'Taneja Oberoi Walia Kohli Dhawan Puri Saini Rana Tiwana Noon Daultana Ranjha Butt Mirza '
    'Chaudhry Malik Bhatti Sandhawalia Majithia Atariwala',
  'BB':
    'Punjab Panjnad Harappa Taxila Lahore~Durbar Shalimar Rohtas Chillianwala Sobraon Aliwal '
    'Sheesh~Mahal Pir~Panjal Siwalik',
  'CA':
    'Lahore Amritsar Ludhiana Jalandhar Patiala Faisalabad Multan Rawalpindi Gujranwala Sialkot '
    'Jhelum Chenab Ravi Sutlej Beas Bathinda Sargodha Bahawalpur Ambala Chandigarh',
  'CL':
    'Maharaja~Ranjit~Singh Bulleh~Shah Waris~Shah Bhagat~Singh Lala~Lajpat~Rai Hari~Singh~Nalwa '
    'Dulla~Bhatti Faiz~Ahmed~Faiz Allama~Iqbal Amrita~Pritam Amrita~Sher-Gil Noor~Jehan Jind~Kaur '
    'Mai~Bhago Raja~Porus',
  'harbours':
    'Karachi Gwadar Pasni Ormara Keti~Bandar Kandla Mundra Okha Veraval Porbandar Vancouver '
    'Southampton',
  'themes': {
    'virtues': 'Himmat Seva Sidak Santokh Nimrata Daya Insaf Sabr',
  },
 },
}

PERSONAS = {

 'marudu_a': {
  'power': 'Greater Marudu',
  'title': 'Greater Marudu A, The Ancestor Claim',
  'leader': 'Sultan Hamzah Keita',
  'root': 'bruneian',
  'extras': ['mandinka', 'icelandic'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Ahmadur Hasanur Kamalur Idrisur Ismailur Yusufur Harunur Salehur Zainur Rahimur Omarbjorn '
    'Laminulf Musaulf Sidiulf Bakarulf Dembaulf Lamindur Musadur Hamzaulf Alibjorn Zainulf Omarulf',
  'fused_given_f':
    'Nurdis Aisadis Sitidis Salmadis Hawadis Rukiadis Aminadis Fatimdis Halimadis Zainabdis',
  'fused_surnames':
    'Keitaberg Camaradal Jobevik Sonkones Tourayfjord Marududal Tutongvik Belaitsson Kinabalberg '
    'Bruneidal Jawaravik Darboenes Jallowberg Sannehdal',
  'fused_left':
    'Keita Camara Jobe Sonko Touray Marudu Tutong Belait Muara Limbang Kudat Sandakan Kinabal '
    'Brunei Temburong Jawara Darboe Jallow Sanneh Njie Bolkiah',
  'fused_right': 'sson dal berg vik nes fjord',
  'fused_given_left': 'Ahmad Hasan Kamal Idris Yusuf Harun Saleh Zain Omar Lamin Musa Sidi Demba Bakar Hamza Ali',
  'fused_given_right': 'ur ulf bjorn dur',
 },

 'marudu_b': {
  'power': 'Greater Marudu',
  'title': 'Greater Marudu B, The Gold-Stool Court',
  'leader': 'Dowager Sultanah Yaa Mei, regent for the boy-sultan',
  'root': 'bruneian',
  'extras': ['ashanti', 'chinese'],
  'dd_theme': 'drums',
  'fused_given_m':
    'Kofiomar Kofihasan Kwamali Kwasiali Kojosaleh Kojoidris Yawomar Yawidris Weikofi Weiomar '
    'Weihasan Mingkofi Mingomar Junkofi Junomar Haokojo Haoyaw Linkwesi Linomar Chenyaw Chenomar',
  'fused_given_f':
    'Yaamei Amamei Abenmei Akuamei Esimei Amalan Yaalan Adwolan Sitimei Nurmei Aishamei',
  'fused_surnames':
    'Mensahlim Owusuwong Boatenglee Asantechan Appiahtan Oseiliu Frimpongtan Darkowong Nkrumahlee '
    'Kyeilim Sarpongchen Ansahlee',
  'fused_left':
    'Mensah Owusu Boaten Asante Appiah Ofori Osei Frimpong Darko Kyei Sarpong Ansah Boakye Manu '
    'Opoku Yeboah Brunei Marudu Tutong Belait',
  'fused_right': 'lim wong lee chan tan liu chen lau',
  'fused_given_left': 'Kofi Kwame Kojo Yaw Kwasi Ming Wei Jun Hao Lin Chen Tai',
  'fused_given_right': 'ali omar hasan idris yusuf amin saleh',
 },

 'marudu_c': {
  'power': 'Greater Marudu',
  'title': "Greater Marudu C, The Orators' Court",
  'leader': 'Sultan Hassan Kyriakos',
  'root': 'bruneian',
  'extras': ['greek', 'punjabi'],
  'dd_theme': 'virtues',
  'fused_given_m':
    'Ahmadios Yusufios Omarios Hasanios Idrisios Salehios Nikojit Kostajit Yannijit Theojit Dimijit '
    'Petrojit Stavrojit Alexjit Takisjit Nikodev Kostadev Theodev Yannidev Nikopal Kostapal Panjit',
  'fused_given_f':
    'Elenpreet Zoepreet Anapreet Maripreet Evapreet Sitieleni Nurzoe Aminazoe',
  'fused_surnames':
    'Papagill Papasandhu Karagill Makrasidhu Vlachsingh Marudugill Belaitsingh Kinabagrewal '
    'Zervasbrar Mavrodhillon Leventsingh Kalogill',
  'fused_left':
    'Papa Kara Makra Levent Vlach Marudu Belait Tutong Kinabal Muara Zervas Kalo Mavro Spilio '
    'Laskar',
  'fused_right': 'gill singh sandhu bajwa dhillon grewal cheema virk toor brar sidhu',
  'fused_given_left': 'Nik Kost Yann Theo Dimi Petro Stavro Alex Taki',
  'fused_given_right': 'jit dev pal ios din',
 },
}
