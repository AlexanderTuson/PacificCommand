"""Officer names, by naming tradition.

Each of the forty nations draws on one of these traditions. A tradition holds
given names and a handwritten stock of family names, plus a *builder* that
composes further family names the way that tradition actually forms them —
English place-element surnames (Ash + worth), Japanese compounds (Yama +
moto), Thai Sanskrit compounds, Sinhala compounds (Wickrama + singhe),
Polynesian prefixed forms (Ka + hale), Malay title-names (Daeng + root),
Vietnamese lineage branches (Nguyen + Huu), Okinawan place-surnames.

The builder exists because no two officers may carry the same surname, so the
surname stock, not the number of name combinations, is what a long campaign
actually consumes. The handwritten core is always drawn first; composed names
only appear once a navy has outlived it.

In the data below a '~' in a builder element stands for a space, so that each
element survives split().
"""

# --------------------------------------------------------------------------
# male given names | female given names | handwritten surnames | builder
# builder is (joiner, left elements, right elements)
# --------------------------------------------------------------------------

TRADITIONS = {

 'british': {
  'male':
    'Arthur Charles Edward Geoffrey Henry James John Richard Robert William Philip Hugh Nigel Alan '
    'Peter Francis Rupert Douglas Maurice Cecil Reginald Lionel Aubrey Guy Oliver Stephen Victor '
    'Gerald Humphrey Basil Clement Desmond Eustace Frederick Giles Harold Ivor Julian Lawrence '
    'Martin Neville Osbert Percival Quentin Roland Sidney Theodore Walter Wilfred',
  'female':
    'Margaret Eleanor Clara Dorothy Helen Violet Beatrice Constance Edith Frances Gwendolen '
    'Hester Isabel Rosamund',
  'surnames':
    'Ashworth Barrington Caldwell Devereux Everleigh Fairbairn Grantham Harcourt Inglewood Jellicoe '
    'Kingsmill Lanyon Marchant Northbrook Ollerton Pennington Quarrington Ravenhill Somervell '
    'Thorneycroft Underhill Vansittart Wyndham Yelverton Brudenell Carteret Dunstanville Fanshawe '
    'Abercrombie Bellingham Cholmondeley Dalrymple Egerton Fortescue Glanville Hawtrey Ingoldsby '
    'Kenyon Luttrell Mainwaring Netherwood Ouseley Petherbridge Rashleigh Scrivener Tollemache '
    'Wolseley Beaumont Cavendish Daubeny Entwistle Falkiner Goodenough Hollingbery Islington '
    'Jerningham Kirkpatrick Loftus Mordaunt Napier Osborne Pelham Rokeby Sackville Tyrwhitt '
    'Verney Waldegrave Yorke',
  'build': ('',
    'Ash Bram Cald Chad Dun Eller Fair Gar Hal Ives King Lang Mar North Oak Pen Quar Rave Shel '
    'Thorn Up Vane Weth Wyn Yar Brad Cran Dray Fen Hart Kirk Lind Mel Pres Salt Stan Thir Wal '
    'Whit Win',
    'ton ford worth well ridge field wood combe stead bury shaw leigh don mere croft hurst dale '
    'gate haven brook'),
 },

 'australian': {
  'male':
    'Jack Keith Ronald Bruce Donald Clive Hector Lindsay Maxwell Norman Trevor Wallace Gordon Stuart '
    'Angus Bernard Colin Dudley Eric Frank Gerald Hamish Ian Leslie Murray Owen Roy Sydney '
    'Alfred Barry Cedric Darcy Ewan Gavin Howard Jarrah Kelvin Malcolm Nathaniel Osmond Quentin '
    'Reginald Spencer Terrence Vaughan Warwick',
  'female':
    'Joan Beryl Edna Mavis Shirley Thelma Audrey Gwen Hazel Lorna Nancy Verna',
  'surnames':
    'Ambrose Bellchambers Carmody Dalgety Eastwood Farnsworth Gullet Hollingworth Ironside Jerrold '
    'Kerrigan Larkspur Macalister Nankivell Oxenbould Prendergast Quigley Rushworth Stackpole '
    'Trethowan Urquhart Verrall Wrigglesworth Yallop Boongarra Craddock Dunkley Emberson '
    'Arkwright Bardsley Chisholm Donoghue Ellerslie Fitzhardinge Greenhalgh Hollingsworth '
    'Inglis Jorgensen Kinsella Lonsdale Mottram Nicholl Ovens Pengilly Quayle Ramsbotham '
    'Strathearn Tinniswood Underwood Vallance Whitlock Yarwood Birtwhistle Cronshaw Dansey '
    'Enright Fennessy Hockaday Lawlor Mulvaney Pendergast Treloar',
  'build': ('',
    'Bar Cob Dar Gool Kur Mar Nan Par Quam Tar Wal Yar Bal Boor Cam Dun Gil Hask Jar Kend Lang '
    'Mun Nor Pem Rand Strath Tam Ulla Vern Wyn',
    'dale ford ton bourne wood hurst leigh mere brook field vale worth combe gate ridge croft '
    'stead shaw haven den'),
 },

 'american': {
  'male':
    'Chester Raymond Marc Willis Arleigh Thomas Frank Daniel Harold Norman Richmond Russell Theodore '
    'Walden Clifton Elliott Forrest Gilbert Howard Jesse Lawrence Milton Oscar Preston Sherman '
    'Vernon Wade Carlton Alton Bennett Clayton Dwight Earl Garland Hollis Judson Kermit Leland '
    'Merrill Orville Percy Roscoe Stanford Truman Virgil Wendell',
  'female':
    'Dorothy Harriet Louise Evelyn Francine Marjorie Bernice Clarice Geraldine Lucille Opal Verna',
  'surnames':
    'Ainsworth Buckmaster Callaghan Duckworth Erskine Fitzhugh Gatlin Hollingsworth Ivester Jernigan '
    'Kincannon Leatherwood Mccampbell Nesbitt Overstreet Pennypacker Quarles Rinehart Stembridge '
    'Thackeray Updegraff Vandergrift Whitcomb Yarborough Bannister Culpepper Driscoll Ellsworth '
    'Abernathy Blackwelder Carmichael Danforth Eastland Fairweather Goodrich Hargrove Ingersoll '
    'Jessup Kittredge Ledbetter Marchbanks Norcross Oglethorpe Pettigrew Ridgeway Satterfield '
    'Threadgill Underhill Vanderlinden Wainwright Yancey Brightwell Chadwick Dempster Fairbanks '
    'Hollenbeck Kirkendall Lockridge Mauldin Prentiss Shackelford Winthrop',
  'build': ('',
    'Ab Bran Carl Dun Ever Fair Gard Hask Ing Jar Kend Lan Mer Nor Over Pres Quill Rad Shel Thor '
    'Up Van Wether Whit Yar Brad Cald Cros Hart Lind',
    'ston ford well worth ridge field wood ham stead bury man leigh don mont croft hurst dale '
    'gate son brook'),
 },

 'dutch': {
  'male':
    'Abraham Cornelis Dirk Evert Floris Gerrit Hendrik Isaac Jacob Karel Lodewijk Maarten Nicolaas '
    'Otto Pieter Reinier Simon Teunis Willem Adriaan Bartholomeus Coenraad Egbert Frederik Gijsbert '
    'Hugo Joost Lambert Anthonie Barend Christiaan Dingeman Everhard Gerbrand Huibert Jurriaan '
    'Klaas Matthijs Nanne Rutger Sybrand Volkert Wouter',
  'female':
    'Anneke Geertruida Willemina Margriet Johanna Cornelia Aaltje Dieuwertje Femke Grietje Maartje '
    'Trijntje',
  'surnames':
    'Backhuysen Coenraadt Doorman Evertsen Fockema Groeneveld Heemskerck Ingenhousz Janszoon '
    'Kortenaer Loosjes Merkelbach Nieuwenhuis Oosterhout Piershil Quispel Roggeveen Schouten '
    'Tromp Uytenbogaert Verschoor Witteveen Zoutman Banckert Duyvendak Ferwerda Govaerts Houtman '
    'Aertsen Bogaerts Clercx Dieperink Eeckhout Fijnje Grevelink Hoogendijk Joostens Kerckhoven '
    'Lievens Moorrees Noordhoek Olivier Pauwels Reijnders Sweerts Teding Vermeulen Wttewaall '
    'Zwaardecroon Blankert Cruyff Doubleth Eylkens Gevaerts Huydecoper Knijff Leeuwenhorst '
    'Mesdag Nieuwland Quarles Ruysch Steenbergen Valckenier Wijnmalen',
  'build': ('~',
    'van van~der van~den de ter op~den uyt~den de~la van~de',
    'Aalst Beek Boekel Bosch Brakel Breda Brugge Buren Cappelle Delft Deurne Diemen Doorn Drunen '
    'Duyn Eyck Geel Gorkum Haarlem Hees Heyden Hoeven Horst Kampen Kerkhof Leeuwen Lingen Loon '
    'Meer Merwede Nes Noort Oosten Reede Rhijn Rooy Schaick Steen Veen Velde Venne Vliet Voorst '
    'Waal Weerd Westen Wijk Woude Zanten Zuylen Aarden Berkel Blois Bijlert Culemborg Dongen '
    'Egmond Gelder Grave Heusden Kleef Linden Marck Naarden Oever Polanen Raamsdonk Schoten '
    'Tholen Uden Vianen Wassenaer Wieringen Zevender'),
 },

 'french': {
  'male':
    'Armand Bertrand Charles Didier Etienne Fabien Gaspard Henri Jacques Laurent Marcel Olivier '
    'Philippe Raoul Sebastien Thibaut Valentin Xavier Yves Aurelien Benoit Clement Edouard Gilbert '
    'Hubert Julien Maxime Nicolas Alphonse Baptiste Cyprien Dominique Emile Gaetan Honore Isidore '
    'Leon Mathurin Prosper Rene Theophile Vincent',
  'female':
    'Amelie Celeste Genevieve Marguerite Solange Yvonne Adrienne Blanche Clotilde Eugenie Henriette '
    'Josephine',
  'surnames':
    'Beauchamp Chauveau Delacroix Esmenard Fontanges Gravelines Hautefort Jouffroy Lamarque Montbel '
    'Noailles Orvilliers Pradier Quesnel Rochambeau Saint-Clair Tourville Vaugelas Berthelot '
    'Courbet Duperre Froissart Guichen Lapeyrouse Mornay Pellerin Suffren Villaret Aubigny '
    'Boisrond Chaumont Dampierre Estaing Fleuriot Gontaut Hervieux Joinville Kerguelen Lacaze '
    'Montcalm Nervieux Ozanne Perrinon Quiberon Rossel Sartine Trehouart Valmy Willaumez '
    'Baudin Charner Desnoyers Fourichon Genouilly Jurien Lalande Morard Pothuau Rigault Touchard',
  'build': ('~',
    'de du le la des Saint de~la du~Bois de~Saint',
    'Beaufort Bellegarde Bressac Cantillon Chambray Clairval Coetlogon Corbiere Courcelles '
    'Fontenay Fourcroy Gascogne Grandville Hauteville Joinville Kervenoael Lanvaux Larochelle '
    'Lestrange Longueval Marbeuf Mauleon Montauban Montferrand Nerac Noirmont Pontcarre Preville '
    'Rochefort Rosnoen Sauvigny Senarmont Tessiers Trevilliers Valbonne Vaucresson Verneuil '
    'Vielmaison Villebois Villeneuve Argenson Blancmesnil Carvoisin Chanteloup Clermont Damremont '
    'Entrecasteaux Fresnoy Grammont Hericourt Jonquiere Kerjean Lambertye Lauriston Mirabeau '
    'Montigny Nointel Orgeval Peyrusse Quelen Rochebrune Sabran Tilly Valence Vauquelin Vitry'),
 },

 'portuguese': {
  'male':
    'Afonso Bartolomeu Duarte Estevao Fernao Gaspar Henrique Joao Lourenco Manuel Nuno Pedro Rodrigo '
    'Sebastiao Tristao Vasco Alvaro Cristovao Diogo Eduardo Francisco Goncalo Jorge Leonel Mateus '
    'Rui Simao Vicente Anselmo Baltasar Caetano Damiao Ermelindo Fulgencio Gil Inacio Lopo Martim '
    'Nicolau Paulo Reinaldo Tomas',
  'female':
    'Ines Leonor Catarina Mariana Beatriz Isabel Constanca Filipa Guiomar Luzia Teresa Violante',
  'surnames':
    'Albuquerque Barreto Cabral Dias Esteves Figueiredo Guedes Henriques Infante Lencastre Magalhaes '
    'Noronha Oliveira Pessanha Queiroz Resende Sequeira Teixeira Valadares Xavier Almeida Coutinho '
    'Faria Gouveia Lobato Macedo Pereira Saldanha Andrade Botelho Carvalho Drummond Escobar '
    'Fonseca Galvao Hortencio Ivens Jacome Lacerda Mascarenhas Nogueira Ornelas Pimentel Quintela '
    'Rebelo Serrao Tavares Vasconcelos Azevedo Brandao Camoes Delgado Furtado Guerreiro Loureiro '
    'Meneses Pinheiro Quaresma Rodrigues Sampaio Trindade Velho',
  'build': ('~',
    'Alves Barros Castro Dantas Esteves Freire Gama Lemos Melo Moura Nunes Paiva Pinto Ramalho '
    'Sarmento Silveira Soares Toscano Varela Veiga Aranha Correia Duarte Leitao Pacheco',
    'de~Sousa de~Brito de~Mello de~Castro de~Almeida de~Lima de~Matos de~Pina de~Sa de~Vilhena '
    'e~Castro e~Faria e~Lobo e~Mendonca e~Noronha e~Pinto e~Silva e~Tavora e~Vieira e~Zuniga '
    'de~Aguiar de~Bulhao de~Cunha de~Eca de~Gusmao de~Linhares de~Portugal de~Valente'),
 },

 # Modern Hawaii is a mixed place and its names say so: Hawaiian families
 # alongside the Japanese, Chinese, Portuguese, Filipino, Korean and Samoan
 # names that came with the plantations, and the haole names that came with
 # everything else. An officer list drawn from the islands looks like this.
 'hawaiian': {
  'male':
    'Kamehameha Kalakaua Keoni Makoa Kaimana Hekili Kanoa Lani Nainoa Pekelo Kawika Ikaika Keanu '
    'Alika Haloa Kailua Manu Palani Kahale Kekoa Noa Akamu Hoku Kalani Maleko Kai Koa Nalu Pono '
    'Kekai Lono Mano Keoki Iolana Kapena Likeke Malu Nohea Kimo Lanakila Makani Kaipo Hiapo '
    'Hanale Pili Uluwehi Kahiau Moke Nakoa Ekewaka Iakopa Kaleo Lopaka Mikala Peni Solomona '
    'Tomasi Wiliama Hoapili Kaiwi Mahina Ululani',
  'female':
    'Liliuokalani Leilani Kaiulani Nohea Pualani Malia Alohilani Kalena Lokelani Noelani Ululani '
    'Hoku Kaimana Maile Nalani',
  'surnames':
    'Kekuaokalani Kahanamoku Naihe Kaahumanu Boki Kalanimoku Keeaumoku Paki Kinau Namakeha Hoapili '
    'Kaumualii Keliiahonui Laanui Makaainana Opunui Pauahi Kuakini Halualani Kaneakua Lilikalani '
    'Mahoe Nahinu Olohana Pilipo Waiau Kawelo Humehume '
    'Kealoha Kalama Kamaka Kanahele Kahele Keala Kelii Kaina Kaeo Akana Akau Alapai Aiona Apana '
    'Ahuna Naeole Nahale Pahukoa Palakiko Poepoe Puaoi Kauhane Kauwe Makuakane Mano Naone Nakoa '
    'Kawaa Kamakau Kaopuiki Kaaihue Kailimai Kahoano Kaholokula Kekaula Keliihoomalu Kahalewai '
    'Kaiwi Kanakaole Kaui Keawe Kekipi Kua Lono Mauna Niheu Pali Puna '
    'Nakamura Tanaka Yamamoto Watanabe Fujimoto Kaneshiro Nishimura Oshiro Sakamoto Shimabukuro '
    'Tamashiro Uyeda Yoshida Higa Miyashiro Morikawa Okamura Teruya '
    'Silva Souza Medeiros Freitas Pacheco Correa Perreira Cabral Rodrigues Gouveia Vierra Botelho '
    'Fernandez Ramos Reyes Cruz Castro Bautista Pascua Domingo Agustin Cabanilla Galdones '
    'Lum Ching Chun Choy Yee Pang Tom Young Au Wong Chang Leong Zane '
    'Kim Pak Choi Yim '
    'Fuailetolo Tuimaleali Seumanutafa Faleolo',
  'build': ('',
    'Ka Ke Kai Kau Kea Kala Kani Mala Nana Pua Wai Hoku Lani Mahi Nawa Olo Pali Uli',
    'hale loa nui ula wai pono moku kai lani nalu hoku ola luna mana pua hiwa kea maka nani wehi '
    'alii honua'),
 },

 'maori': {
  'male':
    'Tane Rangi Manu Kahu Tama Hemi Rewi Wiremu Anaru Hone Matiu Nikau Pita Rawiri Tipene Wirihana '
    'Hoani Kereama Mahuta Ngatai Paratene Ruka Tamati Waaka Ihaka Kaponga Marino Tuhoe '
    'Arapeta Eruera Hakopa Hoterene Kingi Maaka Nehemia Piripi Raniera Taiawhio Tawhiri Werahiko',
  'female':
    'Hinemoa Aroha Mere Rangimarie Ngaio Waimarie Ataahua Hiwa Kahurangi Marama Rongo Tui',
  'surnames':
    'Ngatai Rangihau Tawhai Kaihau Pomare Heke Waititi Mahuika Tainui Ratana Parata '
    'Kahukura Whetu Moananui Tahuri Rakena Hikuroa Paerata Tuwhare Wharepapa Kingi '
    'Horomia Manaia Puketapu Rewiri Taiaroa Ngarimu Hohepa Karetai Materoa Ngawaka Pakaru '
    'Rautahi Tamihana Waerea Whaanga Hapeta Kaa Manihera Nikora Potaka Ruru Tangaere Waaka '
    'Wikiriwhi Haereroa Kereopa Matenga Ngata Pirihi Takarangi Tipene Wanoa',
  'build': ('',
    'Te Nga Whaka Rangi Tu Tiki Hiku Kohu Mara Puke Roto Wai Ara Hine Maru Toi Kara Mata Pou Whare',
    'marama rangi noa whenua awa kura moana tahi roa nui iti pai mana tapu wera hau puna rua '
    'wehi ora kiwa tonga atua heke kino nuku raupo toka whiti'),
 },

 'tongan': {
  'male':
    'Taufaahau Tupou Siaosi Viliami Sione Maafu Tevita Semisi Alipate Feleti Havili Latu Manu Paula '
    'Saia Tomasi Uaine Vuna Lopeti Mosese Netane Pita Salesi Fifita Kalisi Langi Soakai '
    'Afu Finau Heamasi Inoke Kaufusi Lisiate Mafi Naati Penisimani Sitiveni Taniela Veisinia',
  'female':
    'Salote Ana Mele Lavinia Sela Fifita Anaseini Halaevalu Losaline Nanasi Tupou Vika',
  'surnames':
    'Vaea Tungi Fotofili Luani Fakafanua Tuita Veikune Nukulau Afeaki Halaevalu Kauvaka Lavulavu '
    'Mataele Niumeitolu Ongosia Pohiva Tapueluelu Ulukalala Vaipulu Fusitua Hausia Kolo Lutui '
    'Matoto Pahulu Takitaki Vailea Finefeuiaki Havea Kavaliku Maile Nauvakatuku Otuhouma '
    'Puloka Sevele Tonga Uata Vaka Faletau Helu Katoa Manu Palu Tahaafe Vaenuku',
  'build': ('',
    'Tui Fale Mata Vaka Maka Lau Tale Hala Lango Nuku Puna Taka Vai Fono Hoko Ma Nga Pou Si Tu '
    'Ha Ka Lo Mo Ta Ve',
    'mahina langi moana fonua hopo tahi lelei nofo sina vaka kolo mafi toka utu nima lahi loto '
    'fisi havea maka pule atu feke hake molu tapu vave'),
 },

 'samoan': {
  'male':
    'Malietoa Mataafa Tanumafili Tupua Faumuina Leiataua Lauaki Afioga Ioane Fetu Lagi Masoe Nonu '
    'Pita Sefo Talo Vaai Alofa Esera Lemi Mika Peni Saluafata Tavita Uele Faleolo Iosefa Leota '
    'Aiono Fuimaono Iakopo Lauano Maposua Nofoaiga Patolo Sialii Tuala Vaelua',
  'female':
    'Salamasina Sina Lupe Tausala Fiafia Moana Alofa Faatamalii Leota Mulipola Sauina Teuila',
  'surnames':
    'Tuimaleali Fuimaono Taufua Seumanutafa Toomalatai Asiata Faumuina Galumalemana Hunkin Iuli '
    'Lealaitafea Meleisea Nanai Peseta Reupena Sapolu Tagaloa Ulugia Vaitautolu Aiono Esera '
    'Faaiuaso Leaupepe Moefaauo Papalii Siaosi Tuala Vaimili Aumua Fepuleai Laauli Matautia '
    'Nonumalo Polataivao Salanoa Toleafoa Vui Alaimalo Faleolo Leotele Namulauulu Patu Seiuli '
    'Taulapapa Vaovasa',
  'build': ('',
    'Tu Fa Le Ma Sa Va Ta Nu Pu Si Ao Fe La Mo Ne Po So Ula Vai Afi Ie Lu Se To',
    'mualia lelei moana sina alofa manu tagata faleu tasi nofo lagi pule mata vasa toafa sili '
    'maono galu lima pese tino aiga fetu malo nuu sami tuala'),
 },

 'tahitian': {
  'male':
    'Pomare Teriitaria Tapoa Tati Vairaatoa Mahine Hitoti Marama Teva Aunoa Faatau Hiro Manea Nuutea '
    'Oropaa Rere Tane Tauraa Vehiatua Ariipaea Haamanemane Metuaaro Puni Taaroa Teihotu Tupaia '
    'Utami Vaihere Ariitea Heremoana Mataoa Noanoa Paoa Raiarii Terai Vairoa',
  'female':
    'Aimata Teriimaevarua Moerani Hinatea Vaite Tehani Arearea Mareva Poema Tiare Vaiana Hereiti',
  'surnames':
    'Teriierooiterai Marama Salmon Taaroa Teriitahi Vaitoare Hapai Mahuta Nuuroa Opuhara Papeiha '
    'Raiatea Tahitoe Tetuanui Utiaroa Varua Ahutoru Faanui Hitiaa Maheanuu Papara Taravao Teahupoo '
    'Tiarei Toahotu Vairao Puna Rehia Amaru Faaruia Haumani Maiotui Oopa Tepa Tinorua Vanaa '
    'Atiti Firiapu Hauata Mareva Pahuiri Tefaatau Tuheiava Vahine',
  'build': ('',
    'Te Tera Vai Mai Ari Fa Hei Mo Nu Pa Ra Ta Tu Ua Va Ho Ma Pu Re To',
    'rai moana nui roa iti tea mana hine rua tahi vara poe hiva fenua miti atua hau noa pua rei '
    'tara vahi hoa maru nuu papa tini uru'),
 },

 'fijian': {
  'male':
    'Cakobau Seru Ratu Epeli Josefa Inoke Ilaitia Manasa Nemani Peni Semi Taniela Viliame Waisale '
    'Apenisa Eroni Isikeli Jone Kolinio Maika Netani Osea Penaia Savenaca Timoci Vuki Jiuta Marika '
    'Aminiasi Filipe Joeli Kiniviliame Livai Mosese Rusiate Sakiusa Tevita Waisea',
  'female':
    'Adi Litia Salote Mereani Asenaca Torika Ateca Kelera Luisa Makereta Senimili Vasiti',
  'surnames':
    'Tanoa Mara Ganilau Vosanibola Tuisawau Rabuka Bulewa Dawai Kepa Lalabalavu Macuata Naulivou '
    'Qereqeretabua Ratudradra Savu Tabakaucoro Uluivuda Vakatale Waqanisau Bainimarama Cagilaba '
    'Delainabete Komaisavai Nailatikau Rokotuivuna Seruiratu Tuilevu Vereniki Baleiwai Cokanasiga '
    'Driti Kotobalavu Lesuma Matanitobua Naivalu Qalirea Rasova Tagicakibau Vunibobo Yalimaiwai',
  'build': ('',
    'Na Vu Ra Tui Ro Ka Ma Se Ta Vi Bu Dre Lo Nai Qa Wai Bo Ci Du Le Mata Vei',
    'bukete lailai levu moana savu tabua vatu waqa yasa koro loa naca ratu sese tiko vale '
    'bale cagi dina kula masi nuku bete drau kece liwa mana qori sala tui vanua wasa yaco'),
 },

 'ryukyuan': {
  'male':
    'Sho Chatan Gushikawa Haebaru Ishikawa Kadena Kumejima Miyagi Nakagusuku Onaga Shimabukuro '
    'Tamagusuku Uehara Yonaguni Arakaki Chinen Funakoshi Higa Itokazu Kyan Motobu Nakasone Oroku '
    'Shiroma Taira Uechi Yamashiro Zukeran Afuso Ginoza Hanashiro Iha Kinjo Miyara Nago Ota '
    'Sakihara Tomigusuku Uza Yagi',
  'female':
    'Kamado Ushi Nabe Tsuru Matsu Kame Haru Kana Make Nabi Toku Uta',
  'surnames':
    'Sho Kochi Tomigusuku Urasoe Yomitan Ginowan Haneji Ie Katsuren Makishi Nago Ogimi Sashiki '
    'Tomari Uruma Yabu Azato Chibana Gibo Hentona Kin Misato Nakijin Ozato Shuri Tancha Unten '
    'Wakugawa Adaniya Benoki Chinen Deruchi Gushiken Henza Izumi Kaneku Maeda Nakandakari '
    'Oyakawa Shinzato Tengan Uehara Yonamine Zamami',
  'build': ('',
    'Nak Kane Shima Gushi Taira Ara Higa Toma Oki Yona Chat Kade Ishi Uru Miya Yama Kin Gin '
    'Haeb Tama Ona Shiro Uec Chin Mot Oro Zuke Kuro',
    'gusuku shiro jima hara kawa yama baru dake mura zato moto take saki tani naka oka bukuro '
    'gawa sone kaki'),
 },

 'japanese': {
  'male':
    'Akira Daisuke Eiji Goro Hiroshi Isoroku Jiro Kenji Masao Noboru Osami Ryunosuke Shigeru Tadashi '
    'Takeo Toshio Yasuji Yoshio Chuichi Gunichi Kiyoshi Matome Nobutake Raizo Sentaro Tamon '
    'Teruhisa Zenshiro Akio Fumio Haruo Ichiro Katsuo Mamoru Naoki Saburo Shiro Tetsuzo Yukio '
    'Hideo Kaoru Minoru Susumu',
  'female':
    'Hanako Kimiko Sachiko Yukiko Tomoko Aiko Fumiko Keiko Masako Noriko Setsuko Yoshiko',
  'surnames':
    'Abukuma Fujimoto Hashimoto Ichinose Kamiya Kurosawa Matsunaga Nakagawa Okamura Sakonji Tachibana '
    'Uehara Watanabe Yamagishi Arakawa Chikuma Doihara Ebisawa Funakoshi Hiraga Inagaki Kondo '
    'Morishita Nishimura Ozaki Shiraishi Tanigawa Ushijima Enomoto Goto Hosogaya Ibuki Kakuta '
    'Mikawa Nagumo Omori Shima Takagi Ugaki Yamaguchi',
  'build': ('',
    'Yama Tani Kawa Shima Mori Matsu Take Fuji Hashi Naka Saka Miya Hara Ishi Oka Sugi Kuro '
    'Shira Hama Ike Kami Shimo Nishi Higashi Kita Minami Uchi Soto Haya Waka Fuku Toyo Naga Kuri',
    'moto mura ta kawa yama shima bayashi saki guchi zaki hara oka be no uchi gawa tani sawa '
    'hashi da i'),
 },

 'chinese': {
  'male':
    'Boyang Changqing Dehua Enlai Fuquan Guozhu Hongbin Jianguo Kaiming Liwei Mingyuan Peiyuan '
    'Qingshan Rongzhen Shaoqi Tianyou Weiming Xiaotong Yaoting Zhenhai Chongwen Fenglin Haoran '
    'Jingwei Lanting Shuren Wenbo Yuanzhang Anguo Bingwen Chengde Dongsheng Guangyu Hanlin '
    'Jiarong Kunpeng Longwei Maoshan Pengfei Ruilin Shilin Tingyun Xuanwu Yizhou Zhiyuan',
  'female':
    'Meiling Xiuying Lanfang Yuzhen Shuqin Huilan Caiyun Fengying Jinghua Qiuyue Wanrong Yanling',
  'surnames':
    'Bai Cheng Ding Fang Guan Han Jiang Kong Lin Mao Ouyang Pan Qiu Ren Shen Tang Wei Xu Yan Zhou '
    'Cao Dou Feng Gu Huang Jin Lu Mu Ai An Ao Bao Bi Bian Bo Cai Cen Chai Chang Chao Chen Chi Chu '
    'Cui Dai Dang Deng Di Dong Du Duan Fan Fei Fu Gao Ge Geng Gong Gou Guo Hao He Hou Hu Hua Hui '
    'Huo Ji Jia Jian Jiao Jie Ju Juan Kang Ke Kou Kuang Lai Lan Lang Lao Lei Leng Li Lian Liang '
    'Liao Lie Liu Long Lou Luo Lv Ma Man Mei Meng Mi Miao Min Ming Mo Nan Nie Ning Niu Nong Ou '
    'Peng Pi Ping Pu Qi Qian Qiao Qin Qing Qu Quan Rao Rong Ruan Rui Sha Shan Shang Shao She Shi '
    'Shu Shuai Si Song Su Sui Sun Suo Tai Tan Tao Teng Tian Tong Tu Wan Wang Wen Weng Wu Xi Xia '
    'Xian Xiang Xiao Xie Xin Xing Xiong Xue Xun Ya Yang Yao Ye Yi Yin Ying Yong You Yu Yuan Yue '
    'Yun Zang Zeng Zha Zhai Zhan Zhang Zhao Zhen Zheng Zhi Zhong Zhu Zhuang Zou Zhuge Sima '
    'Shangguan Dongfang Huangfu Nangong Situ Sikong Xiahou Zhongsun Linghu Yuchi Gongsun Murong '
    'Duanmu Wanyan Helian Yuwen Changsun Puyang Hequ Taishi Shentu',
  'build': ('',
    'Zi Jian Wen Hai Shan Dong Nan Xi Bei Jing An Chang Ming Qing Rui Tai Xing Yong Zhen Fu Guang '
    'Hong Jin Kai Li Mao Ning Ping Shun Tong',
    'bo chen dao feng gang hai jian kun lin ming nan ping qiang rui shan tai wei xin yang yuan '
    'zhen zhou'),
 },

 'thai': {
  'male':
    'Anuphong Boonmee Chakri Decha Ekachai Kamol Luang Manop Narong Phichai Prasert Rattana Somchai '
    'Suthep Thaksin Udom Virote Wichai Yutthana Chalerm Damrong Kasem Niran Pairoj Sakchai Thawin '
    'Wasan Anurak Adul Banchong Chatchai Dusit Kriangsak Montri Nopadol Panya Sombat Surasak '
    'Thanom Weerachai',
  'female':
    'Siriporn Malee Pensri Wanida Suda Araya Chalida Kanya Nittaya Prapai Sumalee Thitima',
  'surnames':
    'Bunnag Chakrabongse Devakula Issarangkun Jotikasthira Kridakon Lertsiri Montri Nakhonsawan '
    'Osathanugrah Phraya Rajanubhab Sanitwong Thongchai Ubonrat Vajiravudh Wongsuwan Yommarat '
    'Amatyakul Chumsai Diskul Indrasuksri Kanchanawat Leelapun Mahidol Navavongs Pramoj Rangsit '
    'Abhakorn Bhanubandh Chirapravati Kitiyakara Ladawan Paribatra Svastivat Tongyai Varavarn',
  'build': ('',
    'Raja Siri Suk Thep Chai Phong Wong Kula Nanta Anan Prasert Charoen Sombat Ratana Nava Pitak '
    'Boon Thaworn Amara Bura Chakra Deva Isara Kam Lert Maha Nara Pat Rung Sakda Tham Veera',
    'wong kul chai phan rat sak thep wat pong sri yut chit porn kiat charoen nan dej muni wanit '
    'sombat'),
 },

 'vietnamese': {
  'male':
    'Hung Quang Minh Thanh Trung Tuan Dung Hoang Khanh Long Nam Phuc Quoc Son Thai Tien Vinh Bao '
    'Cuong Dinh Giang Hieu Khoa Linh Ngoc Phong Tho Viet An Binh Chien Duc Hai Huy Kien Loc Manh '
    'Nhat Phu Tai Thang Trong Vu',
  'female':
    'Lan Mai Thuy Hoa Nga Trang Bich Dao Hanh Kim Phuong Tuyet',
  'surnames':
    'Nguyen Tran Le Pham Hoang Phan Vu Dang Bui Do Ho Ngo Duong Ly Truong Dinh Luu Mac Trinh Cao '
    'Chu Dao Giang Ha Khuc Luong Ma Thai Ton Quach Ta Tong Vuong Lam Doan La Luc Nghiem Phung Thach',
  'build': ('~',
    'Nguyen Tran Le Pham Hoang Phan Vu Dang Bui Do Ho Ngo Duong Ly Truong Dinh Luu Mac Trinh Cao '
    'Chu Dao Ha Luong Thai Ton Quach Tong Vuong Lam',
    'Huu Phuc Quang Van Duc Dinh Khac Ngoc Xuan Ba Dang Tien Thanh Cong Gia Hong Kim Minh Nhu Thi'),
 },

 'khmer': {
  'male':
    'Jayavarman Suryavarman Yasovarman Indravarman Rajendravarman Udayaditya Dharanindra Ang Chey '
    'Norodom Sisowath Ponhea Srey Thommo Vireak Bunthoeun Chanrith Davuth Kosal Makara Narith Pisey '
    'Rithy Samnang Thary Veasna Sophal Chamroeun Borey Dara Kimsan Leap Mony Panha Rath Sambath '
    'Sovann Visal',
  'female':
    'Devi Sokha Bopha Chanthou Mealea Sreypov Kanitha Leakhena Nary Phalla Sophea Theary',
  'surnames':
    'Varman Chakrapong Duong Hun Kosamak Monivong Norodom Ponhea Ratanak Sisowath Thiounn Ung '
    'Vann Yukanthor Bunchhay Chhim Doung Keo Lon Meas Nhiek Oum Pich Ros Sam Tep Uch Veng Chea '
    'Hor Kang Lim Mao Nou Prak Sao Sok Suon Tith Yim',
  'build': ('~',
    'Sok Chea Hun Keo Meas Ros Sam Tep Ung Vann Yim Prak Chhim Nhem Oum Pich Say Thy Ly Mao Nou '
    'Seng Tith Vong Yun Kim Lon Phan Suon Horn',
    'Bunthan Chanda Dara Kosal Leang Mony Narith Pheap Ratana Samnang Sophal Thida Veasna Visal '
    'Bopha Chantrea Kimsan Makara Panha Sovann'),
 },

 'cham': {
  'male':
    'Jaya Indravarman Che Bong Nga Klong Garai Rome Binasuor Harivarman Kandarpadharma Lakshmindra '
    'Manggalavarman Narapativarman Prithivindra Rudravarman Simhavarman Vikrantavarman Ang Dharma '
    'Isvara Kaundinya Mahendra Nagara Pandurang Sri Thuan Vijaya Yang Amra Bhadra Cakra Devaraja '
    'Hari Iswara Mahisa Purandara',
  'female':
    'Mih Sucih Ratna Tapasi Haliha Bia Nandini Sarasvati Tribhuvana Uma',
  'surnames':
    'Nagar Garai Rome Dharma Kaundinya Lakshmi Mahavira Panduranga Rudra Simha Thuan Vijaya '
    'Amaravati Binh Cham Hoa Indrapura Kauthara Lam Nha Phan Quang Tra Vinh Yang Bal Harek '
    'Kraong Mbaok Patao Ralaow Sahi Tabeng Urang',
  'build': ('~',
    'Po Ja Mah Ong Che Bal Dam Ek Hu Inra Kay Lu Mun Nai Ov Ra Sa Tuan Ur Wan',
    'Nagar Rome Garai Klong Dharma Vijaya Kauthara Pandurang Amra Bhadra Cakra Hari Indra Mahisa '
    'Purandara Ratna Sri Thuan Uma Yang Bia Haliha Sucih Tapasi Isvara Kandarpa Lakshmi Manggala '
    'Narapati Prithivi'),
 },

 'sinhala': {
  'male':
    'Senarath Vikrama Rajasinghe Parakrama Dutugemunu Mahinda Nissanka Sena Udaya Vijaya Bandara '
    'Dharmapala Gajabahu Kirti Lankapura Moggallana Pandita Ruwan Sangabo Tissa Upatissa Wimala '
    'Anura Chandana Devinda Gamini Jagath Kelum Asela Buddhika Dinesh Harsha Lakshman Nimal '
    'Pradeep Sarath Thilak Upali',
  'female':
    'Anula Sirimavo Ranjani Kusuma Nilmini Yasodara Chandrika Deepika Iranganie Malini Padmini '
    'Shanthi',
  'surnames':
    'Bandaranaike Dissanayake Ekanayake Gunasekera Hettiarachchi Jayawardena Kodituwakku '
    'Liyanagamage Mahanama Navaratne Panditharatne Ranasinghe Samaraweera Tennakoon Udugama '
    'Weerasinghe Abeysekera Colombage Dharmaratne Goonetilleke Herath Jayasuriya Kulatunga '
    'Munasinghe Perera Rajapaksha Seneviratne Wickramasinghe Amarasekera Balasuriya Cooray '
    'Fonseka Gamage Illangakoon Karunaratne Mendis Obeysekera Pathirana Silva Wijesinghe',
  'build': ('',
    'Wickrama Guna Jaya Siri Dharma Rana Kumara Priya Sena Bandara Abhaya Chandra Deva Hema Indra '
    'Kala Loku Maha Nanda Pala Ratna Samara Tissa Udaya Vijaya Weera Yasa Amara Buddhi Giri',
    'singhe wardena tunga ratne dasa pala nayake weera chandra kone sekera bandara dharma kumara '
    'siri wansa pathirana tilleke mannage gamage'),
 },

 'indian': {
  'male':
    'Arjun Bhaskar Chandra Devendra Girish Harish Ishwar Jagdish Kailash Mahendra Narendra Pratap '
    'Raghunath Shankar Vikram Yashwant Ajit Balwant Dinkar Govind Hemant Krishna Madhav Nilkanth '
    'Prabhakar Ramesh Sudhir Trilochan Anant Bhalchandra Dattatreya Gajanan Keshav Mukund Narayan '
    'Purushottam Ravindra Shridhar Vasant Yogesh',
  'female':
    'Lakshmi Sarojini Kamala Indira Savitri Rukmini Anasuya Damayanti Janaki Malati Padmavati Sushila',
  'surnames':
    'Bhonsle Chauhan Deshmukh Gaekwad Hazarika Iyengar Jadhav Khambatta Malhotra Nambiar Oberoi '
    'Pillai Rathore Sarabhai Tandon Varma Wadia Yadav Bhandarkar Chatterjee Dalvi Ghoshal '
    'Kulkarni Mukherjee Narayanan Pathak Ranade Sengupta Agnihotri Banerjee Chakravarti Dutta '
    'Ganguly Hiremath Joshi Krishnamurthy Lahiri Majumdar Nagarkar Phadnis Raghavan Subramaniam '
    'Trivedi Venkatesan',
  'build': ('',
    'Nag Pun Kol Sol Jam Rat Bel Amra Dhar Gond Hing Jal Kar Lat Mal Nan Osm Par Rai Sang Thane '
    'Ush Vas Wardha Yav Ahm Bhus Chan Dhul Erna',
    'kar ker walla wala pure gaonkar desai patil shetty naik rao bhat pande joshi apte gokhale '
    'deshpande nath'),
 },

 'burmese': {
  'male':
    'Aung Bo Chit Hla Kyaw Maung Myint Nyein Ohn Pe Saw Soe Than Thaung Tin Tun Win Zaw Hteik Kaung '
    'Lwin Moe Nay Sein Thura Yan Aye Khin Ba Hman Kyi Lay Min Naing Ngwe Phone Sann Thet Wai Ye',
  'female':
    'Mya Nilar Thida Khine Sanda Yee Aye Hla Myint Nwe Phyu Tin',
  'surnames':
    'Shwedagon Pyinmana Mogaung Thanlyin Hanthawaddy Sagaing Taunggyi Myitkyina Magwe Kalaw Hpaan '
    'Bhamo Loikaw Pakokku Mawlamyine Myaungmya Monywa Kyaukse Prome Yenangyaung Tharrawaddy '
    'Minbu Katha Pyapon Thayet Shwebo Dedaye Natmauk Amarapura Bassein Chauk Henzada Insein '
    'Kyaukpyu Lashio Meiktila Myingyan Pyay Sittwe Taungoo Thaton',
  'build': ('',
    'Shwe Taung Myo Kyaung Nyaung Pyin Ywa Chaung Kan Kone Gyi Lay Tha Bo Hmaw Hlaing Inn Kat '
    'Let Myaing Oke Pa Sin Taw U Wa Ye Zin Daw Nga',
    'bin gyi daung zeik myo kone chaung thit gale lay pyin tan kan dan hla thaung wun yoe'),
 },

 'filipino': {
  'male':
    'Andres Bonifacio Carlos Diosdado Emilio Fernando Gregorio Hilario Ignacio Jose Lorenzo Manuel '
    'Narciso Onofre Pedro Ramon Salvador Teodoro Vicente Wenceslao Apolinario Crisanto Eulalio '
    'Isidro Leandro Marcelo Nicasio Rufino Agapito Benigno Cipriano Domingo Eusebio Faustino '
    'Graciano Hermogenes Juanito Macario Norberto Pascual Roberto Sixto Tomas Zacarias',
  'female':
    'Maria Consuelo Remedios Trinidad Esperanza Pilar Araceli Corazon Dolores Felisa Natividad '
    'Soledad',
  'surnames':
    'Abadilla Bacani Cabrera Dimagiba Escalona Fajardo Gatchalian Hernandez Ilagan Javellana Lacson '
    'Magsaysay Nepomuceno Obligacion Panganiban Quiambao Ramoso Sandoval Tolentino Umali Villanueva '
    'Ybanez Zaragoza Bautista Delgado Formoso Guevarra Hipolito Alcantara Buenaventura Concepcion '
    'Dimasalang Esguerra Festejo Gonzaga Hidalgo Imperial Jalandoni Katigbak Lagdameo Mercado '
    'Natividad Ocampo Paterno Quisumbing Regalado Salonga Tanjuatco Urbano Valenzuela Yulo '
    'Aguinaldo Barrameda Cuenco Datuin Elizalde Fortich Galang Hizon Jacinto Lontok Mabini '
    'Osmena Pardo Recto Sarmiento Tirona Zamora',
  'build': ('',
    'Dima Mag Ma Pana Bina Kali Sala Tala Pag Mala Sina Tini Dalu Hina Kati Pali',
    'culangan yuga lanta bagtas sunod bantay gawa hirap kilala lakas nguso pakit sakit talaga '
    'ulid wagas yaman bayani gamot harap inog libog masid nulat palad sigla tuloy '
    'bunot dangal liwag punay sanay tibay unlad yakap'),
 },

 'malay': {
  'male':
    'Abdullah Ahmad Bakar Daud Hamzah Hang Ibrahim Jamal Kamarul Mahmud Nordin Omar Rahman Said '
    'Sulaiman Tengku Usman Yusof Zainal Alauddin Bendahara Firdaus Haron Iskandar Khalid Laksamana '
    'Mansur Razali Adnan Bahari Dzulkifli Faizal Ghazali Hisham Idris Jaafar Kamil Latif Mokhtar '
    'Nazri Osman Rosli Shamsul Tajuddin Zulkarnain',
  'female':
    'Fatimah Zubaidah Halimah Rohani Mariam Noraini Aminah Che Khadijah Maimunah Salmah Wan',
  'surnames':
    'Abdul Rahman Hashim Ismail Jaafar Kadir Lela Mahmood Nasir Othman Perak Rashid Shamsuddin '
    'Yaakob Zulkifli Bendahara Cheng Dollah Hussein Jalil Kamaruddin Mansor Nordin '
    'Pahang Salleh Temenggong Wahab Yusuff Anuar Baharom Dzulkarnain Ghafar Hamid Jamaluddin '
    'Kamaruzaman Mustapha Nazaruddin Rahim Sulaiman Taib Zakaria',
  'build': ('~',
    'Daeng Tengku Megat Wan Nik Che Tun Awang Raja Syed Sharif Panglima Orang~Kaya Datuk',
    'Abdullah Ahmad Bakar Bendahara Cahaya Daud Embong Firdaus Ghani Hamzah Ibrahim Jaafar Kamal '
    'Lela Mahmud Nordin Omar Perkasa Rahman Sulaiman Temenggong Usman Wahid Yusof Zainal Bahari '
    'Dollah Hashim Idris Jalil Kadir Laksamana Mansur Nasir Osman Rashid Salleh Tajuddin Wahab '
    'Zakaria'),
 },

 'acehnese': {
  'male':
    'Iskandar Teuku Cut Daud Hasan Ibrahim Jauhar Malik Nyak Panglima Rencong Safiatuddin Teungku '
    'Umar Zainal Alaidin Bentara Habib Johan Keumala Lamreh Meurah Peureulak Raja Sultan Ubit '
    'Waki Yahya Abbas Bakri Daulat Hamid Jamil Keujruen Mahmud Nurdin Rasyid Syiah',
  'female':
    'Malahayati Cut Safiatuddin Pocut Nurul Ratna Keumala Laksamana Naquiah Zahara',
  'surnames':
    'Meurah Polem Lamnga Peukan Seulawah Tanoh Ulee Banda Geudong Idi Krueng Lhokseumawe '
    'Meulaboh Nagan Pidie Samalanga Tamiang Ulim Bireuen Calang Gayo Jeunieb Kutaraja Lamno '
    'Matangkuli Nisam Peusangan Simeulue Bakongan Darussalam Indrapuri Jantho Kluet Labuhanhaji '
    'Montasik Padang Seunagan Trumon',
  'build': ('~',
    'Teuku Teungku Cut Nyak Habib Pocut Said Syeikh Ampon Keujruen Panglima Uleebalang Meurah '
    'Bentara Imeum Laksamana Raja Sultan',
    'Abbas Bakri Chik Daud Hasan Ibrahim Johan Keumala Lamreh Mahmud Nurdin Peureulak Rasyid '
    'Samalanga Tanoh Umar Waki Yahya Zainal Alaidin Banda Geudong Idi Krueng Lamno Nisam Pidie '
    'Seulawah Tamiang Ulim Bireuen Calang Jeunieb Kutaraja Meulaboh Nagan Peusangan Trumon'),
 },

 'bruneian': {
  'male':
    'Bolkiah Hassanal Omar Saiful Muda Awang Pengiran Jefri Kamaluddin Mahmud Nasruddin Rahim '
    'Sharifuddin Tajuddin Yussof Abdul Besar Dato Hakim Idris Jamalul Lela Muhammad Noor Puteh '
    'Sakam Temenggong Wasli Zainuddin Anak Bahrin Duraman Hamzah Ismail Kassim Matussin Pehin',
  'female':
    'Saleha Mariam Hajah Norhayati Rokiah Damit Anak Dayang Masna Nurul',
  'surnames':
    'Bolkiah Pengiran Metassan Damit Halbi Ibrahim Jaludin Kahar Lampoh Muara Nabil Othman Petara '
    'Ramlee Seria Tutong Umar Wasli Yahya Zaini Belait Chuchu Dulamin Gafar Haji Kumbang Limbang '
    'Mahadi Nurul Abdullah Bakar Duraman Hashim Juna Kassim Mohidin Pehin Salleh Tengah',
  'build': ('~',
    'Pengiran Awang Dato Pehin Yang~Mulia Haji Abang Datin Orang~Kaya Dayang Anak Che Tuan Syed '
    'Bendahara Temenggong Laksamana Shahbandar',
    'Bolkiah Besar Chuchu Damit Dulamin Gafar Halbi Ibrahim Jaludin Kahar Lampoh Metassan Muara '
    'Nabil Othman Petara Ramlee Seria Tutong Umar Wasli Yahya Zaini Belait Kumbang Limbang '
    'Mahadi Nurul Salleh Tengah Bangar Berakas Gadong Kianggeh Mentiri Sengkurong Tanjong Ulu'),
 },

 'tausug': {
  'male':
    'Jamalul Kiram Panglima Datu Hadji Abdurahman Bantilan Israel Muhsin Sakilan Tahil Usman Alimuddin '
    'Badaruddin Hashim Julkarnain Mohammad Nasarudin Pulalun Rajah Salip Sharif Amirul Daing Gulam '
    'Hatib Jamal Maharajah Tuan Asbi Buddiman Esmail Habib Kadir Latip Munap Omar Radjik Tausug',
  'female':
    'Dayang Putli Sitti Nurul Hadja Amina Bainun Farida Jamila Rohaina',
  'surnames':
    'Kiram Maharajah Abirin Bangsawan Gulam Hadjirul Indanan Jikiri Kalingalan Luuk Maimbung Omar '
    'Parang Sakilan Siasi Tapul Ubian Abubakar Buisan Daud Hassan Jolo Lingig Marang '
    'Patikul Sulayman Talipao Adjaluddin Baddiri Hatib Ismael Kahal Lajim Muksan Pangandaman '
    'Sahibul Tulawie',
  'build': ('~',
    'Datu Panglima Maharajah Hadji Sharif Tuan Orang~Kaya Raja Amirul Daing Hatib Salip Sitti '
    'Laksamana Dayang Nakib Paduka Wazir',
    'Kiram Abirin Bangsawan Gulam Hadjirul Indanan Jikiri Kalingalan Luuk Maimbung Omar Parang '
    'Sakilan Siasi Tapul Ubian Abubakar Buisan Daud Hassan Jolo Lingig Marang Patikul Sulayman '
    'Talipao Baddiri Ismael Lajim Muksan Tulawie Balangingi Pangutaran Simunul Tawitawi '
    'Basilan Pata Sibutu Tongkil'),
 },

 'maguindanao': {
  'male':
    'Kudarat Dipatuan Datu Maguid Salipada Bangon Diko Esmael Guiamel Hadji Kasan Mastura Nasser '
    'Pakiluan Rajah Sinsuat Tocao Udtog Zainudin Abdullah Buisan Dimasangkay Guiwan Kalanduyan '
    'Mamalinta Pendatun Sultan Watamama Abad Bago Dilangalen Ebrahim Hamid Kabalu Macabangkit '
    'Pangalian Sambolawan Tomawis',
  'female':
    'Bai Putri Sarah Nasiba Farida Rohaniza Amina Johaira Noraida Zenaida',
  'surnames':
    'Sinsuat Pendatun Matalam Ampatuan Biruar Dilangalen Guiani Kalanduyan Lucman Mangudadatu '
    'Mastura Piang Rajamuda Sambolawan Tomawis Udtog Ututalum Balindong Candao Datumanong '
    'Ebrahim Guiamelon Kudarat Midtimbang Pangandaman Sema Tocao Zacaria Adiong Bansil Dimaporo '
    'Hadjirul Kabalu Macabangkit Nuling Pagayao Sarip Taya',
  'build': ('~',
    'Datu Bai Rajah Sultan Hadji Salipada Dipatuan Maharajah Panglima Sharif Watamama Kasan '
    'Mastura Amirul Gumbay Laksamana Orang~Kaya Tuan',
    'Kudarat Sinsuat Pendatun Matalam Ampatuan Biruar Dilangalen Guiani Kalanduyan Lucman '
    'Mangudadatu Piang Rajamuda Sambolawan Tomawis Udtog Ututalum Balindong Candao Datumanong '
    'Ebrahim Midtimbang Pangandaman Sema Tocao Zacaria Adiong Dimaporo Macabangkit Nuling '
    'Buayan Cotabato Illana Pulangi Simuay Tamontaka Taviran Buluan'),
 },

 'maluku': {
  'male':
    'Baabullah Nuku Mandarsyah Khairun Hamzah Saidi Taruwese Zainal Abdurrahman Djabir Gamalama '
    'Hasan Iskandar Jogugu Kapita Makole Patih Ridwan Sahu Tidore Usman Wahid Alting Barakati '
    'Doa Fagogoro Imam Laut Ahmad Bachmid Dano Hamid Joisangaji Kalfangare Mansur Sangaji Tomagola',
  'female':
    'Boki Fatima Nuraini Halima Sarifa Dewi Jou Marwah Siti Zulaikha',
  'surnames':
    'Syah Mandarsyah Alting Fagogoro Kapitalaut Marsaoly Nurdin Oesman Patty Rajaloa Sangadji '
    'Taher Umasugi Wattimena Yani Barakati Dano Gani Hatala Jafar Kalengkongan Lokollo Muhammad '
    'Noija Pattiwael Rumfabe Soleman Tuanaya Latumahina Manuhutu Pelupessy Rehatta Siahaya '
    'Tanasale Uneputty Waas',
  'build': ('',
    'Patti Latu Rum Sou Mano Hatu Lok Sala Tuan Wai Gain Kai Leti Mas Nus Ori Sap Tern Ulu Wat '
    'Bac Dor Hal Kaw Nol',
    'wael mahina fabre mokil hutu bessy olo hiya ngara sale uri pessy tuka sapi lima nusa rawa '
    'tuny weri yano'),
 },

 'bugis': {
  'male':
    'Hasanuddin Arung Andi Daeng Karaeng Latenri Bonto Petta Sombaopu Tumenanga Baso Cambang Jarre '
    'Lamaddukelleng Mappanyukki Nompo Patunru Ranreng Sawerigading Tosora Wajo Yusuf Bakri Dulla '
    'Gau Lalo Mallarangeng Nuntung Abdi Bahar Colli Jalil Mattulada Opu Pawelloi Sanrang Tenri',
  'female':
    'Besse Andi Siti Nurhayati Hadijah Sanniang Colli Daeng Petta Tenri',
  'surnames':
    'Palakka Mappanyukki Matinroe Pattingalloang Karaengta Bontonompo Lamarang '
    'Macanda Nyampa Pabbicara Ranreng Sulewatang Tumailalang Wajo Abdullah Barakati Caddi Gowa '
    'Jalante Limpo Maros Pangkep Sinjai Takalar Ujung Watang Yasin Amirullah Bulukumba Daeng '
    'Lamuru Mangkau Pallaka Soppeng Tanete',
  'build': ('~',
    'Andi Daeng Karaeng Arung Petta Opu Puang La To Baso Besse Sulewatang Pabbicara Tumailalang '
    'Datu Pattola Maddika Sombaopu',
    'Palakka Mappanyukki Matinroe Pattingalloang Bontonompo Lamarang Macanda Nyampa Ranreng Wajo '
    'Caddi Gowa Jalante Limpo Maros Pangkep Sinjai Takalar Ujung Watang Bulukumba Lamuru Mangkau '
    'Soppeng Tanete Sanrang Tenri Pawelloi Mattulada Colli Bone Cenrana Galesong Luwu Mandar '
    'Pammana Sidenreng Tosora'),
 },

 'balinese': {
  'male':
    'Agung Bagus Ketut Made Nyoman Putu Wayan Gusti Anak Dewa Ida Jelantik Klungkung Mangku Ngurah '
    'Panji Rai Sanur Tjokorda Udayana Warmadewa Astika Bandesa Candra Gede Karang Oka Raka '
    'Alit Bagia Darma Kompiang Lanang Nengah Pasek Sudana Wisnu',
  'female':
    'Ayu Sari Kadek Luh Komang Dayu Ketut Made Nyoman Putu',
  'surnames':
    'Jelantik Ngurah Pemecutan Karangasem Buleleng Tabanan Mengwi Badung Klungkung Gianyar Bangli '
    'Sukawati Pemayun Warmadewa Astawa Dalem Kaler Manuaba Oka Panji Rai Sidemen Tangkas Udiana '
    'Wirya Arsana Dangin Kesiman Bangkasa Cokorda Gelgel Kapakisan Marga Negara Payangan Semarapura',
  'build': ('~',
    'Gusti Dewa Anak~Agung Ida~Bagus Cokorda Ngurah Pande Pasek Sang Gde Bagus Putu Ketut Nyoman '
    'Made Wayan Ida~Ayu Dewa~Gede',
    'Jelantik Pemecutan Karangasem Buleleng Tabanan Mengwi Badung Klungkung Gianyar Bangli '
    'Sukawati Pemayun Warmadewa Astawa Dalem Kaler Manuaba Oka Panji Rai Sidemen Tangkas Udiana '
    'Wirya Arsana Kesiman Gelgel Kapakisan Negara Semarapura Batuan Denpasar Kuta Mambal '
    'Payangan Sanur Ubud Yehembang'),
 },

 'javanese': {
  'male':
    'Airlangga Bagus Cakra Dipa Gajah Hayam Jayanegara Kertanegara Mahesa Narapati Prabu Raden '
    'Sanjaya Tribhuwana Wisnu Arya Brawijaya Danureja Girindra Jaka Kusuma Mangkunegara Panji '
    'Pringgo Sastro Tumenggung Wiranata Yudhistira Bambang Darmo Harjo Joko Kartono Ngabehi '
    'Purnomo Slamet Suryo Widodo',
  'female':
    'Gayatri Sekar Ratih Dyah Nawang Pramudita Endang Retno Sri Wulan',
  'surnames':
    'Wijaya Mangkubumi Hadiningrat Cakraningrat Suryawijaya Pringgodigdo Notonegoro Sasraningrat '
    'Wiryoatmojo Danuwinata Hamengku Kartanagara Lokeswara Mertokusumo Natapraja Prawiranegara '
    'Reksonegoro Sosrokartono Tirtoatmojo Widyodiningrat Adiwijaya Brotodiningrat Cokroaminoto '
    'Darmokusumo Gondokusumo Joyoboyo Martowidjojo Puspokusumo',
  'build': ('',
    'Adi Brata Cakra Danu Giri Hadi Joyo Karta Luhur Mangku Nata Prawira Puspa Raden Sastro Surya '
    'Tirto Wira Yudha Bagus Candra Dipo Guno Harjo Kusuma Loka Marto Noto Praba Sosro',
    'ningrat negara kusuma wijaya atmaja diningrat nagoro winata praja sasmita dirja darmo kerto '
    'susilo wardoyo santoso prabowo saputro'),
 },

 'sundanese': {
  'male':
    'Siliwangi Surawisesa Prabu Jaya Dipa Kusumah Lingga Mundinglaya Natanegara Purwa Raksa Sanghyang '
    'Tanduran Wangsa Yudha Anggadipa Banyak Cakrabuana Ginggi Haur Kuda Munding Panembahan Rangga '
    'Sastra Tumenggung Wiranata Yasa Asep Dadang Entis Kurnia Oman Tatang Ujang',
  'female':
    'Dyah Nyi Pohaci Ratna Sekarwangi Mayang Euis Imas Neneng Tati',
  'surnames':
    'Kusumahdinata Natanegara Wiranatakusumah Adiwinata Danuningrat Gandakusumah Haryadi Jayasasmita '
    'Kartadilaga Lenggang Martanagara Nitinagara Pamerat Raksanagara Sastrawinata Tanuwijaya '
    'Umbara Wangsakerta Yudanagara Argalingga Cakradipa Dipakusuma Galuh Kartasasmita Limbangan '
    'Pamanukan Suriakusumah Wanayasa',
  'build': ('',
    'Adi Arga Cakra Danu Dipa Galuh Ganda Harya Jaya Karta Lingga Marta Niti Pamer Raksa Sastra '
    'Suria Tanu Wangsa Yuda Banyak Ginggi Kuda Munding Panem Rangga Tandu Umba Wira Yasa',
    'winata nagara kusumah dilaga sasmita wijaya dinata praja laya kerta buana ningrat sari pura '
    'wangi yasa dipa raja'),
 },

}

