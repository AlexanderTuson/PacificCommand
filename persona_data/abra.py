"""The Abran Empire (root: French). Negros, a home island.

Persona A, The Exile Empire              (+ Russian, Bengali)
Persona B, The Tea-and-Tattoo Court      (+ Indian, Samoan)
Persona C, The Duelling Empire           (+ Bedouin, Maguindanao)

French, Indian, Samoan and Maguindanao officers come from `officer_names`;
their ship names are written below. Russian, Bengali and Bedouin are new.
"""

CULTURES = {

 'french': {
  'officers': 'french',
  'BB':
    'France Soleil~Royal Versailles Normandie Bretagne Provence Lorraine Languedoc Dunkerque '
    'Strasbourg Verdun Austerlitz Mont~Blanc Valmy',
  'CA':
    'Paris Lyon Marseille Toulouse Bordeaux Lille Nantes Rennes Dijon Reims Orleans Tours Limoges '
    'Grenoble Avignon Amiens Rouen Caen Nancy Metz',
  'CL':
    'Richelieu Colbert Vauban Jean~Bart Duguay-Trouin Suffren Tourville Surcouf Descartes Pascal '
    'Voltaire Moliere Racine Pasteur Montesquieu Rousseau Diderot Champlain La~Perouse Bougainville',
  'harbours':
    'Brest Toulon Cherbourg Lorient Rochefort Saint-Malo Dieppe Calais Boulogne La~Rochelle '
    'Le~Havre Sete Bayonne',
  'themes': {
    'gems': 'Rubis Saphir Emeraude Perle Topaze Diamant Opale Jade Corail Onyx',
    'flowers': 'Rose Lys Jasmin Orchidee Pivoine Violette Tulipe Camelia Lilas Iris Marguerite Glycine',
    'blades': 'Epee Rapiere Fleuret Sabre Dague Estoc Flamberge Durandal Hache Lance',
  },
 },

 'russian': {
  'given_m':
    'Ivan Alexei Dmitri Sergei Nikolai Pavel Mikhail Andrei Vladimir Boris Fyodor Grigori Yuri Vasily '
    'Konstantin Leonid Anatoly Viktor Oleg Igor Maxim Gleb Roman Stepan Timofei Evgeny Arkady Lev '
    'Anton Yaroslav',
  'given_f':
    'Natalia Anna Olga Tatiana Maria Elena Irina Svetlana Sofia Katya Vera Nadia Larisa Galina '
    'Lyudmila Ekaterina',
  'short_m': 'Ivan Lev Oleg Igor Yuri Gleb Boris Pavel Anton Roman Max Fyodor',
  'short_f': 'Olga Vera Anna Nadia Katya Inna Lena Zoya',
  'surnames':
    'Ivanov Petrov Sidorov Smirnov Kuznetsov Popov Sokolov Lebedev Kozlov Novikov Morozov Volkov '
    'Solovyov Vasilyev Zaitsev Pavlov Semyonov Golubev Vinogradov Bogdanov Vorobyov Fyodorov '
    'Mikhailov Belyaev Tarasov Belov Komarov Orlov Kiselyov Makarov Andreyev Kovalyov Ilyin Gusev '
    'Titov Kuzmin Kudryavtsev Baranov Kulikov Alexeyev Stepanov Yakovlev Sorokin Sergeyev Romanov '
    'Zakharov Borisov Korolyov Gerasimov Ponomaryov Grigoryev Lazarev Medvedev Yershov Nikitin '
    'Sobolev Ryabov Polyakov Tsvetkov Danilov Zhukov Frolov Nikolaev Krylov Maximov',
  'BB':
    'Rossiya Kremlin Poltava Gangut Borodino Slava Kulikovo Chesma Sinop Peresvet Pobeda Imperator '
    'Navarin',
  'CA':
    'Moskva Petersburg Kiev Smolensk Novgorod Pskov Kazan Astrakhan Yaroslavl Vladimir Suzdal Tula '
    'Voronezh Rostov Ural Volga Don Neva Siberia Kuban',
  'CL':
    'Suvorov Kutuzov Ushakov Nakhimov Makarov Pushkin Tolstoy Dostoevsky Chekhov Tchaikovsky '
    'Mendeleev Lomonosov Pavlov Mussorgsky Rimsky-Korsakov Lazarev',
  'harbours':
    'Kronstadt Sevastopol Arkhangelsk Odessa Vladivostok Murmansk Novorossiysk Baltiysk Revel Libau '
    'Taganrog Kerch',
  'themes': {
    'gems': 'Almaz Izumrud Zhemchug Yakhont Rubin Sapfir Brilliant Granat Biryuza Malakhit Yantar Topaz',
  },
 },

 'bengali': {
  'given_m':
    'Rabindra Subhas Amit Arun Ashok Debashis Partha Sourav Anirban Biswajit Dipak Gautam Indranil '
    'Kaushik Moloy Nirmal Prabir Rajat Samir Tapan Ujjal Subir Sumit Tarun Pranab Ranjit Ajay Bimal '
    'Hemanta Jyoti Kamal',
  'given_f':
    'Ananya Sunita Mita Rina Sharmila Chandra Priya Lata Kalpana Mamata Nandita Shreya Bani Gouri',
  'short_m': 'Amit Arun Ajay Dipak Tapan Ravi Raj Anil Ashis Kamal',
  'short_f': 'Mita Rina Lata Bani Ria Gita',
  'surnames':
    'Sen Roy Das Bose Ghosh Banerjee Chatterjee Mukherjee Bhattacharya Chakraborty Dutta Datta Mitra '
    'Basu Sarkar Biswas Mondal Majumdar Gupta Guha Sengupta Dey Pal Saha Halder Paul Bhowmik Ganguly '
    'Lahiri Sanyal Maitra Nandi Chowdhury Choudhury Mallick Dasgupta Roychowdhury Debnath Bagchi Kar '
    'Kundu Laha Barman Sinha Ray Thakur Tagore Gangopadhyay Bandyopadhyay Mukhopadhyay Chattopadhyay '
    'Adhikari Banik Bhadra Samanta Pramanik Sikdar Haldar Mazumdar Chakladar Lodh',
  'BB':
    'Bangla Bengal Sundarbans Gauda Pundravardhana Pala Palashi Somapura Paharpur Vikramshila '
    'Gangasagar Lakshmanavati',
  'CA':
    'Kolkata Dhaka Chittagong Sylhet Khulna Rajshahi Barisal Dinajpur Murshidabad Darjeeling Howrah '
    'Burdwan Midnapore Comilla Rangpur Mymensingh Hooghly Meghna Padma Brahmaputra',
  'CL':
    'Tagore Subhas~Bose Nazrul~Islam Bankim~Chandra Sarat~Chandra Vivekananda Satyajit~Ray Jagadish~Bose '
    'Satyendra~Bose Rammohan~Roy Vidyasagar Sirajuddaula Titumir Surya~Sen Rokeya Lalon Shashanka '
    'Dharmapala Gopala',
  'harbours':
    'Haldia Mongla Diamond~Harbour Kakdwip Digha Patenga Tamluk Tamralipti Sagar Saptagram Hijli Bhola',
  'themes': {
    'gems': 'Hira Manik Panna Mukta Nilam Pukhraj Gomed Pola Moti',
  },
 },

 'indian': {
  'officers': 'indian',
  'BB':
    'Bharat Hindustan Himalaya Kailash Nanda~Devi Taj~Mahal Konark Hampi Khajuraho Meenakshi Panipat '
    'Haldighati Sanchi Ellora',
  'CA':
    'Delhi Mumbai Madras Pune Hyderabad Bangalore Jaipur Lucknow Agra Varanasi Amritsar Nagpur Indore '
    'Ahmedabad Mysore Kanpur Patna Bhopal Udaipur Jodhpur Indus Yamuna Godavari Kaveri Narmada',
  'CL':
    'Ashoka Akbar Shivaji Tipu~Sultan Rani~Lakshmibai Kalidasa Aryabhata Chanakya Tulsidas Kabir '
    'Mirabai Ramanujan Raman Sarojini~Naidu Tilak Gokhale Subramania~Bharati Vikram~Sarabhai '
    'Chandragupta',
  'harbours':
    'Cochin Visakhapatnam Tuticorin Mangalore Kandla Paradip Karwar Surat Calicut Pondicherry Goa '
    'Mormugao Porbandar',
  'themes': {
    'flowers': 'Kamal Champa Chameli Gulab Genda Mogra Kumud Rajnigandha Juhi Harsingar Tulsi',
  },
 },

 'samoan': {
  'officers': 'samoan',
  'BB':
    'Samoa Savaii Upolu Silisili Pulemelei Matafao Manua Apolima Tutuila Manono Aunuu Fitiuta',
  'CA':
    'Apia Falealupo Safotu Lalomanu Aleipata Lefaga Fagaloa Faleasiu Leulumoega Lotofaga Siumu '
    'Poutasi Satupaitea Palauli Vaitele Vailele Faleolo',
  'CL':
    'Salamasina Tamafaiga Lauaki Mataafa Tamasese Vainuupo Fiame Albert~Wendt Sia~Figiel Nafanua '
    'Tuimaleali Malietoa',
  'harbours':
    'Pago~Pago Asau Salelologa Mulifanua Fagamalo Leone Vatia Aua Ofu Falefa Matautu Fagatogo',
  'themes': {
    'flowers': 'Teuila Mosooi Pua Aute Ulafala',
  },
 },

 'bedouin': {
  'given_m':
    'Muhammad Ahmad Abdullah Khalid Salem Faisal Sultan Rashid Hamad Nasser Saud Turki Mansour Fahd '
    'Majid Saeed Mishal Talal Bandar Hazza Zayed Ali Omar Saleh Mutlaq Nawaf Dhari Sattam Ghazi',
  'given_f':
    'Fatima Aisha Maryam Noura Latifa Mouza Hessa Shamma Salma Amna Reem Sheikha',
  'short_m': 'Ali Omar Saud Fahd Turki Hamad Salem Saeed Zayed Majid Talal',
  'short_f': 'Noura Reem Amna Salma Hessa',
  'surnames':
    'Otaibi Qahtani Dosari Rashidi Ajmi Harbi Mutairi Shammari Anazi Murri Dawsari Subaie Zubaidi '
    'Billi Huwaitat Rwala Shalaan Sakhr Fawaz Sirhan Manasir Awamla Hamdan Naimi Mazrouei Kaabi '
    'Mansoori Dhaheri Shamsi Ketbi Falasi Muhairi Suwaidi Marri Hajri Amri Mahri Kathiri Wahibi '
    'Harthi Hinai Rashdi Siyabi Khalidi Yami Sulami Juhani Ghamdi Zahrani Asiri Shehri Balawi '
    'Tamimi Utaibi Duwaish Mahdi Jaber Salami Dhubyani Ruwaili Fuhaid Shehhi',
  'BB':
    'Arabia Najd Hejaz Rub~al~Khali Nafud Tuwaiq Wadi~Rum Hadhramaut Asir Dhofar Jabal~Shams '
    'Jabal~Akhdar',
  'CA':
    'Riyadh Hail Buraidah Unaizah Taif Abha Tabuk Najran Jizan Hofuf Qatif Dhahran Nizwa Ibri Rustaq '
    'Buraimi Al~Ain Amman Karak Maan',
  'CL':
    'Antar Imru~al~Qais Hatim~al~Tai Zenobia Al~Khansa Ibn~Majid Sulayman~al~Mahri Al~Idrisi '
    'Al~Mutanabbi Ibn~Jubayr Al~Khalil Al~Asmai',
  'harbours':
    'Jeddah Yanbu Dammam Muscat Salalah Sohar Aqaba Kuwait Doha Sur Duqm Mukalla',
  'themes': {
    'blades': 'Saif Khanjar Jambiya Shamshir Hussam Sikkin',
  },
 },

 'maguindanao': {
  'officers': 'maguindanao',
  'BB':
    'Mindanao Maguindanao Mount~Apo Ragang Matutum Liguasan Pulangi Lanao Illana Kabunsuan Parang '
    'Sarangani',
  'CA':
    'Cotabato Buluan Kidapawan Koronadal Marawi Iligan General~Santos Davao Zamboanga Dipolog Pagadian '
    'Butuan Surigao Tacurong Isulan Midsayap Tamontaka Pikit Alamada',
  'CL':
    'Sultan~Kudarat Sharif~Kabungsuan Datu~Piang Datu~Uto Datu~Ali Mastura Pendatun Tamano Dimaporo '
    'Datu~Odin',
  'harbours':
    'Polloc Glan Kalamansig Palimbang Malabang Balabagan Maasim Kiamba Maitum Lebak Baganga Mati',
  'themes': {
    'blades': 'Kris Kampilan Barong Panabas Bangkung Sundang',
  },
 },
}

