"""Ponorogo City (root: Balinese). A one-town principality.

Persona A, The Caravan Court             (+ Uyghur, Irish)
Persona B, The Illuminators' Court       (+ Timurid, Armenian)
Persona C, The Mandarin Court            (+ Vietnamese, Mexican)

Balinese and Vietnamese officers come from `officer_names`; their ship
names are written below. Uyghur, Irish, Timurid, Armenian and Mexican are new.
"""

CULTURES = {

 'balinese': {
  'officers': 'balinese',
  'BB':
    'Agung Batur Batukaru Bali Gelgel Klungkung Badung Tabanan Buleleng Mengwi Karangasem Pejeng '
    'Warmadewa Puputan Udayana',
  'CA':
    'Denpasar Singaraja Ubud Gianyar Bangli Negara Amlapura Kuta Tampaksiring Celuk Sukawati '
    'Payangan Kintamani Jembrana Lovina Penebel Nusa~Penida Ayung Petanu Pakerisan',
  'CL':
    'Kebo~Iwa Waturenggong Ngurah~Rai Ketut~Jelantik Gusti~Lempad Ida~Bagus~Mantra I~Mario Ni~Polok '
    'Ni~Luh~Djelantik Anak~Wungsu Sri~Kesari Jayapangus Anglurah~Agung',
  'harbours':
    'Benoa Padangbai Sanur Gilimanuk Celukan~Bawang Amed Tulamben Kusamba Labuan~Amuk Candidasa '
    'Serangan Sangsit Pemuteran',
  'themes': {
    'trees': 'Beringin Jepun Pule Intaran Kepuh Majegau Kelapa Jati Nangka Cempaka',
    'stars': 'Bintang Lintang Kejora Surya Candra Rembulan',
    'virtues': 'Satya Dharma Bhakti Karuna Santi Ahimsa Wiweka Tulus Sradha Sabar Taksu',
  },
 },

 'uyghur': {
  'given_m':
    'Abdurehim Ahmat Aziz Dilshat Erkin Ghalip Hasan Ibrahim Ilham Kerim Mamut Memet Mehmet '
    'Nurmemet Omer Polat Rahman Rozi Sadir Salih Tursun Yusup Yasin Zakir Tohti Turghun Ablimit '
    'Abdulla Eziz Imin Kadir Muhemmet Parhat Qurban Rehim Sabit Tahir',
  'given_f':
    'Gulnar Gulbahar Dilnur Nurgul Mehrigul Rabiye Zumret Aygul Dilbar Gulmire Rahile Sayragul '
    'Munire Aynur Patigul',
  'short_m': 'Eziz Imin Tohti Polat Sabit Nur Tahir Hasan Mamut Zakir Erkin',
  'short_f': 'Aygul Dilnur Gulnar Nurgul Munire Aynur',
  'surnames':
    'Ahmetjan Abliz Anwar Aqsu Bakri Barat Dawut Dolqun Emet Eliyar Ghopur Hamut Hoshur Imam Jalil '
    'Kasim Kurban Memtimin Mijit Niyaz Obul Osman Qadir Qasim Rahim Saidi Seyit Sulayman Turdi '
    'Yakup Yaqub Yunus Zordun Zunun Sadiq Halik Hashim Beg Hajim Mollah Ahun Khoja Tekin Bay '
    'Aqsaqal Ghoja Tomur Abdurahman Alim Dilmurat Mutellip Samedi Qasimi Damolla Alptekin Bughra '
    'Kashgari Hotani Turpani Kucha Aksuli Yarkandi Hamili',
  'BB':
    'Altishahr Karakhanid Qocho Gaochang Loulan Bezeklik Kizil Jiaohe Niya Subashi Taklamakan '
    'Muztagh~Ata Bogda Tengri~Tagh',
  'CA':
    'Kashgar Hotan Aksu Kucha Korla Turpan Hami Artush Ghulja Karamay Keriya Peyziwat Toksun '
    'Yengisar Kargilik Maralbeshi Tarim Ili Yarkand',
  'CL':
    'Amannisa~Khan Mahmud~Kashgari Yusuf~Has~Hajib Satuq~Bughra~Khan Lutpulla~Mutellip Ziya~Samedi '
    'Abdurehim~Otkur Ahmetjan~Qasimi Turdi~Akhun Sabit~Damolla Abdukhaliq~Uyghur Hoja~Niyaz',
  'harbours':
    'Khorgos Torugart Irkeshtam Tashkurgan Bosten Sayram Ebinur Lop~Nur Uchturpan Kunjerab '
    'Alashankou',
  'themes': {
    'trees': 'Terek Chinar Tograq Sogut Tut Yongaq Orik Anar Qarghay',
  },
 },

 'irish': {
  'given_m':
    'Seamus Padraig Eoin Ciaran Cormac Diarmuid Donal Fergus Finn Liam Niall Oisin Rory Sean Tadhg '
    'Brendan Declan Eamon Colm Conor Cathal Darragh Eoghan Fionn Kieran Lorcan Malachy Naoise '
    'Brian Aidan Michael Patrick Kevin',
  'given_f':
    'Aoife Siobhan Niamh Grainne Maeve Orla Sinead Deirdre Brigid Eilis Roisin Saoirse Una Nuala '
    'Clodagh Aisling',
  'short_m': 'Finn Sean Rory Conn Colm Niall Liam Dan Pat Ned Mick',
  'short_f': 'Una Orla Maeve Nuala Brid Aine Rose',
  'surnames':
    'Murphy Kelly Sullivan Walsh Byrne Ryan Doyle Brennan Connor Daly Doherty Dunne Fitzgerald '
    'Gallagher Healy Hogan Kavanagh Keane Lynch MacCarthy MacNamara Madden Maguire McCabe McGrath '
    'McMahon Moloney Moore Mulligan Nolan Quinn Reilly Regan Rooney Shea Sheehan Tierney Whelan '
    'Burke Barry Brady Buckley Carroll Casey Clarke Coleman Collins Cullen Dempsey Devlin Donovan '
    'Duffy Dwyer Fahey Farrell Flanagan Flynn Gavin Hayes Kearney Lennon Mahony Rafferty Boyle '
    'Cleary Concannon Fogarty Garvey',
  'BB':
    'Eire Ulster Munster Leinster Connacht Tara Newgrange Knowth Clonmacnoise Glendalough Cashel '
    'Clontarf Carrauntoohil Skellig~Michael Emain~Macha',
  'CA':
    'Dublin Cork Limerick Galway Waterford Kilkenny Sligo Derry Armagh Kildare Wexford Tralee Ennis '
    'Athlone Drogheda Dundalk Shannon Liffey Boyne Slaney',
  'CL':
    'Brian~Boru Grainne~Mhaol Wolfe~Tone Michael~Collins Jonathan~Swift Oscar~Wilde Yeats Joyce '
    'Beckett Ernest~Shackleton Francis~Beaufort William~Brown John~Barry Robert~Boyle Edmund~Burke',
  'harbours':
    'Cobh Kinsale Howth Rosslare Dingle Baltimore Bantry Killybegs Youghal Arklow Wicklow '
    'Dungarvan Greenore',
  'themes': {
    'trees': 'Darach Coll Fearn Saileach Draighean Beith Cuileann Iubhar Caorthann Fuinseog',
  },
 },

 'timurid': {
  'given_m':
    'Shahrukh Ulugh Baysunqur Ibrahim Abdullah Mirza Mansur Ali Hasan Mahmud Yusuf Jahangir Pir '
    'Khalil Ahmad Bahram Rustam Farhad Kamal Mir Qasim Sadiq Hamza Hakim Nasir Tahir Zahir '
    'Iskandar Muhammad Omar Rashid Jalal Ghiyas Mirak Sharaf Husam Kamran Behzad',
  'given_f':
    'Gawhar Khanzada Saliha Dilshad Mihr Nigar Zebo Gulbadan Sultana Shirin Parisa Khadija Maryam '
    'Fatima Layla',
  'short_m': 'Ali Mir Pir Omar Hasan Yusuf Baba Ahmad Tahir Kamal',
  'short_f': 'Nigar Shirin Zebo Gul Mihr Layla',
  'surnames':
    'Barlas Jalayir Arghun Tarkhan Dughlat Mirza Beg Mirak Atabeg Kurkan Bahadur Naimani Qipchaq '
    'Qunghrat Mangit Ming Qatagan Barin Chaghatai Qarluq Arlat Sulduz Kuchin Tughai Ghori Nasiri '
    'Samarqandi Bukhari Harati Tabrizi Shirazi Isfahani Khorasani Balkhi Tusi Jami Navai Behzadi '
    'Kashani Qazvini Nishapuri Hamadani Kermani Yazdi Sabzavari Gonabadi Jurjani Marvazi Termezi '
    'Khwarazmi Fargani Samani Ghaznavi Mahdavi Khwaja Mirakhor Tarkhani Shaykhi Amiri Khanzadeh '
    'Sultani',
  'BB':
    'Chagatai Timurid Transoxiana Khorasan Turan Registan Ak~Saray Bibi~Khanym Hindu~Kush Alay '
    'Ankara Mawarannahr Pamir Kopet~Dag',
  'CA':
    'Samarkand Bukhara Herat Balkh Tashkent Shahrisabz Merv Nishapur Kabul Tabriz Isfahan Shiraz '
    'Andijan Fergana Termez Khiva Urgench Kandahar Zarafshan Oxus Jaxartes',
  'CL':
    'Ulugh~Beg Shah~Rukh Gawhar~Shad Baysunqur Jami Ali~Shir~Navai Behzad Babur Ali~Qushji '
    'Jamshid~Kashi Husayn~Bayqara Mirkhond Khwandamir Sharaf~al~Din~Yazdi',
  'harbours':
    'Hormuz Bandar~Abbas Bushehr Siraf Kish Gwadar Chabahar Lengeh Jask Minab Rishahr Ganaveh '
    'Abadan',
  'themes': {
    'stars': 'Parvin Suhail Tir Sitara Zohra Mirrikh Kayvan Mushtari',
  },
 },

 'armenian': {
  'given_m':
    'Hovhannes Ara Arman Armen Artur Aram Garegin Gevorg Hakob Hayk Karen Levon Mesrop Narek Raffi '
    'Sargis Tigran Vahan Vartan Vazgen Vahe Yervand Zaven Khachik Grigor Davit Samvel Hrant Petros '
    'Rouben Ashot Arshak Andranik Gagik Smbat Manuk',
  'given_f':
    'Anahit Araksya Armine Astghik Eliza Gayane Hasmik Lusine Mariam Nairi Narine Sirun Shushan '
    'Tamar Varduhi Zaruhi Anush Satenik Arpine',
  'short_m': 'Ara Hayk Karen Aram Levon Raffi Vahe Hrant Armen Artur',
  'short_f': 'Anush Lusine Nairi Tamar Sirun Hasmik',
  'surnames':
    'Hakobian Petrosian Sargsyan Grigoryan Hovhannisyan Avetisyan Karapetyan Gevorgyan Harutyunyan '
    'Mkrtchyan Vardanyan Manukyan Khachatryan Ghazaryan Hambardzumyan Danielyan Arakelyan Melkonyan '
    'Sahakyan Tadevosyan Stepanyan Mnatsakanyan Abgaryan Hayrapetyan Simonyan Nersisyan Aslanyan '
    'Davtyan Asatryan Gasparyan Galstyan Babayan Mkhitaryan Khachaturian Saroyan Aivazian '
    'Kasparian Tumanian Terian Zakarian Mamikonian Artsruni Bagratuni Rubenian Kyurkchian Balian '
    'Dadian Mirzoian Torosian Minasian Margarian Kalantarian Boghossian Topalian Nazarian Ohanian '
    'Sarkisian Bedrosian Hovsepian Kevorkian Papazian Chakmakjian Demirjian',
  'BB':
    'Hayastan Ararat Aragats Ani Garni Zvartnots Urartu Avarayr Sardarapat Artashat Bagratuni '
    'Arshakuni Vaspurakan Syunik Cilicia',
  'CA':
    'Yerevan Gyumri Vanadzor Dilijan Kapan Goris Sisian Jermuk Ijevan Masis Hrazdan Araks Debed '
    'Lori Shirak Kotayk Tavush Gegharkunik Vayots~Dzor Sevan',
  'CL':
    'Mesrop~Mashtots Tigran~the~Great Hovhannes~Tumanyan Komitas Aram~Khachaturian Sayat~Nova '
    'Movses~Khorenatsi Vardan~Mamikonian Andranik Hovhannes~Aivazovsky Grigor~Narekatsi '
    'Hrachia~Acharian Mkhitar~Gosh Hovhannes~Bagramyan Ivan~Isakov',
  'harbours':
    'Ayas Korykos Seleucia Alexandretta Mersin Anamur Trebizond Sinop Poti Batumi Kaffa Smyrna',
  'themes': {
    'stars': 'Astgh Arusyak Lusaber Hayk Arev Lusin Tsolak Ayg',
  },
 },

 'vietnamese': {
  'officers': 'vietnamese',
  'BB':
    'Dai~Viet Au~Lac Van~Lang Lac~Hong Truong~Son Fansipan Bach~Dang Chi~Lang Dong~Da Hoa~Lu '
    'Lam~Son Co~Loa Dien~Bien~Phu',
  'CA':
    'Hanoi Hue Saigon Danang Dalat Vinh Cantho Quang~Ngai Hoi~An Thanh~Hoa Nam~Dinh Thang~Long '
    'Bien~Hoa Mekong Song~Hong Song~Da Song~Ma Huong',
  'CL':
    'Tran~Hung~Dao Ly~Thuong~Kiet Nguyen~Trai Le~Loi Quang~Trung Trung~Trac Trung~Nhi Trieu~Au '
    'Ngo~Quyen Ho~Xuan~Huong Nguyen~Du Phan~Boi~Chau Ly~Thai~To Chu~Van~An Dinh~Bo~Linh',
  'harbours':
    'Haiphong Cam~Ranh Vung~Tau Ha~Long Quy~Nhon Nha~Trang Phan~Thiet Cua~Lo Hon~Gai Phu~Quoc '
    'Con~Dao Van~Phong Dung~Quat',
  'themes': {
    'virtues': 'Nhan Nghia Tri Tin Dung Trung Hieu Liem Duc',
  },
 },

 'mexican': {
  'given_m':
    'Jose Juan Miguel Carlos Luis Jorge Pedro Francisco Antonio Manuel Rafael Alejandro Fernando '
    'Ricardo Roberto Eduardo Javier Sergio Arturo Ignacio Emiliano Benito Porfirio Venustiano '
    'Guadalupe Cuauhtemoc Xavier Octavio Enrique Alfonso Mateo Santiago Diego Hector Gilberto '
    'Salvador Rodrigo',
  'given_f':
    'Maria Guadalupe Rosa Carmen Sofia Isabel Lupita Frida Elena Teresa Luz Remedios Dolores '
    'Josefina Leonora Beatriz Catalina',
  'short_m': 'Pepe Juan Beto Memo Nacho Luis Pablo Tono Pancho Chuy Rafa Paco',
  'short_f': 'Lupe Rosa Luz Mari Frida Lola Chela',
  'surnames':
    'Garcia Hernandez Lopez Martinez Gonzalez Rodriguez Perez Sanchez Ramirez Flores Gomez Torres '
    'Diaz Reyes Morales Cruz Ortiz Gutierrez Chavez Ramos Mendoza Ruiz Alvarez Castillo Jimenez '
    'Vasquez Romero Herrera Medina Aguilar Vargas Castro Guerrero Fernandez Dominguez Moreno Munoz '
    'Rojas Salazar Soto Cortes Rios Navarro Delgado Campos Vega Zapata Villa Juarez Madero Obregon '
    'Carranza Cardenas Hidalgo Morelos Allende Iturbide Rivera Kahlo Paz Fuentes Ibarra Padilla '
    'Luna Santana Montes Espinoza Valdez Solis',
  'BB':
    'Mexico Anahuac Tenochtitlan Teotihuacan Popocatepetl Iztaccihuatl Orizaba Palenque Uxmal '
    'Monte~Alban Chichen~Itza Tula Churubusco Cantona Calakmul',
  'CA':
    'Guadalajara Monterrey Puebla Oaxaca Merida Queretaro Morelia Toluca Zacatecas Guanajuato '
    'Chihuahua Durango Culiacan Saltillo Taxco Cuernavaca Pachuca Xalapa Tlaxcala San~Luis~Potosi',
  'CL':
    'Benito~Juarez Miguel~Hidalgo Jose~Morelos Emiliano~Zapata Pancho~Villa Sor~Juana Frida~Kahlo '
    'Diego~Rivera Octavio~Paz Carlos~Fuentes Nezahualcoyotl Vicente~Guerrero Ignacio~Zaragoza '
    'Leona~Vicario Josefa~Ortiz',
  'harbours':
    'Veracruz Acapulco Mazatlan Manzanillo Tampico Campeche Progreso Guaymas Ensenada Salina~Cruz '
    'Coatzacoalcos Cozumel Tuxpan Altamira Puerto~Vallarta Topolobampo',
  'themes': {
    'virtues': 'Fe Esperanza Caridad Prudencia Justicia Fortaleza Templanza Lealtad Honor Valor Piedad',
  },
 },
}

