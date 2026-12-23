# Great Houses and Companies — expanded 1942 register

**Status:** User-approved expansion and design direction, with newly developed personal names, household composition, company interests and collateral royal descent as working canon pending continuity review. This supplements rather than deletes [the existing 89-house register](../GREAT_HOUSES.md) and [royal family register](../ROYAL_FAMILIES.md). Existing named royal marriages, ages and relationships take precedence over draft household details. Do not infer a marriage, parent or inheritance entitlement from a branch reference.

## Scope and sources

- 254 non-sovereign houses: 89 preserved and 165 new, covering 214 current/legacy atlas province records.
- Primary power: 43 former sovereign or historic chiefly dynastic, 42 landed, 42 military, 42 industrial, 43 financial, 42 merchant. A chiefly or collateral line is **not** automatically a former sovereign ruler. Historic descent proposals need genealogical confirmation; existing surnames remain unchanged. The shared Shen–Senaris, Salinaw and Skeldar lineages are not duplicated as independent houses.
- 1,241 proposed household records, including living and deceased members, and 39 separate structured references to already named royal-register members. These are not all playable characters. Named relatives from earlier canon whose parents/branch are unknown are not forcibly inserted into a proposed nuclear household. 0–7 living children per household (0: 44; 1: 41; 2: 48; 3: 53; 4: 27; 5: 15; 6: 12; 7: 14). Adult, unmarried candidates only; prospective canon matches are not betrothals.
- 137 distinct commercial entities, with principal family association only, no invented equity percentages or balances, and no production/capacity added. Landed and military houses can have no enterprise at all. National insurance market shares and company stakes are distinct.
- 421 sparse seed relations out of 32,131 unordered house pairs; all unlisted pairs default to zero. Derived local priors are low-magnitude and not established events. Individual, national and house relationships remain separate.
- Economic basis: Claude's local `economy/warfighting` branch, `worldbuilding/economy/engine/Many Worlds/calm-base.json` (1942 year, 38 nations), `worldbuilding/economy/engine/Military Industrial Stage 8.atlas.json` (214 province records and resource/industry locations), and approved economic plan. The province resource fields in this register are **baseline map evidence**, whereas the national specialties are from the updated simulation. Some newly built works are not located in the baseline atlas; their locations/owners require a later asset-level reconciliation.
- Stable realm ID mapping: 02A is Ilaron in current canon, still Vardburg in the older economic run. No alteration to simulation code, starting capital, production, national ownership, political borders, military totals or royal dynastic line.
- A seat means an association or operating base, not province ownership. Unlocated/empty atlas records are stewardship/historical-association entries and do not justify settlements, extraction or land entitlement. Oraventan Vitoria placeholder is historical only; Varmeyan Vitoria is separately indexed. Name and map corrections remain governed by current canon.

## Machine-readable registers

- [Houses 01–04](1942-houses-01-04.json)
- [Houses 05–08](1942-houses-05-08.json)
- [Houses 09–13](1942-houses-09-13.json)
- [Companies](1942-companies.json)
- [Sparse relationship matrix](1942-house-relations.json)

House IDs and province IDs are join keys. Person IDs are stable within the proposed house record; the current engine's royal database should resolve existing canonical characters by their own IDs rather than importing the reference as a duplicate person. Companies may have partners, crown charters and multiple shareholders; the principal house is not necessarily the sole owner. Household parents and spouses are structural references, not asserted legal succession law. This is a worldbuilding/data expansion, not a migration of Claude's active engine.

## National index

### 01A — Suravena (8)

1942 simulation specializations by production share: marble 31%, olives 15%, tobacco 15%, tea 14%. Benchmark export leaders: fruit, rice, food, cotton.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Bellavari (existing) | Landed | Navarati, Kesarava | private estates and agricultural rents | 4 |
| Vardesh (existing) | Financial | Mandavena | Meridian Assurance Corporation | 0 |
| Selvaraj | Landed | Suraldi | private estates and agricultural rents | 4 |
| Vellari | Industrial | Ravapura | Papyrus | 3 |
| da Costa | Financial | Veladora | Aurea Bank | 4 |
| Vasani | Merchant | Tessavara | Maris | 1 |
| Kesarides | Former sovereign / chiefly dynastic | Kesarava | estates and inherited prestige | 2 |
| Miravanti | Financial | Mandavena | Meridian Underwriting Trust | 3 |