PERSONAS = {

 'abra_a': {
  'power': 'Abra',
  'title': 'Abra A, The Exile Empire',
  'leader': 'Empress Natalia Sen',
  'root': 'french',
  'extras': ['russian', 'bengali'],
  'dd_theme': 'gems',
  'fused_given_m':
    'Dimitrash Sergiesh Nikolash Pavlesh Luisov Henriov Pierov Andriesh Borisen Gleban Yurindra '
    'Victorov Claudov Ivanesh Olegan Rajivan Arkadin Maximesh Remiov Alainov',
  'fused_given_f':
    'Olgamita Tatiara Annamita Irinabani Soniya Katyana Verlata Nadiya Elenika Galinari',
  'fused_surnames':
    'Sen~Rousseau Roy~Orlov De~Bose De~Sen Du~Roy Le~Tagore Tagorov Mitrasky Dasois Sengard Roysky '
    'Boseau Dutier Banerov Ghoshin',
  'fused_left':
    'Sen Roy Dutt Gup Banar Chatter Mukher Bose Tagor Mitra Gang Dey Pal Saha Biswa Mond Guha Basu',
  'fused_right': 'ov in sky yev ier eau ard ois ac ette ant',
  'fused_given_left': 'Luc Marc Jean Paul Henri Yves Guy Igor Oleg Boris Ivan Yuri Gleb Pavel Lev Remi',
  'fused_given_right': 'ash esh indra ov an in endu ik',
 },

 'abra_b': {
  'power': 'Abra',
  'title': 'Abra B, The Tea-and-Tattoo Court',
  'leader': 'Emperor Auguste Rao',
  'root': 'french',
  'extras': ['indian', 'samoan'],
  'dd_theme': 'flowers',
  'fused_given_m':
    'Rajalo Anilo Vikalo Ravisio Mohanu Henrilo Pierlo Luclo Tofiraj Aloraj Sioneraj Paulraj '
    'Marcaraj Henraj Augusraj Remiraj Guyraj Yvesan Lucaan Tuiraj',
  'fused_given_f':
    'Annalesa Mariaiti Saskiaraj Elenamele Priyalupe Lataina Sunalei Fatilea',
  'fused_surnames':
    'De~Nair De~Rao De~Iyer De~Menon Du~Tui Du~Pele Le~Shah Raoeau Nairier Tuilard Shahois Meontui',
  'fused_left':
    'Rao Nair Shah Mehta Joshi Iyer Menon Reddy Naidu Tui Leal Mata Alo Pule Tofa Fono Sapa Ioane',
  'fused_right': 'eau ier ard ois ac ette ant ine',
  'fused_given_left': 'Luc Marc Paul Henri Yves Guy Sione Tofi Alo Fono Tui Pita Lea Lopa Remi',
  'fused_given_right': 'raj endra esh an ik al ish',
 },

 'abra_c': {
  'power': 'Abra',
  'title': 'Abra C, The Duelling Empire',
  'leader': 'Emperor Hippolyte Lacoste',
  'root': 'french',
  'extras': ['bedouin', 'maguindanao'],
  'dd_theme': 'blades',
  'fused_given_m':
    'Rashidou Khalidot Hamadin Faisalon Salemar Nasserin Sultanet Omarel Alidor Zayedel Datuel '
    'Kudaret Hugomar Remiel Alainsa Louisan Guyadin Mansoret Turkian Saudine',
  'fused_given_f':
    'Noureline Aishaline Marilat Latifine Reemette Fatimelle Salmette Amnaline',
  'fused_surnames':
    'Al~Lacoste De~Harb De~Sirhan Du~Rwala Le~Sakhr Rashidard Harbier Mutaireau Sirhanois Sakhrac '
    'Fawazette Kudaret Datuois',
  'fused_left':
    'Rashid Harb Ajm Mutair Shamm Qaht Dos Zubayd Billi Rwal Sakhr Fawaz Sirhan Mansour Kaab Hamd Naim Datu',
  'fused_right': 'ard ier eau ois ac ette ant ine',
  'fused_given_left': 'Luc Marc Jean Paul Henri Yves Guy Remy Alain Hugo Louis',
  'fused_given_right': 'ullah el ar id im an udin ik ouf',
 },
}