PERSONAS = {

 'ponorogo_a': {
  'power': 'Ponorogo City',
  'title': 'Ponorogo A, The Caravan Court',
  'leader': "Pangeran Yusuf O'Raden",
  'root': 'balinese',
  'extras': ['uyghur', 'irish'],
  'dd_theme': 'trees',
  'fused_given_m':
    'Seamat Liamet Rorymut Finnut Colmat Niallin Tadhim Rahmaid Kerimon Wayanlan Nyomanil Madeliam '
    'Ketutan Gedeniall Oisinur Eoghimat Ciarat Tursunan Dilshon Ibrahan Padrimat Fergusan Aidanur '
    'Conorat Yusufin Brendat Declanur',
  'fused_given_f':
    'Gulniamh Dilmaeve Nurorla Sinedil Ayuaoife Niamgul Oriayu Aisgul Mayagul Brigdil',
  'fused_surnames':
    'Quinnaji Kellybay Dalyraden Brennagung Murphyraden Tursunagung Hogantur Nolanbay Doylekarta '
    'Madenolan Karaduffy Sulaylynch Memetoyle Dunneraden',
  'fused_left':
    'Mur Kel Doy Quin Nol Dal Bren Hog Tur Mem Sal Yak Raden Agus Gede Made Dun Ryan Kar Ahm',
  'fused_right': 'an ay in ar ad ey',
  'fused_given_left': 'Sean Rory Finn Liam Colm Niall Tohi Dil Kerim Wayan Made Ketut Aidan Eoin',
  'fused_given_right': 'an ar im al ik us',
 },

 'ponorogo_b': {
  'power': 'Ponorogo City',
  'title': "Ponorogo B, The Illuminators' Court",
  'leader': 'Pangeran Ida Bagus Timur Hakobian',
  'root': 'balinese',
  'extras': ['timurid', 'armenian'],
  'dd_theme': 'stars',
  'fused_given_m':
    'Ulughara Aramir Hakobek Babuvan Levonul Arshakan Karenur Gagikir Vahemir Samvelbek Mirzahak '
    'Shahram Armenbeg Timurash Wayanaram Madehayk Ketutaram Ngurahmir Husayrak Behzadik Jamiyan '
    'Navairon Mansuran Tigranek',
  'fused_given_f':
    'Anushgul Lusimihr Nairigul Tamarshad Mihrasun Gawhanush Ayuastgh Zeboanush Shirunush Sirunshad',
  'fused_surnames':
    'Hakobbeg Mirzagian Baysunian Tabrizian Jamian Behzadian Khorasanian Arlatian Barlasian '
    'Bagratbeg Samarkandian Navaian Kashanian Bukharian Agungbarlas',
  'fused_left':
    'Hakob Petros Sargs Grig Hovh Karap Gevorg Vardan Mkrt Abgar Mirza Barlas Jami Kashan Navai '
    'Behzad Tabriz Bukhar Samarq Herat',
  'fused_right': 'ian yan bek zada shah',
  'fused_given_left': 'Aram Hayk Levon Ara Karen Vahe Mir Shah Ulu Bay Baba Jami Ali',
  'fused_given_right': 'ik an esh ur im ak',
 },

 'ponorogo_c': {
  'power': 'Ponorogo City',
  'title': 'Ponorogo C, The Mandarin Court',
  'leader': 'Pangeran Ida Bagus Tran Mateo',
  'root': 'balinese',
  'extras': ['vietnamese', 'mexican'],
  'dd_theme': 'virtues',
  'fused_given_m':
    'Minhito Quangito Tuanito Hungardo Baolito Ducardo Thanhito Khoiardo Longino Huyando Vietino '
    'Namardo Wayanito Madeardo Ketutino Gedeardo Agusito Josemin Juanminh Luisduc Migueduc '
    'Pedrolong Carlquang Tomasnam',
  'fused_given_f':
    'Lupemai Rosamai Luzhuong Maylupe Lanrosa Huonglupe Maiteresa Ayurosa Lanchela Mariahue',
  'fused_surnames':
    'Tranez Phamirez Hoangez Dangueros Lezano Vuzales Nguyenes De~Tran De~Pham Del~Ngo De~Bui',
  'fused_left':
    'Tran Pham Hoang Dang Phan Vu Ngo Bui Duong Ly Truong Huynh Dinh Luong Lam Trinh',
  'fused_right': 'ez ano ero ales ida ino',
  'fused_given_left': 'Minh Quang Tuan Hung Bao Duc Khoi Long Huy Viet Nam Luis',
  'fused_given_right': 'ito ardo ino ando eo',
 },
}