### 01B — Naviraya (5)

1942 simulation specializations by production share: colored gems 52%, cinnamon 37%, pepper 36%, tea 24%. Benchmark export leaders: fish, tea, food, canned food.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Jayawardane (existing) | Landed | Kirilava | private estates and agricultural rents | 4 |
| Wijesekara (existing) | Merchant | Kirilava | Island Spice & Shipping | 5 |
| Perera | Financial | Minuvera | Lanka Commercial Bank | 4 |
| Weerasinghe | Landed | Denuwara | private estates and agricultural rents | 2 |
| Shahvar | Financial | Mehravela | Prism Gem Credit | 7 |

### 01C — Mazheran (9)

1942 simulation specializations by production share: incense 44%, salt 42%, oil 30%, sulfur 19%. Benchmark export leaders: refined, oil, chemicals, fertilizer.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Rautanen (existing) | Former sovereign / chiefly dynastic | Kalven | estates and inherited prestige | 1 |
| al-Mansuri (existing) | Financial | Dar Mezir | Mezir Commercial Trust | 0 |
| Darveshan (existing) | Landed | Tazrimet | private estates and agricultural rents | 5 |
| Ben Azzar (existing) | Financial | Mazralah | Ben Azzar Investment Bank | 1 |
| Mehrabi | Former sovereign / chiefly dynastic | Erzamara | estates and inherited prestige | 4 |
| Navidi | Industrial | Nahravan | Petra Oil | 2 |
| Qasemi | Industrial | Tisemrat | Mezir Petroleum | 6 |
| Haapaniemi | Former sovereign / chiefly dynastic | Kalven | estates and inherited prestige | 0 |
| Shirazi | Financial | Dar Mezir | Safir Bank | 6 |

### 02A — Ilaron (11)

1942 simulation specializations by production share: precision instruments 22%, tobacco 13%, cement 10%, electrical equipment 8%. Benchmark export leaders: rice, coal, cement, livestock.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| ban Dalisay (existing) | Industrial | Ilawen | Federated Railway & Armaments | 1 |
| ban Salcedo (existing) | Industrial | Szalavik | Voltra | 3 |
| Kovács | Financial | Kalivard | Vektor Bank | 7 |
| Adesina | Industrial | Dangalon | Union Cement & Stoneworks | 3 |
| Nagy | Military | Santalin | service appointments, estate income and veterans' patronage | 4 |
| Ogunleye | Former sovereign / chiefly dynastic | Veskovar | estates and inherited prestige | 2 |
| Balogh | Military | Olaraya | service appointments, estate income and veterans' patronage | 1 |
| Afolayan | Merchant | Tayal | Orisun | 4 |
| Várady | Former sovereign / chiefly dynastic | Dangalon | estates and inherited prestige | 1 |
| Olatunji | Former sovereign / chiefly dynastic | Szalavik | estates and inherited prestige | 3 |
| Fekete | Financial | Ilawen | Foundry Credit Trust | 0 |

### 02B — Dunseol (5)

1942 simulation specializations by production share: alloy steel 16%, silk 13%, precision instruments 9%, coal 7%. Benchmark export leaders: coal, steel, consumer, rice.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Seong (existing) | Former sovereign / chiefly dynastic | Baekryeon | estates and inherited prestige | 1 |
| Yun (existing) | Landed | Seorun | private estates and agricultural rents | 0 |
| Kim | Financial | Dun Hwayeon | Vantage Industrial Bank | 0 |
| MacRae | Merchant | Mireon | North Coast Provisioning | 5 |
| Choe | Financial | Seorun | Seorun Trade Bank | 2 |

### 02C — Oravento (8)

1942 simulation specializations by production share: oil 24%, tobacco 21%, cocoa 17%, refined 11%. Benchmark export leaders: refined, oil, livestock, cotton.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Bataran (existing) | Military | Esvaran | Aruun Land & Stock Company | 3 |
| de Alvarenga (existing) | Landed | Ibarava | Ibarava River Estates | 3 |
| Sodnom | Former sovereign / chiefly dynastic | Khara Vento | estates and inherited prestige | 3 |
| da Silveira | Industrial | Porto Alvarim | Atlântica Petroleum | 0 |
| de Moura | Financial | Mata do Saran | Saran Agricultural Credit | 3 |
| Cavalcante | Merchant | Sanavay | Marave Sugar & Export | 0 |
| de Sá | Landed | Vitoria | private estates and agricultural rents | 2 |
| Ferreira | Financial | Porto Alvarim | Southern Atlantic Bank | 2 |

