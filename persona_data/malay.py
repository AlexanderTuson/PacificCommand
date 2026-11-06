"""The Malay Sultanate (root: Malay). Dumaguete, the senior court.

Persona A, The Contract Empire           (+ Italian, Gujarati)    spices
Persona B, The Astronomers' Court        (+ Persian, Sinhala)     stars
Persona C, The Mint-Tea Sultanate        (+ Finnish, Moroccan)    waves

Malay and Sinhala officers come from `officer_names`; their ship names are
written below. Italian, Gujarati, Persian, Finnish and Moroccan are new.
"""

CULTURES = {

 'malay': {
  'officers': 'malay',
  'BB':
    'Melaka Sriwijaya Malayu Pagaruyung Langkasuka Nusantara Alam~Melayu Gunung~Ledang Gunung~Tahan '
    'Bukit~Seguntang Muara~Takus Istana~Maimun Johor~Lama Kedah~Tua',
  'CA':
    'Kuala~Lumpur Johor~Bahru Kuching Kuantan Alor~Setar Ipoh Seremban Palembang Jambi Pekanbaru Medan '
    'Pontianak Pahang Perak Selangor Terengganu Kedah Muar Kampar Siak Indragiri Batanghari Musi',
  'CL':
    'Hang~Tuah Hang~Jebat Hang~Kasturi Hang~Lekir Hang~Li~Po Tun~Perak Tun~Mutahir Tun~Teja Tun~Fatimah '
    'Parameswara Mansur~Shah Tun~Sri~Lanang Raja~Ali~Haji Abdullah~Munshi Zaba Raja~Haji~Fisabilillah',
  'harbours':
    'Penang Singapura Port~Dickson Lumut Kuala~Selangor Kuala~Terengganu Batu~Pahat Tanjung~Pinang '
    'Dumai Belawan Tanjung~Balai Kuala~Kedah Pangkor Labuan Sandakan',
  'themes': {
    'spices': 'Lada Cengkih Pala Kunyit Jahe Kapulaga Ketumbar Jintan Serai Kemukus',
    'stars': 'Kejora Belantik Kartika Pari Johar Kemukus Zuhrah Utarid Musytari Zuhal',
    'waves': 'Ombak Gelombang Alun Riak Pasang Surut Buih Ribut',
  },
 },

 'italian': {
  'given_m':
    'Giovanni Marco Luca Matteo Paolo Alessandro Lorenzo Francesco Giuseppe Antonio Carlo Stefano Andrea '
    'Giorgio Roberto Enrico Vittorio Massimo Federico Fabio Davide Riccardo Pietro Tommaso Emilio '
    'Gabriele Sergio Claudio Aldo Bruno Franco Mario Dario Ettore Raffaele Salvatore',
  'given_f':
    'Giulia Francesca Chiara Elena Sofia Lucia Anna Maria Valentina Alessia Giorgia Caterina Beatrice '
    'Isabella Paola Teresa Elisabetta Serena',
  'short_m': 'Aldo Dario Ugo Nico Gino Enzo Luca Mario Bruno Piero Carlo Sandro',
  'short_f': 'Anna Lia Gina Rosa Elena Lucia Chiara Sara',
  'surnames':
    'Rossi Russo Ferrari Esposito Bianchi Romano Colombo Ricci Marino Greco Bruno Gallo Conti De~Luca '
    'Mancini Costa Giordano Rizzo Lombardi Moretti Barbieri Fontana Santoro Mariani Rinaldi Caruso '
    'Ferrara Galli Martini Leone Longo Gentile Martinelli Vitale Lombardo Serra Coppola De~Santis '
    'Marchetti Parisi Villa Conte Ferraro Ferri Fabbri Bianco Marini Grasso Valentini Messina Sala '
    'De~Angelis Gatti Pellegrini Palumbo Sanna Farina Rizzi Monti Cattaneo Morelli Amato Silvestri '
    'Mazza Testa Grassi Carbone Giuliani Benedetti Rossetti Caputo Montanari Guerra Palmieri '
    'Bernardi Fiore',
  'BB':
    'Italia Serenissima Lepanto Vesuvio Etna Pantheon Rubicone Marengo Solferino Andrea~Doria '
    'Caio~Duilio Vittorio~Veneto Monte~Bianco Colosseo',
  'CA':
    'Roma Milano Napoli Torino Firenze Bologna Palermo Genova Venezia Verona Padova Siena Pisa Ravenna '
    'Trieste Bari Cagliari Perugia Parma Arno Tevere Po',
  'CL':
    'Garibaldi Cavour Dante Petrarca Boccaccio Leonardo Michelangelo Raffaello Galileo Marco~Polo '
    'Colombo Vespucci Verdi Puccini Vivaldi Machiavelli Giovanni~Caboto Rossini',
  'harbours':
    'La~Spezia Taranto Brindisi Ancona Livorno Messina Siracusa Augusta Gaeta Civitavecchia Salerno '
    'Otranto Chioggia Savona',
  'themes': {
    'spices': 'Pepe Zenzero Cannella Zafferano Cumino Origano Basilico Rosmarino Peperoncino Anice',
  },
 },

 'gujarati': {
  'given_m':
    'Kanti Mahesh Dinesh Ramesh Suresh Jayesh Bharat Hitesh Nilesh Mukesh Rajesh Paresh Chirag Kiran '
    'Jignesh Vijay Haresh Manoj Prakash Pravin Jayant Dhiren Harsh Hemant Ketan Mehul Naresh Pankaj '
    'Rakesh Sanjay Tushar Umesh Viren Yogesh Jitendra Bhupendra Ashvin',
  'given_f':
    'Hansa Kokila Meera Nita Pooja Rekha Sarita Usha Varsha Ila Bela Darshana Hetal Jaya Komal',
  'short_m': 'Kiran Raj Hari Ravi Jay Nitin Amit Dev Mitul Rahul Anil',
  'short_f': 'Ila Usha Hansa Rekha Nita Jaya Bela Mira',
  'surnames':
    'Patel Shah Mehta Desai Modi Gandhi Joshi Trivedi Parekh Bhatt Dave Vyas Thakkar Kapadia Sheth '
    'Master Amin Zaveri Doshi Vora Chokshi Dalal Contractor Banker Kothari Mistry Pandya Raval Soni '
    'Parmar Chauhan Rathod Vaghela Jadeja Zala Gohil Jhala Makwana Chavda Barot Bhavsar Brahmbhatt '
    'Buch Dholakia Sanghvi Turakhia Wadia Mody Lalbhai Kamdar Munshi Naik Nanavati Panchal Prajapati '
    'Rana Suthar Tailor Vakil Majmudar Mankad Gajjar Gadhvi Kotak',
  'BB':
    'Gujarat Saurashtra Kathiawar Lothal Dholavira Champaner Modhera Rani~ki~Vav Vallabhi Anhilwad '
    'Gir Gurjara Kutch',
  'CA':
    'Ahmedabad Surat Vadodara Rajkot Bhavnagar Jamnagar Junagadh Gandhinagar Bharuch Anand Mehsana '
    'Patan Palanpur Vadnagar Kheda Navsari Valsad Sabarmati Tapti Mahi',
  'CL':
    'Mahatma~Gandhi Sardar~Patel Narsinh~Mehta Kasturba Naoroji Jamsetji~Tata Vikram~Sarabhai Narmad '
    'Meghani Hemachandra Siddharaj~Jaisinh Kumarapala Ranjitsinhji Dalpatram',
  'harbours':
    'Kandla Mundra Mandvi Veraval Okha Porbandar Mangrol Cambay Pipavav Dahej Diu Jafrabad',
  'themes': {
    'spices': 'Haldi Jeeru Elaichi Lavang Marcha Dalchini Ajmo Methi Rai Hing',
  },
 },

 'persian': {
  'given_m':
    'Cyrus Darius Kaveh Arash Babak Bahram Behrouz Farhad Farid Hossein Hamid Jamshid Kamran Kourosh '
    'Mehdi Mohsen Nader Navid Omid Parviz Reza Rostam Shahram Siavash Soroush Tahmasb Vahid Yazdan '
    'Ardeshir Bijan Dariush Esfandiar Fereydoun Hushang Iraj Manouchehr Mehrdad Peyman Sohrab',
  'given_f':
    'Anahita Azadeh Farah Golnar Laleh Mahnaz Narges Parisa Roxana Shirin Soraya Taraneh Yasaman '
    'Zahra Mina Leila',
  'short_m': 'Reza Omid Arash Babak Iraj Nader Vahid Bijan Kaveh Navid Farid Hamid',
  'short_f': 'Mina Farah Laleh Narges Zahra Leila Shirin Soraya',
  'surnames':
    'Tehrani Shirazi Isfahani Tabrizi Mashhadi Yazdi Kermani Hamedani Qazvini Kashani Rashti Gilani '
    'Mazandarani Ahvazi Bushehri Zanjani Semnani Yazdani Hosseini Mousavi Rezaei Ahmadi Karimi Hashemi '
    'Jafari Mohammadi Ebrahimi Sadeghi Rahimi Mahdavi Najafi Ghaffari Pahlavan Khorasani Bakhtiari '
    'Qashqai Zand Shahbazi Farahani Nouri Rostami Soltani Kazemi Fathi Haghighi Amini Moradi Tavakoli '
    'Bahrami Sharifi Daneshvar Khalili Alavi Navabi Ansari Farsi Mirzaei Samadi Zarrin Parsa Afshar '
    'Kamali',
  'BB':
    'Persia Iran Persepolis Pasargadae Achaemenid Safavid Sassanid Damavand Alborz Zagros Bisotun '
    'Chogha~Zanbil Ecbatana Ctesiphon',
  'CA':
    'Tehran Isfahan Shiraz Tabriz Yazd Kerman Hamadan Qazvin Kashan Rasht Ahvaz Susa Urmia Zanjan Sari '
    'Gorgan Khorramabad Arak Karun Zayandeh Aras Sistan Fars Khorasan',
  'CL':
    'Ferdowsi Hafez Saadi Rumi Omar~Khayyam Ibn~Sina Biruni Al~Razi Nizami Attar Rudaki Cyrus~the~Great '
    'Shapur Anushirvan Purandokht Tahirih Naser~Khosrow Karim~Khan~Zand Shah~Abbas',
  'harbours':
    'Bushehr Bandar~Abbas Chabahar Bandar~Lengeh Khorramshahr Abadan Bandar~Anzali Bandar~Torkaman '
    'Siraf Kharg Hormuz Jask',
  'themes': {
    'stars': 'Zohreh Parvin Tishtar Suhail Haftvarang Kayvan Bahram Nahid Mehr Setareh',
  },
 },

 'sinhala': {
  'officers': 'sinhala',
  'BB':
    'Lanka Sigiriya Anuradhapura Polonnaruwa Ruhuna Kotte Dambadeniya Yapahuwa Sinharaja '
    'Pidurutalagala Knuckles Horton~Plains Rajarata Maya~Rata',
  'CA':
    'Colombo Kandy Galle Jaffna Kurunegala Ratnapura Matara Badulla Nuwara~Eliya Kegalle Gampola '
    'Kalutara Hambantota Puttalam Mannar Mahaweli Kelani Walawe Gampaha',
  'CL':
    'Dutugemunu Parakramabahu Vijayabahu Valagamba Sangamitta Keppetipola Veera~Puran~Appu '
    'Anagarika~Dharmapala Ananda~Coomaraswamy Martin~Wickramasinghe Rajasinghe Vimaladharmasuriya '
    'Sri~Sumangala',
  'harbours':
    'Trincomalee Batticaloa Beruwala Dondra Weligama Tangalle Kankesanthurai Chilaw Negombo Panadura '
    'Pottuvil Mullaitivu Kalpitiya',
  'themes': {
    'stars': 'Tharuka Sukra Kuja Senasuru Rahu Ketu Sooriya',
  },
 },

 'finnish': {
  'given_m':
    'Juhani Matti Antti Mikko Timo Jari Pekka Kari Ilkka Heikki Tapio Seppo Aarne Eino Veikko Olavi '
    'Lauri Risto Kalle Jussi Petri Ville Aleksi Janne Teemu Toivo Urho Onni Vaino Arvo Esa Jorma '
    'Tuomas Eero Kimmo Reijo',
  'given_f':
    'Aino Helmi Kaisa Liisa Maija Marja Sanna Tuuli Elina Hanna Anneli Pirjo Riitta Sari Tuula Aila '
    'Eeva',
  'short_m': 'Eino Aarne Urho Onni Arvo Esa Eero Ville Kalle Matti Antti Timo Jari',
  'short_f': 'Aino Liisa Maija Kaisa Sari Eeva Aila Hanna Helmi',
  'surnames':
    'Virtanen Korhonen Koskinen Nieminen Makinen Hamalainen Laine Heikkinen Koskela Jarvinen Lehtonen '
    'Lehtinen Saarinen Salminen Heinonen Niemi Heikkila Kinnunen Salonen Turunen Salo Laitinen '
    'Tuominen Rantanen Karjalainen Jokinen Mattila Savolainen Lahtinen Ahonen Aaltonen Leinonen '
    'Kallio Manninen Hiltunen Laaksonen Kettunen Pesonen Rasanen Honkanen Vainio Peltonen Hakala '
    'Lindholm Sjoberg Kekkonen Paasikivi Ahtisaari Halonen Koivisto Haapala Lappalainen Ruotsalainen '
    'Rautio Hirvonen Tikkanen Alanen Kauppinen Nikula Wiik',
  'BB':
    'Suomi Finlandia Pohjola Kalevala Karjala Lappi Saana Koli Suomussalmi Tolvajarvi Kollaa '
    'Vainamoinen Ilmarinen Sampo',
  'CA':
    'Helsinki Turku Tampere Oulu Vaasa Lahti Kuopio Jyvaskyla Porvoo Pori Rovaniemi Kemi Joensuu '
    'Hameenlinna Savonlinna Mikkeli Kajaani Lappeenranta Kokkola Imatra Tornio Vuoksi',
  'CL':
    'Mannerheim Sibelius Elias~Lonnrot Johan~Ludvig~Runeberg Snellman Paavo~Nurmi Aleksis~Kivi '
    'Eino~Leino Minna~Canth Alvar~Aalto Mikael~Agricola Tove~Jansson Aino~Ackte Eliel~Saarinen',
  'harbours':
    'Hanko Kotka Hamina Rauma Naantali Loviisa Kaskinen Raahe Mariehamn Uusikaupunki Pietarsaari '
    'Kristiinankaupunki',
  'themes': {
    'waves': 'Aalto Aallokko Laine Hyoky Tyrsky Maininki',
  },
 },

 'moroccan': {
  'given_m':
    'Mohamed Ahmed Youssef Hassan Mehdi Karim Omar Ayoub Hamza Rachid Said Khalid Abdelilah Abdellah '
    'Brahim Driss Mustapha Younes Anas Soufiane Amine Tarik Redouane Nabil Hicham Adil Bilal Fouad '
    'Jamal Larbi Mourad Samir Yassine Zakaria Idriss',
  'given_f':
    'Fatima Khadija Aicha Zineb Salma Meryem Samira Naima Latifa Hafida Loubna Souad Imane Nadia '
    'Houda Rajae',
  'short_m': 'Omar Said Anas Adil Bilal Amine Tarik Samir Driss Hamza Karim Nabil',
  'short_f': 'Salma Imane Nadia Houda Zineb Aicha Naima Souad',
  'surnames':
    'Alaoui Idrissi Benani Fassi Tazi Bennis Berrada Lahlou Chraibi Benjelloun Sebti Slaoui Filali '
    'Kettani Bennani Lamrani Tahiri Belkhayat Bouazza Cherkaoui Daoudi Ouazzani Zniber Mernissi Sqalli '
    'Skalli Benkirane Amrani Hajji Saadi Zerouali Rifi Soussi Doukkali Tangaoui Marrakchi Meknassi '
    'Oujdi Sefrioui Jabri Guessous Bargach Benabdellah Alami Hassani Mansouri Haddaoui Bouhaddou '
    'Lazrak Aouad Bakkali Zemmouri Lyoussi Ghali Benhima Bensouda Bouzoubaa Raissouni Ouahbi Qadiri '
    'Harrak Ziani',
  'BB':
    'Morocco Maghrib Toubkal Atlas Rif Idrisid Almoravid Almohad Marinid Saadian Volubilis Chellah '
    'Ait~Benhaddou Isly Oued~el~Makhazin',
  'CA':
    'Rabat Fez Marrakech Meknes Casablanca Tangier Tetouan Oujda Agadir Ouarzazate Taroudant Ifrane '
    'Chefchaouen Taza Kenitra Sous Draa Moulouya Sebou Tafilalt Midelt Khenifra Settat',
  'CL':
    'Ibn~Battuta Idris~I Yusuf~ibn~Tashfin Abd~al~Mumin Ahmad~al~Mansur Fatima~al~Fihri '
    'Sayyida~al~Hurra Abd~el~Krim Mohammed~Choukri Al~Idrisi Zaynab~al~Nafzawiyya Tariq~ibn~Ziyad',
  'harbours':
    'Essaouira Safi Larache Asilah El~Jadida Mohammedia Nador Al~Hoceima Dakhla Laayoune Tarfaya '
    'Sale',
  'themes': {
    'waves': 'Mawja Mouj Madd Jazr',
  },
 },
}

