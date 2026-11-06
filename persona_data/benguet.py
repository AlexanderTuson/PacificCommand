"""The Kingdom of Benguet (root: Portuguese). Wet lowland, a devout stiff kingdom.

Persona A, The Terrace-and-Flood Kingdom (+ Khmer, Malagasy)   stars
Persona B, The Relic Kingdom             (+ Levantine, Hawaiian) virtues
Persona C, The Banner Kingdom            (+ Manchu, Bone)        arrows

Portuguese, Khmer, Hawaiian and Bone (Bugis) officers come from
`officer_names`; their ship names are written below. Malagasy, Levantine and
Manchu are new.
"""

CULTURES = {

 'portuguese': {
  'officers': 'portuguese',
  'BB':
    'Portugal Lusitania Aljubarrota Ourique Alcobaca Batalha Jeronimos Avis Braganca Borgonha '
    'Montes~Claros Ameixial Salado Aviz',
  'CA':
    'Lisboa Porto Coimbra Braga Evora Faro Guimaraes Viseu Aveiro Setubal Leiria Santarem Beja '
    'Guarda Portalegre Tavira Silves Elvas Sintra Tejo Douro Minho Mondego',
  'CL':
    'Camoes Vasco~da~Gama Henrique~o~Navegador Afonso~de~Albuquerque Pedro~Alvares~Cabral '
    'Bartolomeu~Dias Fernao~de~Magalhaes Fernando~Pessoa Eca~de~Queiros Gil~Vicente Pedro~Nunes '
    'Garcia~de~Orta Filipa~de~Lencastre Amalia~Rodrigues Florbela~Espanca Diogo~Cao '
    'Duarte~Pacheco~Pereira Nuno~Alvares~Pereira Joao~de~Barros',
  'harbours':
    'Sagres Lagos Peniche Nazare Sines Viana~do~Castelo Figueira~da~Foz Cascais Olhao Portimao '
    'Ericeira Funchal Ponta~Delgada Horta',
  'themes': {
    'stars': 'Estrela Sirio Vega Antares Canopo Rigel Polar Aldebaran Arcturo Betelgeuse Orion',
    'virtues': 'Fe Esperanca Caridade Prudencia Justica Fortaleza Temperanca Honra Lealdade Humildade',
    'arrows': 'Seta Flecha Virote Dardo Quadrelo Farpa',
  },
 },

 'khmer': {
  'officers': 'khmer',
  'BB':
    'Kambuja Angkor Bayon Baphuon Banteay~Srei Ta~Prohm Preah~Khan Beng~Mealea Koh~Ker Bakheng '
    'Pre~Rup Funan Chenla Kulen',
  'CA':
    'Phnom~Penh Siem~Reap Battambang Kratie Kampong~Cham Kampong~Thom Pursat Takeo Stung~Treng '
    'Svay~Rieng Prey~Veng Banteay~Meanchey Mekong Tonle~Sap Bassac Oudong Kirirom Cardamom '
    'Mondulkiri',
  'CL':
    'Jayavarman~VII Suryavarman~II Yasovarman Indravarman Jayavarman~II Ang~Duong Chuon~Nath '
    'Indradevi Jayarajadevi Sinn~Sisamouth Ros~Serey~Sothea Huot~Tath Ponhea~Yat',
  'harbours':
    'Kampot Kep Koh~Kong Ream Sihanoukville Kampong~Chhnang Kampong~Luong Koh~Rong Koh~Sdach '
    'Peam~Krasaop',
  'themes': {
    'stars': 'Phkay',
  },
 },

 'malagasy': {
  'given_m':
    'Andry Hery Rija Ravo Rado Tiana Tahina Mamy Njaka Fenitra Haja Jaona Tovo Lanto Nirina Solo '
    'Rojo Herizo Mahefa Faly Zafy Aina Tafita Mendrika Tolotra Sitraka Toky Tsiry Mahery Rivo Fidy '
    'Hasina Miora Lalaina',
  'given_f':
    'Voahangy Fanja Bako Noro Vola Lalatiana Haingo Hanta Soa Toavina Mino Hanitra Volatiana '
    'Tsiky Mialy Ony',
  'short_m': 'Andry Hery Rija Ravo Rado Tiana Mamy Haja Tovo Lanto Solo Rojo Faly Zafy Aina Toky Rivo Fidy',
  'short_f': 'Bako Noro Vola Hanta Soa Mino Ony Tsiky',
  'surnames':
    'Rakoto Rabe Rasolo Randria Rabary Rakotondrabe Rakotoarisoa Rakotomalala Rakotonirina '
    'Randrianasolo Randrianarivelo Randrianjafy Andrianarivo Rasolofo Rasolonjatovo Rasoamanana '
    'Ratsimbazafy Razafindrakoto Razafimahatratra Razafy Rabemananjara Rabearivelo Ramanantsoa '
    'Ramaroson Ramarolahy Ramiandrisoa Rajaonarison Rajaonah Rakotovao Ralaivao Randriamanantena '
    'Randriamampionona Randriambololona Randriantsoa Rafanomezantsoa Rafidison Raharimalala '
    'Raharinirina Rahajason Rahaingo Rakotobe Rakotozafy Ralison Ramamonjisoa Ramanana '
    'Ramandimbiarison Rambeloson Ranaivo Ranaivoson Randrianirina Ranjalahy Raobelina Raoelison '
    'Rasamoelina Rasamimanana Ratovo Ratovonirina Ravelojaona Ravelonarivo Razafindralambo '
    'Razanakolona Razanamahefa Razanamparany Rasoanaivo Rakotondramanana',
  'BB':
    'Madagascar Imerina Ambohimanga Rova Betsileo Sakalava Menabe Ankaratra Tsaratanana Andringitra '
    'Isalo Tsingy Marojejy Masoala',
  'CA':
    'Antananarivo Fianarantsoa Antsirabe Ambositra Ambatolampy Moramanga Ihosy Ambovombe Betroka '
    'Ambatondrazaka Miandrivazo Maevatanana Betsiboka Mangoky Tsiribihina Mahavavy Ikopa Onilahy '
    'Mandrare Ankazobe',
  'CL':
    'Andrianampoinimerina Radama~I Rasoherina Ranavalona~III Rainilaiarivony Jean-Joseph~Rabearivelo '
    'Jacques~Rabemananjara Flavien~Ranaivo Andriamasinavalona Ralambo Andriamanelo Rainiharo',
  'harbours':
    'Toamasina Mahajanga Toliara Antsiranana Morondava Manakara Sambava Maroantsetra Nosy~Be '
    'Tolagnaro Mananjary Antalaha Nosy~Boraha Vohemar',
  'themes': {
    'stars': 'Kintana',
  },
 },

 'levantine': {
  'given_m':
    'Elias Georges Antoine Youssef Michel Farid Samir Nabil Walid Tarek Rami Ziad Karim Fadi Hani '
    'Bassam Maroun Charbel Joseph Khalil Jamil Nadim Rafic Salim Anis Camille Fouad Wadih Habib Amin '
    'Ghassan Marwan Boutros Issam',
  'given_f':
    'Layla Mariam Nadia Rima Hala Dalal Samira Jumana Rania Zeina Nour Salma Yasmin Hind Mona Leila',
  'short_m': 'Elias Farid Samir Nabil Rami Ziad Karim Fadi Hani Salim Anis Amin Habib Issam',
  'short_f': 'Layla Nadia Rima Hala Dalal Nour Hind Mona Zeina',
  'surnames':
    'Haddad Khoury Nassar Saliba Sleiman Aoun Chehab Maalouf Zahar Karam Fakhoury Daher Atallah '
    'Hayek Abboud Sabbagh Najjar Khalil Mansour Issa Boutros Shammas Tannous Jabbour Rizk Sarkis '
    'Azar Bitar Hakim Kassab Bechara Frem Gebran Nakhle Moussa Hanna Yazbek Tawil Hamdan Zein '
    'Hajjar Hamadeh Safadi Dagher Samaha Salameh Rahme Antoun Saad Kanaan Harb Matar Shehadeh '
    'Touma Younes Zaidan Qassis Hourani Asfour Baroudi Bustani Mazloum Sayegh Tabet Tarazi '
    'Zakhem Ghanem Salloum Awad Eid Dib',
  'BB':
    'Phoenicia Lebanon Syria Canaan Baalbek Palmyra Ugarit Ebla Mari Krak~des~Chevaliers Hermon '
    'Sannine Qurnat~as~Sawda',
  'CA':
    'Damascus Aleppo Homs Hama Zahle Idlib Tripoli Baabda Deir~ez~Zor Daraa Orontes Litani Barada '
    'Euphrates Qalamoun Beirut Bekaa',
  'CL':
    'Hiram Elissa Khalil~Gibran Mikhail~Naimy Ameen~Rihani Abu~al~Ala~al~Maarri Ibn~al~Shatir '
    'Fakhr~al~Din Sayf~al~Dawla Abu~Firas Nizar~Qabbani Fairuz Ibn~al~Nafis',
  'harbours':
    'Tartus Jableh Banias Arwad Batroun Jounieh Sidon Tyre Byblos Latakia',
  'themes': {
    'virtues': 'Sabr Wafa Karam Adl Hikma Amana Iman Rahma Sidq',
  },
 },

 'hawaiian': {
  'officers': 'hawaiian',
  'BB':
    'Hawaii Mauna~Loa Haleakala Hualalai Kohala Waianae Koolau Nuuanu Iolani Kauai '
    'Oahu Maui Niihau Kamehameha~Rock Diamond~Head',
  'CA':
    'Honolulu Hilo Kailua Lahaina Wailuku Lihue Kaneohe Waikiki Kaunakakai Waimea Hanalei Waipio '
    'Puna Kau Hamakua Kapaa Ewa',
  'CL':
    'Kamehameha~I Kaahumanu Liliuokalani Kalakaua Kapiolani Kamehameha~III Queen~Emma '
    'Duke~Kahanamoku Keopuolani David~Malo Samuel~Kamakau Kuhio Pauahi',
  'harbours':
    'Pearl~Harbor Kawaihae Kealakekua Nawiliwili Kahului Honokohau Port~Allen Hana Kaumalapau '
    'Mahukona Kikiaola',
  'themes': {
    'virtues': 'Pono Aloha Malama Lokahi Ahonui Kuleana Kokua Laulima',
  },
 },

 'manchu': {
  'given_m':
    'Ajige Daisan Fiyanggu Ebilun Eidu Hooge Jirgalang Manggultai Songgotu Tulisen Arigun Sabu '
    'Fuheng Agui Sahaliyan Yolo Fulata Cuyen Dudu Baturu Mergen Bayan Elden Ilibu Genggiyen '
    'Dorgon Dodo Abatai Amin Tobohoi Fiongdon Suksaha',
  'given_f':
    'Bumbutai Wanrong Xingzhen Shuhui Yunzhu Lanfen Mingzhu Xiuyun Cuiyun Fengxian Zhenru Yongfen',
  'short_m': 'Dodo Amin Sabu Yolo Agui Dudu Hooge Eidu Bayan Elden',
  'short_f': 'Yunzhu Lanfen Mingzhu Xiuyun',
  'surnames':
    'Gioro Aisin Niohuru Guwalgiya Tunggiya Fuca Nara Yehe Ula Hada Hoifa Uya Donggo Hesheri '
    'Sumuru Sakda Gorolo Wanggiya Sirin Suwan Borjigit Hitara Gurgiya Irgen Hunhe Yehenara Ulanara '
    'Hadanara Hoifanara Niuhuru Gualgiya Tungiya Fucha Dargiya Bayara Baturu Mergen Cuyen Beile '
    'Beise Hiya Janggin Amban Ejen Jakuta Imi Yarhu Suihu Cuhulgiya Giyamuhu Jusheri Jakiya '
    'Ilgen Dobi Wanyan Tatara Hurha Warka Hoshori Fuciha',
  'BB':
    'Qing Daqing Manchuria Mukden Hetu~Ala Changbai Khingan Sarhu Ningyuan Yuanmingyuan Chengde '
    'Jehol',
  'CA':
    'Shenyang Jilin Harbin Changchun Liaoyang Fushun Anshan Qiqihar Mudanjiang Fuxin Tieling '
    'Liaoning Heilongjiang Amur Songhua Liao Yalu Nonni Ussuri',
  'CL':
    'Nurhaci Hong~Taiji Kangxi Qianlong Yongzheng Xiaozhuang Nalan~Xingde Fiongdon Eidu Agui '
    'Fuheng Lao~She Dorgon',
  'harbours':
    'Yingkou Dandong Dalian Lushun Huludao Zhuanghe Pulandian Suizhong Shanhaiguan Niuzhuang',
  'themes': {
    'arrows': 'Niru Sirdan Beri',
  },
 },

 'bone': {
  'officers': 'bugis',
  'BB':
    'Bone Wajo Soppeng Luwu Tellumpoccoe Latimojong Lompobattang Matajang Bungaya Lamuru Tana~Ugi '
    'Ajatappareng',
  'CA':
    'Watampone Sengkang Sinjai Maros Enrekang Sidenreng Rappang Tempe Walanae Saddang Wotu Malili '
    'Masamba Tana~Toraja Mamuju Majene Tanete Bantimurung',
  'CL':
    'Arung~Palakka La~Maddukkelleng Daeng~Parani Daeng~Marewa Daeng~Celak Daeng~Kemboja '
    'Besse~Kajuara We~Tenri~Abeng Colliq~Pujie Sawerigading La~Patau La~Tenri~Ruwa',
  'harbours':
    'Makassar Pare~Pare Bajoe Palopo Barru Bulukumba Bantaeng Jeneponto Selayar Pangkajene Pinrang '
    'Takalar',
  'themes': {
    'arrows': 'Pana Panah',
  },
 },
}