### 03A — Seyakara (7)

1942 simulation specializations by production share: ceramics 37%, sulfur 24%, tea 23%, phosphates 18%. Benchmark export leaders: fish, ceramics, tea, fruit.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Kanzaki (existing) | Military | Karajima | service appointments, estate income and veterans' patronage | 0 |
| Saruhan (existing) | Landed | Sendara | private estates and agricultural rents | 1 |
| Mizuhara (existing) | Industrial | Kurohama, Ras Menkar | Kinetra | 0 |
| Kobayashi | Industrial | Tansehir | Kera | 3 |
| Demir | Merchant | Balikesar | Blue Anchor Fisheries | 2 |
| Aksoy | Financial | Tansehir | Crescent Commercial Trust | 2 |
| Takeda | Military | Karajima | service appointments, estate income and veterans' patronage | 5 |

### 03B — Doramet (6)

1942 simulation specializations by production share: coffee 22%, canned food 7%, livestock 6%, cement 5%. Benchmark export leaders: livestock, food, coffee, cement.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Gebrenat (existing) | Former sovereign / chiefly dynastic | Thesara | High River Agricultural Company | 3 |
| Tesfaye | Military | Tsederu | service appointments, estate income and veterans' patronage | 4 |
| Norbu | Landed | Lhasemer | private estates and agricultural rents | 3 |
| Lhundup | Former sovereign / chiefly dynastic | Gondelat | estates and inherited prestige | 2 |
| Bekele | Military | Aderat | service appointments, estate income and veterans' patronage | 0 |
| Wangchuk | Former sovereign / chiefly dynastic | Lhasemer | estates and inherited prestige | 2 |

### 03C — Merekhet (8)

1942 simulation specializations by production share: phosphates 30%, explosives 22%, salt 17%, cotton 13%. Benchmark export leaders: livestock, rice, cotton, textiles.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| al-Nasiri (existing) | Landed | Kom Kadar | private estates and agricultural rents | 4 |
| Adler (existing) | Merchant | Westermark | Phoenix Reconstruction Company | 2 |
| El-Masri | Financial | Bandar Kemet | River Exchange Bank | 1 |
| Pranoto | Industrial | Nahr Sagara | Nitra Chemical | 2 |
| Hartmann | Military | Rheinad | service appointments, estate income and veterans' patronage | 3 |
| Székely | Industrial | Westermark | Western Consolidated Railway | 3 |
| Kadarov | Former sovereign / chiefly dynastic | Kom Kadar | estates and inherited prestige | 1 |
| van Dijk | Financial | Bandar Kemet | Delta Clearing Bank | 1 |

### 04A — Farvik (4)

1942 simulation specializations by production share: gold 11%, canned food 7%, copper 6%, fish 3%. Benchmark export leaders: food, fish, canned food, copper.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Sissokar (existing) | Landed | Farsholm, Nianfara | private estates and agricultural rents | 3 |
| Skeldar (existing) | Former sovereign / chiefly dynastic | dispersed / unresolved | estates and inherited prestige | 2 |
| Traoré | Merchant | Kaldey | Kaldey Fish Cannery | 4 |
| Diop | Landed | Skarand | private estates and agricultural rents | 0 |

### 04B — Zhaoren (8)

1942 simulation specializations by production share: ceramics 36%, precision instruments 14%, electrical equipment 13%, alloy steel 12%. Benchmark export leaders: steel, coal, textiles, ceramics.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Shen–Senaris (existing) | Former sovereign / chiefly dynastic | Lian Marches, Lian's Gate | estates and inherited prestige | 1 |
| Lu (existing) | Landed | Shanlu | private estates and agricultural rents | 3 |
| Guo | Former sovereign / chiefly dynastic | Beiyang | estates and inherited prestige | 0 |
| Zheng | Industrial | Lanyuan | Lumen Ceramics | 1 |
| Xu | Industrial | Shunyuan | United Steel Works | 3 |
| Liang | Financial | Qingluo | Qingluo Commercial Bank | 3 |
| Qin | Former sovereign / chiefly dynastic | Shanlu | estates and inherited prestige | 6 |
| Sun | Financial | Beiyang | Unity Bank | 3 |

### 04C — Ner (6)