PERSONAS = {

 'malay_a': {
  'power': 'Malay Sultanate',
  'title': 'Malay Sultanate A, The Contract Empire',
  'leader': 'Sultan Zainal Abidin Hang Rakai',
  'root': 'malay',
  'extras': ['italian', 'gujarati'],
  'dd_theme': 'spices',
  'fused_given_m':
    'Zainello Hasanesh Kirandar Marcoraj Lucamat Faridesh Ismailo Harunesh Rizalo Dineshan Amirello '
    'Paolodin Ibrahimo Tuanello Jayeshan Marcodin Hamzaro Pietrodin Rahimesh Salimaro Fabrizin Nitinello',
  'fused_given_f':
    'Laylanna Zainabel Salmetta Hansaria Mirabela Rekhetta Aminetta Farahina Nuranella Chiarani',
  'fused_surnames':
    'Patelini Shahdoro Mehtarossi Desaniko Gandhini Joshiano Bianchiwan Conteraja Ferrarshah '
    'Mariniwala Greconi Bruniwal Costaji Sultanelli Wanshahi Tuanrossi',
  'fused_left':
    'Pat Shah Mehta Desa Gandh Josh Trived Parek Bhat Dav Rossi Ferrar Bianc Contin Marin Mancin '
    'Costa Gall Mor',
  'fused_right': 'ini ano ello wan etti ani ari oni ai ara',
  'fused_given_left': 'Zain Hasan Kiran Marco Luca Paolo Salim Fari Rahim Amir Hamid Nitin Dino Enzo Hari Raja',
  'fused_given_right': 'ello ar o in esh ad an',
 },

 'malay_b': {
  'power': 'Malay Sultanate',
  'title': "Malay Sultanate B, The Astronomers' Court",
  'leader': 'Sultan Raja Ahmad Vikrama',
  'root': 'malay',
  'extras': ['persian', 'sinhala'],
  'dd_theme': 'stars',
  'fused_given_m':
    'Arashan Kavehdin Bahramul Faridasa Jamshidan Rostamin Cyrusan Dariusan Kamranul Sarathan Nimalin '
    'Sunilan Ranjitan Dasunul Pradeepan Amirdasa Hasanudin Mehrdadan Behroozan Omidasa Navidasa '
    'Parvizan Kasunin Rizalan Zahirdin',
  'fused_given_f':
    'Parisani Anahitha Mahnazi Soraya Dilrukshi Sirimala Kumarini Nurlaleh Zahrani Roxanani',
  'fused_surnames':
    'Mehrasinghe Parsaratne Zandwardana Yazdisena Kermanpala Shirazgama Farhadasa Behrasinghe '
    'Tehranpura Zandaratne Sharifdasa Navidpala',
  'fused_left':
    'Zand Kerman Tehran Parsa Farhad Yazd Kashan Sharif Navid Arda Rahim Bahram Kamal Dara Mehr Faris',
  'fused_right': 'ratne singhe pala sena gama dasa wardan',
  'fused_given_left': 'Arash Kaveh Behram Faris Nimal Sunil Dara Kam Hamid Amir Navid Omid Ranil Kasun Zahir Rizal',
  'fused_given_right': 'an in dasa ul esh ar',
 },

 'malay_c': {
  'power': 'Malay Sultanate',
  'title': 'Malay Sultanate C, The Mint-Tea Sultanate',
  'leader': 'Sultan Rashid Makinen',
  'root': 'malay',
  'extras': ['finnish', 'moroccan'],
  'dd_theme': 'waves',
  'fused_given_m':
    'Hassanen Karimmo Einoddin Aarnedin Urhosan Tapiohan Rachidan Mehdiko Idrisman Amirkalle Ismailo '
    'Kallehan Anttimin Mattirid Lauriman Zainollu Hamzakari Omarveli Saidtimo Younesko Driseppo',
  'fused_given_f':
    'Ainasalma Helmiya Kaisarah Liisana Meryema Ainahana Tuulinur Elinaya Zinebila Hannasara',
  'fused_surnames':
    'Virtaoui Korhoni Koskaoui Niemani Makinoui Hamalani Laineoui Heikkini Salmaoui Rintani '
    'Aaltoui Lahtani',
  'fused_left':
    'Virta Korho Koski Niemi Maki Hamal Laine Heikki Laak Salmi Koiv Rinta Aalto Lahti Salo Vainio',
  'fused_right': 'oui ani nen la ini en ari',
  'fused_given_left': 'Eino Aarne Urho Onni Arvo Esa Eero Ville Kalle Matti Hasan Karim Omar Said Rachid Idris',
  'fused_given_right': 'an in dan ul oh ar ko',
 },
}
