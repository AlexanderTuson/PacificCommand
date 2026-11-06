"""The Kenyah League (root: Fijian). A city-state league with one harbour.

Persona A, The Convoy League              (+ Swahili, Spanish)
Persona B, The Clan Diet                  (+ Somali, Polish)
Persona C, The Ridge-Drum Highlands       (+ Andean, Yemeni)

Fijian officers come from `officer_names`; its ship names are written below.
Swahili, Spanish, Somali, Polish, Andean and Yemeni are new.
"""

CULTURES = {

 'fijian': {
  'officers': 'fijian',
  'BB':
    'Fiji Viti Kubuna Burebasaga Tovata Tomanivi Delaikoro Koroyanitu Nakauvadra Bau Viti~Levu '
    'Vanua~Levu Uluigalau',
  'CA':
    'Suva Nadi Labasa Ba Tavua Rakiraki Sigatoka Nausori Navua Taveuni Kadavu Ovalau Lakeba Rotuma '
    'Yasawa Beqa Rewa Macuata Cakaudrove Tailevu Nadroga',
  'CL':
    'Cakobau Ratu~Sukuna Ratu~Mara Ratu~Ganilau Ratu~Edward~Cakobau Adi~Kuini~Bavadra Waisale~Serevi '
    'Adi~Lala~Mara Ratu~Jone~Madraiwiwi Adi~Koila~Nailatikau',
  'harbours':
    'Walu~Bay Savusavu Levuka Lautoka Natovi Vuda Malolo Nabouwalu Lomaloma Vunisea Waiyevo Korovou',
  'themes': {
    'fish': 'Walu Saqa Kawakawa Donu Vonu Kuita Ika',
    'beasts': 'Beka Vuaka Koli Ose Toa',
    'drums': 'Lali Derua',
  },
 },

 'swahili': {
  'given_m':
    'Juma Hamisi Omari Salim Rashidi Bakari Mwinyi Abdalla Hassani Said Ali Yusufu Amani Baraka '
    'Jabari Mosi Faraji Rajabu Haji Mussa Hamadi Issa Ramadhani Athumani Shabani Idi Kassim Maulidi '
    'Seif Suleiman Mohamedi Khamisi Haruna Daudi Jafari',
  'given_f':
    'Amina Fatuma Zawadi Neema Asha Halima Mwanaisha Saida Rehema Upendo Zainabu Mariamu Pili Salma '
    'Subira',
  'short_m': 'Juma Ali Said Haji Issa Idi Seif Mussa Omari Amani',
  'short_f': 'Asha Pili Amina Neema Saida Salma Zawadi',
  'surnames':
    'Mazrui Nabhany Barwani Busaidi Lamki Mwinyi Mkapa Kikwete Mushi Lyimo Massawe Kimaro Hamisi '
    'Bakari Rashidi Omari Juma Salim Abdalla Hassani Said Yusufu Zuberi Rajabu Haji Mussa Hamadi '
    'Issa Ramadhani Athumani Shabani Kassim Maulidi Seif Suleiman Mohamedi Khamisi Haruna Jafari '
    'Kombo Mbwana Kitwana Mwalimu Shomari Abeid Mnyika Mhando Mgaya Mwamba Chuma Mdoe Mtoro Salehe '
    'Swalehe Nassoro Mpili Kibwana Bwanakheri Mwakasege Mrema Mwakyusa Magufuli Lowassa Sumaye Msuya '
    'Kawawa Karume Mfaume Mrisho',
  'BB':
    'Kilimanjaro Kibo Mawenzi Kilwa Gedi Songo~Mnara Shungwaya Serengeti Ngorongoro Meru Uhuru '
    'Usambara Pate~Empire',
  'CA':
    'Nairobi Dodoma Arusha Zanzibar Pemba Kisumu Nakuru Eldoret Mwanza Morogoro Iringa Mbeya Tabora '
    'Ujiji Kigoma Moshi Mafia Nyeri Machakos Kilifi',
  'CL':
    'Julius~Nyerere Jomo~Kenyatta Wangari~Maathai Mekatilili Bibi~Titi~Mohammed Fumo~Liyongo '
    'Mwana~Kupona Muyaka Abushiri Mkwawa Dedan~Kimathi Siti~binti~Saad Bibi~Kidude Shaaban~Robert',
  'harbours':
    'Mombasa Dar~es~Salaam Lamu Malindi Tanga Kilwa~Kisiwani Pangani Mtwara Lindi Bagamoyo Pate '
    'Kismayu',
  'themes': {
    'fish': 'Papa Pweza Changu Dagaa Nguva Kobe Pomboo Chaza',
  },
 },

 'spanish': {
  'given_m':
    'Antonio Manuel Jose Francisco Juan Luis Carlos Javier Miguel Rafael Pedro Pablo Diego Alvaro '
    'Fernando Alfonso Enrique Ignacio Santiago Jorge Andres Ramon Alberto Sergio Gonzalo Tomas '
    'Eduardo Hector Rodrigo Esteban Mateo',
  'given_f':
    'Maria Carmen Isabel Teresa Pilar Dolores Lucia Elena Rosa Ana Marta Beatriz Cristina Paloma',
  'short_m': 'Juan Luis Pepe Paco Jose Pedro Diego Raul Rafa Nacho Toni Pablo',
  'short_f': 'Ana Rosa Pilar Marta Lola Pepa Luz Eva Paz Ines',
  'surnames':
    'Garcia Fernandez Gonzalez Rodriguez Lopez Martinez Sanchez Perez Gomez Martin Jimenez Ruiz '
    'Hernandez Diaz Moreno Alvarez Munoz Romero Alonso Gutierrez Navarro Torres Dominguez Vazquez '
    'Ramos Gil Ramirez Serrano Blanco Suarez Molina Morales Ortega Delgado Castro Ortiz Rubio Marin '
    'Sanz Nunez Iglesias Medina Garrido Cortes Castillo Santos Lozano Guerrero Cano Prieto Mendez '
    'Cruz Calvo Gallego Vidal Herrera Pena Flores Cabrera Campos Vega Fuentes Carrasco Diez Reyes '
    'Caballero Nieto Aguilar Pascual Santana Herrero Lorenzo Hidalgo Gimenez',
  'BB':
    'Espana Castilla Aragon Navarra Lepanto Bailen Escorial Alhambra Alcazar Teide Mulhacen Aneto '
    'Covadonga Hispania Aranjuez',
  'CA':
    'Madrid Barcelona Valencia Sevilla Zaragoza Granada Toledo Salamanca Burgos Leon Segovia Cordoba '
    'Pamplona Oviedo Murcia Badajoz Valladolid Ebro Tajo Duero Guadalquivir Andalucia Galicia '
    'Extremadura',
  'CL':
    'Cervantes Velazquez Goya Elcano Churruca Gravina Blas~de~Lezo Alvaro~de~Bazan Lope~de~Vega '
    'Calderon Cajal Picasso Isabel~la~Catolica Rosalia~de~Castro Clara~Campoamor Mariana~Pineda',
  'harbours':
    'Cadiz Cartagena Vigo Gijon Malaga Bilbao Santander Palos La~Coruna Huelva Tarragona Algeciras '
    'Ferrol San~Sebastian',
  'themes': {
    'fish': 'Pargo Dorado Atun Marlin Sardina Merluza Bonito Delfin Lubina Besugo',
  },
 },

 'somali': {
  'given_m':
    'Mohamed Ahmed Abdi Ali Hassan Hussein Omar Yusuf Ismail Abdullahi Farah Warsame Jama Said Osman '
    'Abdirahman Mahad Liban Guled Hersi Nur Abshir Bashir Dahir Elmi Gedi Hashi Ibrahim Khalif '
    'Mukhtar Yasin Abdulkadir',
  'given_f':
    'Ayaan Hodan Sagal Ifrah Amina Fadumo Halima Hawa Idil Sahra Nimco Asha Faduma',
  'short_m': 'Ali Abdi Omar Said Nur Jama Elmi Hersi Guled Gedi',
  'short_f': 'Idil Hodan Hawa Asha Sagal Amina Sahra',
  'surnames':
    'Warsame Ali Osman Mohamud Hersi Guled Farah Ahmed Jama Duale Dirie Egal Gabobe Hashi Isse '
    'Jibril Kahin Liban Mahamud Nur Omar Samatar Shire Sheikh Yusuf Abdulle Adan Aden Abdi Barre '
    'Bile Diriye Elmi Fiqi Gelle Haji Hirsi Ismail Jimale Kulmiye Muse Mire Roble Salad Warfa Yare '
    'Yassin Dalmar Mursal Nuh Haybe Geedi Bulale Ainanshe Dhaqane Ugaas Hurre Hussein Abdillahi '
    'Cabdi Mahdi',
  'BB':
    'Soomaaliya Adal Ajuran Geledi Hobyo Majeerteen Shimbiris Golis Cal~Madow Laas~Geel Taleex Ifat '
    'Warsangeli Ogo',
  'CA':
    'Hargeisa Baidoa Garowe Galkayo Burao Borama Jowhar Afgooye Beledweyne Las~Anod Erigavo '
    'Dusa~Mareb Qardho Wajid Jubba Shabelle Nugaal Mudug Hiiraan Awdal',
  'CL':
    'Sayyid~Mohamed Hawa~Tako Raage~Ugaas Salaan~Carrabey Ismail~Mire Elmi~Boodhari Hadraawi '
    'Nuruddin~Farah Aden~Adde Mohamed~Egal Araweelo Abdullahi~Issa Yusuf~Kenadid Boqor~Osman',
  'harbours':
    'Berbera Bosaso Kismayo Merca Brava Zeila Eyl Hafun Mogadishu Garacad Laasqoray Mait',
  'themes': {
    'beasts': 'Libaax Shabeel Maroodi Waraabe Geel Faras Beyra Dibatag Gorgor',
  },
 },

 'polish': {
  'given_m':
    'Jan Piotr Andrzej Krzysztof Tomasz Pawel Marcin Michal Marek Stanislaw Jakub Adam Lukasz '
    'Grzegorz Wojciech Mateusz Robert Zbigniew Tadeusz Kazimierz Wladyslaw Jerzy Henryk Janusz '
    'Dariusz Rafal Mariusz Bartosz Maciej Czeslaw Zygmunt Bogdan',
  'given_f':
    'Anna Maria Katarzyna Malgorzata Agnieszka Barbara Ewa Krystyna Elzbieta Magdalena Joanna Zofia '
    'Halina Danuta',
  'short_m': 'Jan Piotr Marek Adam Jerzy Kuba Tomek Rafal Marcin Pawel',
  'short_f': 'Ewa Ania Basia Kasia Zosia Hania Ola',
  'surnames':
    'Nowak Kowalski Wisniewski Wojcik Kowalczyk Kaminski Lewandowski Zielinski Szymanski Wozniak '
    'Dabrowski Kozlowski Jankowski Mazur Kwiatkowski Krawczyk Piotrowski Grabowski Nowakowski '
    'Pawlowski Michalski Nowicki Adamczyk Dudek Zajac Wieczorek Jablonski Krol Majewski Olszewski '
    'Jaworski Wrobel Malinowski Pawlak Witkowski Walczak Stepien Gorski Rutkowski Michalak Sikora '
    'Ostrowski Baran Duda Szewczyk Tomaszewski Pietrzak Marciniak Wroblewski Zalewski Jakubowski '
    'Jasinski Zawadzki Sadowski Bak Chmielewski Wlodarczyk Borkowski Czarnecki Sawicki Sokolowski '
    'Urbanski Kubiak Maciejewski Szczepanski Kucharski',
  'BB':
    'Polska Rzeczpospolita Wawel Grunwald Rysy Tatry Sniezka Piast Jagiellonia Wilanow Lazienki '
    'Raclawice Biskupin',
  'CA':
    'Krakow Warszawa Poznan Wroclaw Lublin Torun Katowice Lodz Bialystok Rzeszow Kielce Opole '
    'Olsztyn Kalisz Plock Wisla Odra Warta Narew Bug San Mazury Pomorze Slask Mazowsze Podlasie',
  'CL':
    'Kopernik Kosciuszko Pulaski Sobieski Chopin Mickiewicz Slowacki Maria~Curie Sienkiewicz '
    'Paderewski Emilia~Plater Jadwiga Szymborska Zawisza~Czarny',
  'harbours':
    'Gdansk Gdynia Szczecin Kolobrzeg Swinoujscie Hel Puck Elblag Ustka Leba Darlowo Frombork',
  'themes': {
    'beasts': 'Zubr Wilk Rys Lis Dzik Sarna Bobr Jelen Niedzwiedz',
  },
 },

 'andean': {
  'given_m':
    'Inti Amaru Illari Kusi Willka Huayna Tupaq Yupanqui Wayra Kuntur Apu Waman Puma Yachay Sayri '
    'Titu Rumi Sinchi Lloque Mayta Huascar Ayar Atoc Rimac Sapa Paullu Wayna Illapa Quillay Yawar',
  'given_f':
    'Killa Chaska Sumaq Kori Ima Quilla Sisa Ocllo Cusi Nusta Mayu Quyllur',
  'short_m': 'Inti Apu Titu Rumi Atoc Puma Kusi Ayar Sapa Waman',
  'short_f': 'Killa Ima Sisa Kori Mayu',
  'surnames':
    'Quispe Mamani Condori Huaman Choque Apaza Ticona Colque Chambi Callisaya Copa Chura Yucra '
    'Huanca Ccama Cutipa Mayta Pari Poma Puma Tito Cahuana Cari Charca Yupanqui Paco Sirpa Tarqui '
    'Tintaya Vilca Yana Yanqui Zapana Huallpa Layme Cusicanqui Ancasi Cuno Huarachi Limachi Machaca '
    'Nina Paucar Quenta Sacari Choquehuanca Huayta Challco Chuquimia Catacora Hancco Huayhua Apasa '
    'Turpo Ttito Ccallo Cusihuaman Huisa Lipa Maquera Pumacahua',
  'BB':
    'Tawantinsuyu Machu~Picchu Sacsayhuaman Tiwanaku Ollantaytambo Chan~Chan Aconcagua Huascaran '
    'Illimani Chimborazo Ausangate Coropuna Ancohuma Sajama Pachacamac',
  'CA':
    'Cusco Lima Quito La~Paz Cochabamba Arequipa Puno Ayacucho Huancayo Cajamarca Trujillo Potosi '
    'Sucre Oruro Juliaca Huaraz Titicaca Urubamba Vilcanota Apurimac Maranon Cuenca Riobamba Ica '
    'Nazca',
  'CL':
    'Pachacuti Tupac~Amaru Tupac~Katari Bartolina~Sisa Huayna~Capac Atahualpa Micaela~Bastidas '
    'Gregoria~Apaza Garcilaso Guaman~Poma Tupac~Yupanqui Mama~Ocllo Manco~Capac Ruminahui',
  'harbours':
    'Callao Arica Iquique Guayaquil Paita Mollendo Ilo Salaverry Chimbote Esmeraldas Pisco Talara',
  'themes': {
    'drums': 'Tinya Wankara Bombo Tambor',
  },
 },

 'yemeni': {
  'given_m':
    'Abdullah Ali Mohammed Ahmed Saleh Hussein Hassan Yahya Abdulrahman Khalid Nasser Fahd Mansour '
    'Salem Ibrahim Omar Hamza Mahmoud Abdulkarim Sadiq Faris Hadi Nabil Fouad Ammar Jamal Tariq '
    'Walid Anwar Murad Basil Radwan',
  'given_f':
    'Fatima Amina Arwa Asma Zainab Maryam Aisha Huda Samira Nabila Hind Khadija Ruqaya',
  'short_m': 'Ali Hadi Omar Saleh Faris Yahya Hamza Basil',
  'short_f': 'Arwa Hind Huda Asma Amina',
  'surnames':
    'Hamdani Himyari Hashidi Bakili Kindi Zabidi Sanani Adeni Taizi Ibbi Hadrami Mukalli Shibami '
    'Tarimi Sayfi Bakathir Bawazir Bafaqih Bamatraf Baobaid Bahaj Bagash Bamakhrama Basahi Bahamid '
    'Bamusa Bagarib Basaleh Ahmar Hamdan Khawlani Murad Madhhaji Jahmi Yafei Dhali Lahji Abyani '
    'Subayhi Daali Radmani Baydani Shaibi Yarimi Hajjari Maribi Hudaydi Mahwiti Ansi Hakami Zubayri '
    'Maqtari Saqqaf Attas Haddad Aidarous Alawi Junaid Junaidi Kaf Shatri Jifri Habshi',
  'BB':
    'Yemen Saba Himyar Qataban Awsan Hadramawt Ghumdan Sirwah Marib~Dam Awwam Socotra Haraz',
  'CA':
    'Sanaa Taiz Ibb Dhamar Zabid Saada Marib Shibam Tarim Seiyun Hajjah Amran Bayda Lahij Jawf '
    'Shabwa Mahra',
  'CL':
    'Bilqis Arwa~al~Sulayhi Asma~bint~Shihab Sayf~ibn~Dhi~Yazan Al~Hamdani Nashwan~al~Himyari '
    'Al~Shawkani Ali~al~Sulayhi Al~Baradoni Karib~il~Watar Ibn~al~Daiba',
  'harbours':
    'Aden Hodeidah Mukalla Mocha Shihr Balhaf Nishtun Qana Salif Luhayya Kamaran Mayyun',
  'themes': {
    'drums': 'Tabl Duff Mirwas Marfa',
  },
 },
}