1942 simulation specializations by production share: marble 48%, olives 44%, wine 16%, cement 13%. Benchmark export leaders: cement, olives, food, fruit.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Argyrenos (existing) | Landed | Ponya | private estates and agricultural rents | 0 |
| Sarakidis (existing) | Merchant | Keraklyon | Aster Lines | 5 |
| Drenakis (existing) | Military | Daryakon, Buthesatha | service appointments, estate income and veterans' patronage | 7 |
| Papadakis | Landed | Kallipura | private estates and agricultural rents | 2 |
| Manolis | Industrial | Sangavel | Helios Stone & Cement | 6 |
| Leontaris | Former sovereign / chiefly dynastic | Sangavel | estates and inherited prestige | 0 |

### 05A — Orunaka (5)

1942 simulation specializations by production share: timber 4%, fish 3%, paper 3%, wheat 3%. Benchmark export leaders: rice, fish, food, wheat.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Arakachi (existing) | Merchant | Itsasava | Compass Marine | 3 |
| Izawa | Financial | Orunai | Compass Trust | 7 |
| Te Aho | Industrial | Kumahoro | Kauri Paper | 7 |
| Etxeberria | Military | Te Avaroa | service appointments, estate income and veterans' patronage | 2 |
| Aramburu | Merchant | Itsasava | Blue Current | 2 |

### 05B — Tamaruq (5)

1942 simulation specializations by production share: oil 15%, chemicals 3%, timber 3%, fish 3%. Benchmark export leaders: oil, fish, coal, livestock.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Kel Azaran (existing) | Merchant | Tazranuq | Polar Petroleum; Azaran Overseas Trust | 0 |
| Kalluk | Industrial | Tamarvik | North Basin Petroleum | 0 |
| Kel Iferwan | Landed | Koruq Plateau | private estates and agricultural rents | 4 |
| Tarkik | Military | Siku | service appointments, estate income and veterans' patronage | 5 |
| Te Rangi | Merchant | Auqta Nui | Southern Reach Fisheries | 7 |

### 05C — Koralen (9)

1942 simulation specializations by production share: wool 21%, gold 14%, canned food 13%, copper 12%. Benchmark export leaders: livestock, cement, canned food, copper.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Khoravan (existing) | Military | Te Awanek | service appointments, estate income and veterans' patronage | 3 |
| Te Raukura (existing) | Merchant | Raukai | Raukura Fisheries | 2 |
| Thaparan (existing) | Landed | Torghan | private estates and agricultural rents | 3 |
| Pradhan (existing) | Industrial | Devakora | Seven Standards Engineering | 1 |
| Kovalenko | Former sovereign / chiefly dynastic | Zoryava | estates and inherited prestige | 1 |
| Altanbayar | Military | Devakora | Standards Agricultural Company | 3 |
| Rai | Former sovereign / chiefly dynastic | Devakora | estates and inherited prestige | 3 |
| Te Arawa | Former sovereign / chiefly dynastic | Raukai | estates and inherited prestige | 1 |
| Bhandari | Former sovereign / chiefly dynastic | Torghan | estates and inherited prestige | 2 |

### 06A — Varmeya (10)

1942 simulation specializations by production share: cinnamon 37%, silk 22%, cotton 21%, electrical equipment 18%. Benchmark export leaders: textiles, consumer, cotton, wheat.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Viraseth (existing) | Former sovereign / chiefly dynastic | Kadamar | estates and inherited prestige | 3 |
| Sovannareth (existing) | Landed | Varman Basin | private estates and agricultural rents | 4 |
| Ravelo (existing) | Landed | Andravolo | Verdant | 1 |
| de Noronha (existing) | Merchant | Vitoria | Vitoria Exchange | 1 |
| Chanthavong | Industrial | Sreva | Rovel Refining | 6 |
| Ratsimba | Military | Lusavara | service appointments, estate income and veterans' patronage | 4 |
| Soares | Merchant | Nosy Varen | Lotus Line | 7 |
| Vongsa | Military | Hon Xan | service appointments, estate income and veterans' patronage | 2 |
| de Freitas | Financial | Varman Basin | Varmeyan Trade Finance | 3 |
| Khemara | Merchant | Sreva | General Shipping | 4 |

### 06C — Nurakai (10)