# Which tradition each nation draws its officers from, by nation index.
NATION_TRADITION = [
 'british','australian','maori','indian','burmese','filipino','dutch','japanese','chinese','thai',
 'american','french','portuguese','hawaiian','tongan','samoan','tahitian','fijian','maori',
 'ryukyuan','javanese','malay','malay','malay','acehnese','bruneian','tausug','maguindanao',
 'maluku','maluku','bugis','bugis','balinese','sundanese','javanese','khmer','cham','vietnamese',
 'thai','sinhala',
]

_BANKS = {}
_GIVEN = {}


def _elements(text):
    return [word.replace('~', ' ') for word in text.split()]


def surname_tiers(key):
    """(handwritten stock, composed overflow) for this tradition, deduplicated.

    A navy draws the handwritten names first and only reaches the composed
    ones after it has buried several hundred officers, so what a player
    actually reads is the written-out stock.
    """
    if key in _BANKS:
        return _BANKS[key]
    tradition = TRADITIONS.get(key) or TRADITIONS['british']
    seen = set()
    core = []
    for name in tradition['surnames'].split():
        if name.lower() not in seen:
            seen.add(name.lower())
            core.append(name)
    tail = []
    joiner, left, right = tradition['build']
    for a in _elements(left):
        for b in _elements(right):
            # 'Yamayama' and the like: skip a part that merely echoes itself.
            if joiner == '' and b.lower() == a.lower():
                continue
            name = a+joiner+b
            if name.lower() not in seen:
                seen.add(name.lower())
                tail.append(name)
    _BANKS[key] = (core, tail)
    return _BANKS[key]


def surname_bank(key):
    """Every family name this tradition can field, handwritten stock first."""
    core, tail = surname_tiers(key)
    return core+tail


def given_names(key):
    """(male, female) given names for this tradition."""
    if key not in _GIVEN:
        tradition = TRADITIONS.get(key) or TRADITIONS['british']
        _GIVEN[key] = (tradition['male'].split(), tradition['female'].split())
    return _GIVEN[key]


def tradition_key(nation_index):
    if 0 <= nation_index < len(NATION_TRADITION):
        return NATION_TRADITION[nation_index]
    return 'british'


def tradition_for(nation_index):
    """(male given, female given, surname bank) for a nation."""
    key = tradition_key(nation_index)
    male, female = given_names(key)
    return male, female, surname_bank(key)


def surname_count(nation_index):
    return len(surname_bank(tradition_key(nation_index)))


def name_count(nation_index):
    male, female, surnames = tradition_for(nation_index)
    return (len(male)+len(female))*len(surnames)