PERSONAS = {

 'kenyah_a': {
  'power': 'Kenyah League',
  'title': 'Kenyah A, The Convoy League',
  'leader': "Spokesman Ratu Epeli Tuivanua, 'the Auctioneer'",
  'root': 'fijian',
  'extras': ['swahili', 'spanish'],
  'dd_theme': 'fish',
  'fused_given_m':
    'Epelio Serugo Jumaro Hamisio Omaran Bakario Salimon Rashido Josefan Ilaitio Semiro Joelito '
    'Isireli Sakiano Kasimo Manuelo Pedrojo Diegosa Amanuel Rafaelu',
  'fused_given_f':
    'Mereasa Lusiana Teresina Zawadia Neemaria Anaseru Rosamele Asaluce',
  'fused_surnames':
    'Tuimendez Seruvega Nabuaro Vunimar Ravelino Kasimoro Ponceni Bakaranu Mazrulos Saidovua '
    'Rokotuni Delavou Navatino Torresei De~Mazrui Del~Tui',
  'fused_left':
    'Bakar Barwan Mazr Nabh Mend Garc Sant Torr Vun Nav Rok Kasim Hamis Salim Ramir Molin',
  'fused_right': 'ez ino aro ena ani uli osa',
  'fused_given_left': 'Epe Jos Ila Sem Joe Isi Rak Jum Ham Bak Sal Ras Man Ped Die Raf Kas',
  'fused_given_right': 'lo no ro to li el io an',
 },

 'kenyah_b': {
  'power': 'Kenyah League',
  'title': 'Kenyah B, The Clan Diet',
  'leader': 'Spokesman Ratu Jan Warsame',
  'root': 'fijian',
  'extras': ['somali', 'polish'],
  'dd_theme': 'beasts',
  'fused_given_m':
    'Epelek Josefik Ilaitek Semirek Joelek Isirek Hersimir Warsamir Gulekan Liband Farahek Jamasz '
    'Osmanek Abdimir Elmisz Nurdan Yusufek Mahadek Kazimir Wladek Stasimo Marekan',
  'fused_given_f':
    'Mereidil Zosiana Hodanka Ifrasia Halimka Ayaneta Sagalina Basiamere',
  'fused_surnames':
    'Warsawski Guledowski Hersowicz Egalewski Dirienko Mazurele Nowakdire Samatarski Tuigorski '
    'Serunowski Vunikowski Duwalczyk Ismailewicz Shirewicz',
  'fused_left':
    'Wars Gulel Hers Egal Diri Samat Shir Ismail Duale Nowak Kowal Maz Wisn Wojc Sero Tuiv Nav Rat',
  'fused_right': 'owski ewicz czyk ski enko ak ek',
  'fused_given_left': 'Epe Jos Ila Sem Joe Isi Har War Gul Lib Far Jam Osm Abd Elm Nur Kaz Stas',
  'fused_given_right': 'ek mir ian an ik ko',
 },

 'kenyah_c': {
  'power': 'Kenyah League',
  'title': 'Kenyah C, The Ridge-Drum Highlands',
  'leader': "Spokesman Ratu Seru Inti, 'the Drum'",
  'root': 'fijian',
  'extras': ['andean', 'yemeni'],
  'dd_theme': 'drums',
  'fused_given_m':
    'Epeliyan Amarsala Intisalim Huaynali Tupaqali Kusihadi Waymansur Rumifaris Yahuayna Saleham '
    'Hamzaru Amarfaris Illarimar Sayrisal Cusiyahya Wamanali Kuntursa Apuhadi Titufaris Sinchihan '
    'Seruhadi',
  'fused_given_f':
    'Killahind Sumaqarwa Arwakilla Chaskahuda Korimaryam Imahuda Sisaarwa Meresuma Nustahind',
  'fused_surnames':
    'Quispani Condorani Huamandi Tuiquispe Serucondor Apazkindi Chokebakil Colquehadi Ticonawi '
    'Vunihuaman Rokoquispe Yupanqindi Nabucondor Mamanhamdan',
  'fused_left':
    'Quisp Mam Condor Huam Choq Apaz Tico Colq Yupanq Chamb Tuiv Seru Nav Vun Rok Hamd Bakil Kind '
    'Hash Zabid',
  'fused_right': 'ani ari ayi imi ula ino ado',
  'fused_given_left': 'Epe Kusi Inti Amar Illa Waman Sayri Tito Rumi Ham Yah Far Sal Nas Man Jos Seru',
  'fused_given_right': 'ali ahi an ir ul imi ari',
 },
}