1942 simulation specializations by production share: coal 17%, alloy steel 15%, tanks 15%, marine engines 15%. Benchmark export leaders: refined, steel, coal, chemicals.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Tenriwana (existing) | Former sovereign / chiefly dynastic | Lethain | Lethain Maritime Lines | 1 |
| Hulan (existing) | Military | Khoradai | service appointments, estate income and veterans' patronage | 2 |
| Sainbileg | Industrial | Ula Naran | Urenkai Oil & Chemicals | 2 |
| Jang | Industrial | Alin Goro | General Metals | 3 |
| Daeng Pabise | Merchant | Wanuwa Timur | Eastwind Timber | 2 |
| Manggala | Military | Outer Roads | service appointments, estate income and veterans' patronage | 3 |
| Chuluun | Merchant | Nurrgan | North Passage Provisioners | 3 |
| Andi Pute | Financial | Aisin Islands | Archipelago Credit | 0 |
| de Araujo | Landed | Ilha Brava | private estates and agricultural rents | 0 |
| Borjigin | Military | Khoradai | service appointments, estate income and veterans' patronage | 3 |

### 07A — Navarisse (13)

1942 simulation specializations by production share: tanks 26%, motor vehicles 24%, rubber products 22%, ammunition 21%. Benchmark export leaders: coal, steel, rice, motor vehicles.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Temirzhan (existing) | Former sovereign / chiefly dynastic | Kezh-Orda | estates and inherited prestige | 1 |
| Volchenne (existing) | Industrial | Navarograd | Imperial Steel & Engineering | 1 |
| Devran (existing) | Former sovereign / chiefly dynastic | Belavanne | estates and inherited prestige | 6 |
| Belskarin (existing) | Landed | Montessara | private estates and agricultural rents | 2 |
| de Varenne (existing) | Landed | Navarograd | private estates and agricultural rents | 0 |
| Choudharen (existing) | Landed | Bansharet | Bansharet Grain Exchange | 3 |
| Vetrovin (existing) | Landed | Belavanne | private estates and agricultural rents | 3 |
| Levchenko | Industrial | Sarukai | Union Fuel | 2 |
| de Brissac | Military | Southern Stations | service appointments, estate income and veterans' patronage | 2 |
| Morozov | Merchant | Iles Jumelles | Oceanic Supply | 6 |
| Sen | Military | Bellecour | service appointments, estate income and veterans' patronage | 1 |
| Rougemont | Financial | Navarograd | Continental Credit | 1 |
| Sokolov | Military | Montessara | service appointments, estate income and veterans' patronage | 2 |

### 07B — Indravai (7)

1942 simulation specializations by production share: cotton 26%, pepper 25%, sugar 20%, textiles 16%. Benchmark export leaders: textiles, food, sugar, cotton.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Senavira (existing) | Former sovereign / chiefly dynastic | Eshavara | estates and inherited prestige | 7 |
| Venkataran (existing) | Landed | Indravati | private estates and agricultural rents | 4 |
| Talavasa (existing) | Merchant | Vaitalua | Tafavai Maritime Company | 4 |
| Chatterjee | Industrial | Sundarava | Surya Textile Mills | 6 |
| Tuiasoani | Former sovereign / chiefly dynastic | Kadalavai | estates and inherited prestige | 6 |
| de Velay | Former sovereign / chiefly dynastic | Eshavara | estates and inherited prestige | 5 |
| Deshmukh | Financial | Indravati | Indra Credit Union | 0 |

### 07C — Walim (7)

1942 simulation specializations by production share: bauxite 26%, hardwood 22%, aluminum 18%, cement 12%. Benchmark export leaders: cement, livestock, aluminum, hardwood.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| al-Rashdan (existing) | Landed | Qashir | private estates and agricultural rents | 2 |
| Maradain (existing) | Merchant | Darumara | Darumara River & Forest | 3 |
| Nambayar (existing) | Financial | Lantubara | Walim Trade Credit | 0 |
| Macapaar | Landed | Iramu | private estates and agricultural rents | 1 |
| Abdallah | Military | Talisugan | service appointments, estate income and veterans' patronage | 2 |
| Maruhom | Industrial | Mapaladan | Canopy Aluminum & Paper | 3 |
| al-Qasiri | Former sovereign / chiefly dynastic | Qashir | estates and inherited prestige | 2 |

### 08A — Talumara (10)