PERSONAS = {

 'benguet_a': {
  'power': 'Kingdom of Benguet',
  'title': 'Benguet A, The Terrace-and-Flood Kingdom',
  'leader': 'Queen Dona Isabel Rasoa',
  'root': 'portuguese',
  'extras': ['khmer', 'malagasy'],
  'dd_theme': 'stars',
  'fused_given_m':
    'Rafaelo Andrico Josevan Pedrony Tiagoran Duarteny Vascoro Nunosok Rithjoao Vanniano Sovanno '
    'Hasinoao Fenitro Manuelry Luisrado Miguelo Tojoao Danielo Andreth Henrico Rotanao Bentoko',
  'fused_given_f':
    'Soamaria Marisoa Luzisoa Teresoa Anasoa Isasoa Catasoa Sokhasoa Beatrith Rithana Volamaria',
  'fused_surnames':
    'Silva~Rakoto De~Rasoa Rasilva Sokhasilva Costarith Pereiraza Mendesoa Almeirith Carvalhoa '
    'Rodrimanana Fernanvong Cabraoly',
  'fused_left':
    'Silv Cost Pereir Mend Almeid Carval Fernand Rodrig Soar Cabr Nun Mour Lop Sok Chan Vann Heng '
    'Rith Rasoa Rako Rand',
  'fused_right': 'ana oly rith vong ndra sara iko ony',
  'fused_given_left': 'Joao Pedr Tiag Nun Rafa Vasc Duar Manu Andr Raj Tojo Fen Sok Rith Chan Vann',
  'fused_given_right': 'o an ith ony iko ra el',
 },

 'benguet_b': {
  'power': 'Kingdom of Benguet',
  'title': 'Benguet B, The Relic Kingdom',
  'leader': 'King Dom Sebastiao Haddad',
  'root': 'portuguese',
  'extras': ['levantine', 'hawaiian'],
  'dd_theme': 'virtues',
  'fused_given_m':
    'Eliakoa Joaonoa Jorgeo Georgelo Antoloa Michalo Nunoalo Pauloka Sebaloa Duartela Tiagoali '
    'Josefaka Marounlo Kalimaro Youssefo Rafaloa Kaianto Faridoa Samirloa Habibalo Anisokai Nabilolo',
  'fused_given_f':
    'Mariamoa Laylalani Isabelani Teresalei Nadialani Rimakai Halamoa Luzianoa Dalalani',
  'fused_surnames':
    'Haddalo Saliboa Nassarao Khoukoa De~Haddad Sleimano Maalokai Silvakoa Chehaloa Karamalo',
  'fused_left':
    'Hadd Sali Nass Khour Aoun Sleim Zaha Karam Daher Hayek Abbo Silva Costa Pereir Mend Alme '
    'Kala Kame Keol Mahoe',
  'fused_right': 'oa alo ano ika oni aka eno ali',
  'fused_given_left': 'Joao Pedr Tiag Nun Rafa Elia Geor Sebas Anto Fari Sami Kala Kai Mal Lok',
  'fused_given_right': 'o an alo oa ika ali',
 },

 'benguet_c': {
  'power': 'Kingdom of Benguet',
  'title': 'Benguet C, The Banner Kingdom',
  'leader': 'King Dom Rodrigo Aisin',
  'root': 'portuguese',
  'extras': ['manchu', 'bone'],
  'dd_theme': 'arrows',
  'fused_given_m':
    'Daisanto Ajigeo Baturino Mergenao Pedrodai Joaoge Nunobatu Tiagoran Rafagen Duarteo Vascobat '
    'Andreo Dorgano Rodrigai Lamurao Palakko Sabuano Aminho Eiduao Arigano Yoloano',
  'fused_given_f':
    'Bumbutai Wanrosa Mariazhu Luzimei Isabelan Teresaya Besseluz Tenriana Anarong',
  'fused_surnames':
    'Silvagiya Costagiya Gioro~Silva Niohusilva Tunggiya~Costa Pereira~Gioro Daengiya Nara~Mendes '
    'Palakgiya Fucalmeida Hesherrodrigues',
  'fused_left':
    'Silva Costa Pereir Mend Alme Carval Fern Rodrig Niohu Tungg Fuc Hesher Sumur Gioro Nar Yeh '
    'Palak Daeng Matt Lama',
  'fused_right': 'giya hu ro ra ri ang kko na',
  'fused_given_left': 'Pedr Joao Nun Tiag Rafa Vasc Duar Dais Ajig Bat Merg Arig Sab',
  'fused_given_right': 'o ai an ar ung ko',
 },
}