1942 simulation specializations by production share: tin 59%, gas 45%, pepper 24%, cocoa 20%. Benchmark export leaders: refined, timber, chemicals, tin.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Suryawan (existing) | Merchant | Bandar Sulaya | Suryawan Mercantile & Trust | 2 |
| Wiratama (existing) | Military | Sriwahana | service appointments, estate income and veterans' patronage | 3 |
| Velasarin (existing) | Former sovereign / chiefly dynastic | Velasora, Vijaraya | estates and inherited prestige | 1 |
| Wibisana (existing) | Industrial | Bandar Sulaya | Delta Civil Engineering | 0 |
| Wijaya | Industrial | Gunung Sariva | Nusantara Tin | 0 |
| Namwena | Merchant | Pulo Nanua | Spice Exchange | 6 |
| Radjiman | Military | Oceanside Stations | service appointments, estate income and veterans' patronage | 3 |
| Tevaka | Landed | Nusuvara | private estates and agricultural rents | 2 |
| Sasongko | Merchant | Kautharan Archipelago | Coral Passage Shipping | 7 |
| Hamengku | Financial | Bandar Sulaya | Maritime Investment Bank | 2 |

### 08B — Aruhanga (4)

1942 simulation specializations by production share: coffee 20%, phosphates 13%, pharmaceuticals 7%, hardwood 6%. Benchmark export leaders: food, coffee, rice, fish.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Vakalani (existing) | Former sovereign / chiefly dynastic | Kamurua | estates and inherited prestige | 0 |
| Tala | Former sovereign / chiefly dynastic | Arunai | estates and inherited prestige | 4 |
| Tevita | Landed | Haukora | private estates and agricultural rents | 2 |
| Tanaka | Merchant | Matashiri | Tide & Pearl | 1 |

### 08C — Chavaran (5)

1942 simulation specializations by production share: alloy steel 23%, artillery 21%, sulfur 20%, explosives 19%. Benchmark export leaders: steel, coal, chemicals, machinery.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Dharanai (existing) | Industrial | Talungri | Crown Strait Shipyards | 0 |
| Ramai (existing) | Military | Pandavara | service appointments, estate income and veterans' patronage | 0 |
| Jandarei (existing) | Merchant | Virempa | Jandarei Trading | 3 |
| Po Nagar | Financial | Rangadun | Vela Commercial Finance | 3 |
| Vunivalu | Military | Palevau | service appointments, estate income and veterans' patronage | 0 |

### 09A — Isandlmarke (6)

1942 simulation specializations by production share: gold 61%, diamonds 53%, livestock 6%, cement 5%. Benchmark export leaders: livestock, cement, gold, iron.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Mvelani (existing) | Landed | Kwandara | private estates and agricultural rents | 1 |
| Mavundla (existing) | Industrial | Kwandara | Highland Transport & Engineering | 4 |
| Ndlovu | Industrial | Mahlberg | Crownveld Mineral Company | 5 |
| van der Merwe | Financial | Ntavarek | Highland Mutual | 3 |
| Nkosi | Former sovereign / chiefly dynastic | Isavelu | estates and inherited prestige | 1 |
| Khumalo | Military | Kwandara | service appointments, estate income and veterans' patronage | 0 |

### 09B — Veyland (6)

1942 simulation specializations by production share: bauxite 33%, nickel 30%, hardwood 28%, aluminum 20%. Benchmark export leaders: rice, paper, fish, hardwood.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Haldorsen (existing) | Military | Raavik | service appointments, estate income and veterans' patronage | 3 |
| Njordsen | Financial | Veyhavn | North Sea Credit | 1 |
| Sankara | Industrial | Nordveir | Nord Paper & Steel | 4 |
| Diarra | Military | Dhonarvik | service appointments, estate income and veterans' patronage | 1 |
| Faumuina | Former sovereign / chiefly dynastic | Maavelu | estates and inherited prestige | 0 |
| Te Rima | Military | Karaveli | service appointments, estate income and veterans' patronage | 4 |

### 09C — Omarvik (6)

1942 simulation specializations by production share: canned food 11%, salt 8%, fish 6%, livestock 5%. Benchmark export leaders: livestock, fish, food, canned food.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| al-Bahri (existing) | Merchant | Omarshavn | Omarvik Navigation | 7 |
| al-Safri (existing) | Merchant | Vikenhabn | Northern Passage Marine | 2 |
| al-Karim | Landed | Bandar Sahl | private estates and agricultural rents | 1 |
| Keita | Merchant | Sundemar | Sundemar Canning | 1 |
| al-Haddad | Military | Dahirsholm | service appointments, estate income and veterans' patronage | 4 |
| Nordin | Merchant | Ras al-Veyr | Strait Service | 3 |

### 10A — Taluyr (5)

1942 simulation specializations by production share: wool 34%, sulfur 22%, canned food 6%, cement 6%. Benchmark export leaders: livestock, cement, canned food, wheat.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Qarayel (existing) | Military | Tash Daire | service appointments, estate income and veterans' patronage | 3 |
| Uluq | Financial | Talyor | Passage Bank | 2 |
| Qutlu | Landed | Qara Sarn | private estates and agricultural rents | 3 |
| MacAodha | Industrial | Gleann Tamir | Tamir Sulfur Works | 4 |
| Erden | Military | Eiren Gate | service appointments, estate income and veterans' patronage | 4 |

### 10B — Samarvan (6)

1942 simulation specializations by production share: copper 20%, wine 19%, tobacco 18%, motor vehicles 15%. Benchmark export leaders: livestock, refined, copper, motor vehicles.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Vardanyan (existing) | Financial | Samarakand, Keshar | Four Roads Bank; Continental Railway & Engineering | 2 |
| Aramyan (existing) | Military | Gandavank | service appointments, estate income and veterans' patronage | 5 |
| Petrosyan | Financial | Araksar | Araksar Industrial Credit | 7 |
| Keshishian | Landed | Vardashen | private estates and agricultural rents | 4 |
| Arshakyan | Merchant | Arshavan Islands | Southern Ocean Supply | 2 |
| Melikyan | Military | Gandavank | service appointments, estate income and veterans' patronage | 0 |

### 10C — Yaxara (4)

1942 simulation specializations by production share: cocoa 25%, aluminum 16%, rubber 10%, rubber products 8%. Benchmark export leaders: fish, aluminum, food, rubber products.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Balam (existing) | Former sovereign / chiefly dynastic | Tirasen | estates and inherited prestige | 0 |
| Xul (existing) | Landed | Yax Kaan | private estates and agricultural rents | 3 |
| Nguyen | Military | Bac Canh | service appointments, estate income and veterans' patronage | 1 |
| Canul | Industrial | Vinh Saran | Vinh Saran Bauxite Company | 2 |

### 11A — Savarene (6)

1942 simulation specializations by production share: wine 33%, salt 13%, marine engines 10%, olives 8%. Benchmark export leaders: food, wine, fruit, refined.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| de Monteluz (existing) | Financial | Bandari Salena | Convoy Mercantile Bank | 5 |
| de Valcázar (existing) | Landed | Sierra Mavuno | private estates and agricultural rents | 5 |
| de la Vega | Financial | Valdazari | Solano Bank | 1 |
| Mwangi | Industrial | Piedra Sefu | Sefu Coal & Coke | 6 |
| da Luz | Merchant | Pemba de Sal | Salina | 4 |
| Vargas | Financial | Bandari Salena | Convoy Bank | 3 |

### 11B — Daranow (5)

1942 simulation specializations by production share: cement 12%, wool 9%, wine 8%, coal 5%. Benchmark export leaders: cement, livestock, rice, food.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Zaleski (existing) | Military | Gora Sahan | service appointments, estate income and veterans' patronage | 0 |
| Wierzbicki (existing) | Industrial | Dekow | Eastern Steel Works | 2 |
| Kowalski | Financial | Warsame Basin | Union Credit | 2 |
| Osei | Financial | Burszada | Birch Commercial Trust | 4 |
| Abdi | Landed | Guban Field | private estates and agricultural rents | 1 |

### 11C — Maravia (5)

1942 simulation specializations by production share: phosphates 16%, copper 9%, cement 7%, pharmaceuticals 4%. Benchmark export leaders: cement, copper, fruit, fish.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Radanović (existing) | Industrial | Wadi Illaq | Free Mountain Press | 1 |
| Vunarewa (existing) | Former sovereign / chiefly dynastic | Suyamhara | estates and inherited prestige | 1 |
| Vesković (existing) | Landed | Qantara Alta | private estates and agricultural rents | 2 |
| Kovačević | Merchant | Hadra Sur | Hadra Fisheries | 7 |
| Petrović | Military | Qantara Alta | service appointments, estate income and veterans' patronage | 0 |

### 12A — Aravela (15)

1942 simulation specializations by production share: marine engines 19%, luxury 17%, electrical equipment 12%, motor vehicles 12%. Benchmark export leaders: livestock, coal, consumer, refined.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Athelwyn (existing) | Former sovereign / chiefly dynastic | Balevan | estates and inherited prestige | 0 |
| Vayathiri (existing) | Military | Balevan | service appointments, estate income and veterans' patronage | 2 |
| Wetherell (existing) | Military | Selwyn Island | naval service and island estates; no private fleet | 0 |
| Fairbourne (existing) | Industrial | Crownleigh | Beacon Press | 3 |
| Whitcombe | Industrial | Kettlemere | General Machinery | 1 |
| MacLeod | Financial | Paleinshire | Atlas Industrial Credit | 2 |
| Chandrawati | Financial | Fenward | Fenward Estate Bank | 0 |
| Thant Zin | Industrial | Thazin Head | Quay Chemical | 5 |
| Blackwood | Military | North Isles | service appointments, estate income and veterans' patronage | 0 |
| Ashworth | Landed | Mereland | private estates and agricultural rents | 1 |
| Leilani | Merchant | Ramang Islands | Ramang Mail & Freight | 6 |
| de Sousa | Merchant | Fortareza Island | Fortareza Supply | 5 |
| Penhaligon | Former sovereign / chiefly dynastic | Balevan | estates and inherited prestige | 3 |
| Beaumont | Financial | Crownleigh | Anchor Mutual | 2 |
| Myint | Merchant | Balevan | Seaborne | 3 |

### 12B — Rakhthai (4)

1942 simulation specializations by production share: tin 41%, silk 30%, textiles 4%, fish 4%. Benchmark export leaders: food, textiles, fish, tin.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Sirivong (existing) | Military | Nakhon Varen | service appointments, estate income and veterans' patronage | 1 |
| Kittisak | Industrial | Mae Kharin | Mae Kharin Tin | 0 |
| Abduraheem | Financial | Tala Seran | Seran Equipment Finance | 3 |
| Chantarangsu | Landed | Laem Dara | private estates and agricultural rents | 5 |

### 12C — Tharawa (4)

1942 simulation specializations by production share: tea 13%, silk 7%, timber 6%, paper 5%. Benchmark export leaders: timber, tea, food, paper.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Salinaw (existing) | Former sovereign / chiefly dynastic | Westera | estates and inherited prestige | 0 |
| Lin (existing) | Merchant | Talivao | Four Harbors Trading | 3 |
| Liang (existing) | Industrial | East Carena | Carena Paper & Works | 2 |
| Tan | Financial | Luma Ridge | Evergreen Timber Credit | 0 |

### 13A — Vairao (3)

1942 simulation specializations by production share: nickel 32%, iron 3%, rice 1%, wheat 0%. Benchmark export leaders: rice, iron, nickel, wheat.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Tevarii (existing) | Merchant | Tefara | Pacific Nickel Corporation | 2 |
| Maeva | Financial | Vairao | Island Development Trust | 5 |
| Tehei | Merchant | Kie Mara | Kie Mara Fisheries | 7 |

### 13B — Walaroa (3)

1942 simulation specializations by production share: sugar 1%, rice 1%, fish 1%, food 0%. Benchmark export leaders: rice, food, fish, vanilla.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Lantara (existing) | Merchant | Walanga | Walanga Coastal Company | 0 |
| Datu Sulaiman | Landed | Mabui Daru | private estates and agricultural rents | 3 |
| Rahman | Industrial | Pulo Rano | Rano Saltworks | 2 |

### 13C — Nalaru (6)

1942 simulation specializations by production share: sugar 16%, cotton 9%, tobacco 8%, fruit 6%. Benchmark export leaders: cotton, sugar, food, fruit.

| House | Primary power | Provincial association | Main company or interest | Living children |
|---|---|---|---|---:|
| Matanai (existing) | Former sovereign / chiefly dynastic | Halumai | Halumai Charter Company | 1 |
| al-Nuri (existing) | Landed | Wadi Meret | private estates and agricultural rents | 3 |
| al-Hakim | Former sovereign / chiefly dynastic | Dar Nahrin | estates and inherited prestige | 3 |
| Faraj | Industrial | Tasi Hila | White Cane Sugar | 0 |
| Talonai | Merchant | Fina Tasi | Blue Sail Line | 0 |
| Talemai | Former sovereign / chiefly dynastic | Halumai | estates and inherited prestige | 7 |

