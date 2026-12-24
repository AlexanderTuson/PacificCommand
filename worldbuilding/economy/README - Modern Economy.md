# Modern economy: build log

Results for each stage of the [build plan](1940s%20Economy%20-%20Build%20Plan.md). All figures are tested ten-year runs unless marked otherwise.

## Stage 1: the yardstick — passed

- `yardstick` is a fresh ten-year run of the economy as it stood before this work. It matches the earlier saved results exactly.
- Every good is now recorded for every nation, not just military ones.
- `economy_checks.py` compares any run with the yardstick and prints pass or fail. It also flags industries that break the rivalry rules.
- With all new switches off, a 36-month run still matches the yardstick exactly.

The yardstick showed the problem was wider than six great powers. **Thirteen nations** lost more than 40% of their tax income by 1951.

## Stage 2: money and food safety — passed

### What was wrong

1. Nations with trade deficits lose cash every year.
2. Their families and shops run out completely, while companies still hold one to two months of money. Trade at home stops, and so do wages and taxes.
3. The shared world bank took in more than it paid out, and ended up holding about $2.5 bn that no one could use.

### What was added

| Switch | What it does | If left out, 1951 |
|---|---|---|
| `payrolls` | Companies release idle cash when families run dry | Tax income 9.1 bn; 10 nations failing |
| `recycle` | The world bank lends out its idle money | Tax income 10.8 bn; 6 nations failing |
| `licensing` | Nations short of money ration luxury imports, never food, fuel or factory inputs | Samarvan keeps 41% of its tax, not 69% |
| `lifeline` | Emergency credit for food and fuel | Food shortage 0.36%, not 0.29% |
| `gold` | 70% of newly mined gold becomes new money | Samarvan keeps 54% of its tax, not 69% |

### Results

| | 1942 | 1951 before | 1951 now |
|---|---|---|---|
| Tax income, bn | 11.4 | 8.2 | **12.9** |
| Nations that lost over 40% of tax | – | 13 | **2** |
| Food shortage | 0.1% | 0.5% | **0.3%** |
| Fuel shortage | 1.0% | 10.4% | **8.9%** |
| Naval budget, bn | 1.9 | 1.4 | **2.2** |
| World output, bn | 99 | 121 | **123** |

Share of 1942 tax income still collected in 1951:

| Nation | Before | Now |
|---|---|---|
| Navarisse | 13% | 125% |
| Varmeya | 15% | 124% |
| Chavaran | 22% | 121% |
| Seyakara | 15% | 114% |
| Talumara | 11% | 107% |
| Samarvan | 8% | 69% |

**War test** (Varmeya against Chavaran, all of 1946): Varmeya's tax income is $943 M instead of $404 M, and Chavaran's $692 M instead of $394 M. Ship and army capacity are about the same. Varmeya's fuel shortage is slightly worse, at 5.3% against 3.1%.

## Stage 3: fold the small goods — passed

- 27 small goods went back into the larger goods they came from, and uranium is gone. Medicine, explosives, electrical goods, vehicles and precision engineering stay.
- Factory capacity keeps its full value. Demand is within 0.1%.
- Warships, arsenals, farms and building projects now use machinery, steel and timber instead of the folded goods.
- **An old mistake went with them.** Small clothing works had copied their parent mill's whole silk order, so $111 M of silk demand was counted twice.
- 1951 world output is 0.1% above stage 2 and 1.6% above the yardstick. The limit was 2%.
- With the switch off, a 36-month run still matches stage 2 exactly.

## Stage 4: raw materials — passed

No nation makes less of anything than before. New plantations use about 5 million hectares of unworked land in suitable climates.

| Material | World capacity, $M | Growers | Leaders | Shortage in 1951, stage 2 -> now |
|---|---|---|---|---|
| Rubber | 131 -> 289 | 12 -> 13 | Yaxara 22%, Talumara 18%, Veyland 16% | 31% -> 3% |
| Tobacco | 46 -> 215 | 3 -> 8 | Oravento 27%, Suravena 14%, Ilaron 12% | 83% -> 45% |
| Cocoa | 47 -> 115 | 4 -> 7 | Yaxara 34%, Walaroa 18%, Talumara 13% | 76% -> 57% |
| Coffee | 157 -> 285 | 8 -> 9 | Aruhanga 24%, Doramet 17%, Talumara 13% | 59% -> 34% |
| Tea | 109 -> 191 | 10 | Suravena 19%, Naviraya 18%, Seyakara 15% | 53% -> 27% |
| Silk | 103 -> 154 | 8 | Varmeya 24%, Rakhthai 23%, Dunseol 14% | 6% -> 3% |
| Wine | 144 -> 289 | 3 -> 7 | Savarene 36%, Ner 24%, Suravena 10% | 80% -> 58% |
| Olives | 103 -> 155 | 3 -> 7 | Ner 44%, Mazheran 17%, Suravena 17% | 54% -> 34% |
| Cotton | 980 -> 1,176 | 11 | Indravai 23%, Varmeya 22%, Merekhet 14% | 0% |
| Copper | 332 -> 405 | 18 | Samarvan 18%, Koralen 12%, Maravia 10% | 5% -> 4% |
| Iron | 530 -> 582 | 17 | Nurakai 13%, Navarisse 13%, Chavaran 9% | 0% |

Steel mills grew 11% on top of what folding returned, about 15% above the yardstick.

**New growers:** Navarisse (rubber, coffee), Ilaron, Nalaru, Samarvan, Indravai and Walim (tobacco), Chavaran, Naviraya and Aruhanga (cocoa), Samarvan, Daranow, Mazheran and Varmeya (wine), Savarene, Samarvan, Merekhet and Daranow (olives). Vairao was planned for cocoa but is too cool, so Naviraya took its place.

### Results in 1951

| | Yardstick | Stage 2 | Stage 3 | Stage 4 |
|---|---|---|---|---|
| World output, bn | 120.9 | 122.6 | 122.8 | **123.8** |
| Tax income, bn | 8.2 | 12.9 | 12.9 | **13.2** |
| Food shortage | 0.50% | 0.29% | 0.16% | **0.15%** |
| Fuel shortage | 10.4% | 8.9% | 7.2% | **8.6%** |
| Warships | 1,084 | 1,122 | 1,189 | **1,204** |

Share of 1942 tax income still collected in 1951. Both columns use stage 2's 1942 figures:

| Nation | Stage 2 | Stage 4 |
|---|---|---|
| Samarvan | 64% | 120% |
| Yaxara | 33% | 61% |
| Naviraya | 18% | 56% |
| Talumara | 107% | 79% |

These are single ten-year runs, so differences of a point or two may be noise.

## Port upgrade — passed

After stage 4, 83 of the 134 ports were full in 1942, in 35 nations. Cheap, heavy cargo such as cement and coal took the berths, and valuable cargo was left behind.

- **The 83 full ports are 25% bigger.** They are listed in `engine/Harbour Upgrades 1942.json`.
- **The channel into Teluk Ramba is dredged to four times its size,** from 259,000 to 1,037,000 tonnes a month. It is Talumara's main way in, and it let through less than half of what the port behind it could handle. (Later replaced: the bay is now open from the start. See the section on crowded harbors and straits.)

| 1951 | Stage 4 | With port upgrade |
|---|---|---|
| World output, bn | 123.8 | **126.0** |
| Tax income, bn | 13.2 | **13.0** |
| Food shortage | 0.15% | **0.03%** |
| Fuel shortage | 8.6% | **7.5%** |
| Fertilizer shortage | 34% | **12%** |
| Consumer goods shortage | 77% | **65%** |
| Warships | 1,204 | **1,248** |

Share of 1942 tax income still collected in 1951 (both columns use stage 4's 1942 figures):

| Nation | Stage 4 | With port upgrade |
|---|---|---|
| Yaxara | 55% | 127% |
| Talumara | 79% | 109% |
| Naviraya | 53% | 66% |
| Samarvan | 117% | 88% |
| Navarisse | 119% | 80% |

### What was tried and dropped

| Idea | Result |
|---|---|
| Keep 4%, 8% or 15% of port space for valuable cargo | Pushed out steel and fuel. Output fell and fuel shortages rose in all three. Removed |
| Bigger ports in Talumara only | No help. Its own docks were rarely full |
| Full ports 50% bigger | Navarisse and Samarvan overspent on imports and kept only 29% and 20% of their tax |
| Full ports 25% bigger, channel left alone | Good for the world, but Talumara stayed at 78% |
| Channel two or three times its size | Talumara still ran out of cash by 1951 |

## Twenty-year test and balance fixes: helpful, but the economy still fails

Ten-year tests stopped too early. Run to 1961, the economy with the port upgrade keeps growing, but nine big nations lose more than half of their tax income: Navarisse, Varmeya, Chavaran, Talumara, Samarvan, Seyakara, Dunseol, Naviraya and Tharawa.

Four fixes were built and tested:

- **Home farming** (`farms`). Twelve nations grow more food, all on land they already have spare.
- **Fertilizer makers** (`fertilizer`). New works in Talumara, Samarvan, Seyakara, Nurakai, Navarisse and Chavaran.
- **Debt brake** (`brake`). From five months of debt, loans shrink and cost more, and optional imports are cut.
- **Wider straits** (`straits`). Every passage except Teluk Ramba carries 2.5 times as much.

| 1961 | No fixes | Farms, fertilizer, brake | Same, wider straits |
|---|---|---|---|
| World output, bn | 155.1 | **162.7** | 162.4 |
| Tax income, bn | 10.5 | **10.6** | 10.6 |
| Food shortage | 2.2% | **0.01%** | 0.01% |
| Fuel shortage | 19% | **13%** | 13% |
| Fertilizer shortage | 35% | **3%** | 5% |
| World debt, bn | 52.7 | **52.6** | 52.7 |
| Nations below 60% of 1942 tax | 10 | **9** | 10 |

The fixes delay the failure by about three years. They do not prevent it. Neither the brake nor wider straits shows a clear benefit.

**Why it fails**

- **The world starts out of balance.** In 1942 the big powers already buy far more than they sell: Navarisse by 12% of GDP, Naviraya and Samarvan by 11%, Varmeya and Chavaran by about 8%. Oravento sells $783 M more than it buys (21% of its GDP), mostly refined fuel and oil.
- **Imports drain the money used at home.** Each nation has one pool of cash for trade, wages and taxes. When it runs out, wages go unpaid in cash and tax cannot be collected, even though the factories still run.

**Possible next step, not approved:** rebalance opening trade so no nation starts far from even, and separate home money from foreign money so debt limits imports without bankrupting the government.

`economy_checks.py` now fails any run in which a nation's debt keeps climbing.

## New 1942, step 1: home money and exchange rates — passed, with one weak spot

Step 1 of the [New 1942 plan](New%201942%20-%20Plan.md). Every nation has its own money, and its value floats. The switch is `currency`.

- **Home money** pays wages, shops and taxes. It never leaves the country, so imports cannot drain it.
- **Foreign money** pays for imports and foreign loans. A nation earns it by selling abroad, or borrows it.
- **Exchange rates** move by at most 1% a month. A nation that buys more than it sells sees its money fall, which makes imports dearer and its exports cheaper.
- **The central bank** keeps the amount of home money in step with national output.

Both columns include the new farms and fertilizer works.

| 1961 | Shared money | Own money |
|---|---|---|
| World output, bn | 162.6 | **164.9** |
| Tax income, bn (each nation's own money) | 10.6 | **18.2** |
| Nations below 60% of 1942 tax | 9 | **0** |
| Food shortage | 0.01% | **0.01%** |
| Fuel shortage | 12.0% | **14.3%** |
| All foreign debt, bn | 52.0 | **13.0** |
| of which emergency loans, bn | 7.6 | **11.9** |
| Naval budget, bn | 1.8 | **3.1** |
| Warships | 1,737 | **1,853** |

**The pass rule is met.** No nation, in any year, collects less than 65% of its 1942 tax. The lowest is Tamaruq in 1948. It is an exporter, and its money rose so much that its sales abroad bring in less at home.

**What it does not fix**

- **Trade is still lopsided.** By 1961 Varmeya, Chavaran, Samarvan and Navarisse still buy $310-640 M a year more than they sell. Oravento sells $860 M more than it buys. Emergency loans cover the gap.
- **Several rates reach their limits.** Varmeya, Chavaran, Samarvan and Doramet fall to 0.35, the lowest allowed. Oravento, Ilaron, Orunaka, Tamaruq, Aruhanga, Veyland and Daranow reach 2.5, the highest. Step 2 has to make the start more even.
- **Fuel is about 4% scarcer.** Slightly less oil, coal and refined fuel is produced.

**Settings compared:** rates moving 2% a month gave almost the same result with wilder swings. Passing more of a rate change into export prices left Varmeya's debt climbing and five nations at their credit limit. Both were dropped.

With the switch off, a 12-month run matches the old results exactly.

## New 1942, step 2: people, industry and old war debts — nearly passed, with problems left for later steps

The switches are `people`, `industry` (world steps) and `war_debts` (a feature). The tables are in `engine/new_1942.py`.

- **Populations** are the approved ones. Food and goods needs change with them. Armies and fleets do not.
- **New works and farms** add about $4.1 bn a year of output. Cuts to the biggest sellers remove $1.2 bn.
- **Old war debts** are the approved $2.145 bn, at 3% interest and 3% repayment a year.
- **Extra buying of about $5.4 bn a year,** 5% of world output, is mostly food, livestock, fish, chemicals and cloth. This was not in the plan. Without it, surplus nations sold far more than they bought.

**The opening year:** 36 of 38 nations start within the plan's limit (3% of GDP, 5% for Oravento and Tamaruq). Yaxara is at -4.0% and Vairao at 3.8%. Results move by about a point between runs.

| | Step 1, 1942 | Step 2, 1942 | Step 1, 1961 | Step 2, 1961 |
|---|---|---|---|---|
| World output, bn | 103.2 | **108.6** | 164.9 | **171.9** |
| Tax income, bn | 11.9 | **12.5** | 18.2 | **18.7** |
| Food shortage | 0.00% | **0.07%** | 0.01% | **0.10%** |
| Fuel shortage | 0.1% | **0.1%** | 14.3% | **15.3%** |
| Emergency loans, bn | 0.3 | **0.05** | 11.9 | **11.0** |
| Old war debts, bn | - | **2.08** | - | **0.86** |
| Warships | 890 | **881** | 1,853 | **1,554** |

**The pass rule is met for food, and narrowly missed for the opening balance** (two nations, above). World food shortage peaks at 0.49% in 1945, just under the 0.5% limit. The worst single case is Savarene in 1945, at 3.6%.

**Better than step 1:** only Daranow's money reaches a limit, against 11 nations before. Every war debt payment is made on time, and no nation's debt keeps climbing.

**What war debts change:** very little for the world. A matching run without them ends within 3% on output, tax, fuel shortage and warships.

**What is still wrong**

- **Fuel** gets scarcer every year, as in step 1. Demand grows faster than refining.
- **Emergency loans still pile up.** They have moved: Mazheran now owes the most ($1.5 bn), then Zhaoren ($1.1 bn).
- **Fewer warships.** The world has 16% fewer in 1961. Chavaran, Varmeya, Navarisse and Oravento lose most; Aravela, Mazheran and Nurakai gain. Smaller populations leave the first three with 9-15% less tax over 20 years. That does not explain all of it, and near-identical starts differed by up to 28 ships for one nation.
- **Fewer recruits:** 1.6 million a year in 1961, against 2.0 million.
- **Tamaruq dips badly in 1947,** to 52% of its 1942 tax. It is back above 80% by 1950.
- **Many comfort goods run short by 1961:** ceramics 74%, wine 67%, consumer goods 58%, tea 52%, sugar 38%, cement 34%.

**Tried and dropped:** extra buying of machinery, steel and consumer goods (consumer goods ended 78% short), and Nalaru buying Yaxara's food (it filled Yaxara's ports and took Yaxara to -7.8%).

With the switches off, a 12-month run matches step 1 exactly. All 56 unit tests pass.

## New 1942, step 3: free prices and sellers who choose — half passed

The switches are the features `prices` and `sellers`. The rules and dials are in `engine/free_market.py`.

- **Prices** follow shortage, stocks, world scarcity, input costs, import costs and what the world pays exporters. They range from 0.3 to 4 times normal.
- **Sellers** take the best offer after shipping, risk and politics. Rivals pay extra. Scarce goods sell above the asking price.
- **Basic food and fuel** (75% of a month's need) are ordered by need before the bidding starts.

| 1961 | Step 2 | Step 3 |
|---|---|---|
| World output, bn | 171.9 | **172.1** |
| Tax income, bn | 18.7 | **19.0** |
| Food shortage | 0.10% | **0.01%** |
| Fuel shortage | 15.3% | **15.8%** |
| Consumer goods shortage | 58% | **37%** |
| Cement shortage | 34% | **21%** |
| Tin shortage | 23% | **10%** |
| Emergency loans, bn | 11.0 | **11.9** |
| Warships | 1,554 | **1,806** |

**"Shortages raise prices": passed.** Goods more than 30% short cost about 3.7 times normal by 1961. Goods that are not short cost about 1.1 times.

**"Nobody loses vital supplies in peacetime": passed for food, failed for fuel in the late years.** World food shortage peaks at 0.41% in 1945, all of it fish and meat. Fuel shortages stay at or below about 30% in the years checked up to 1954, but reach 48% in Walaroa, Vairao and Orunaka by 1961. The worst in step 2 was 33%.

**Why fuel runs short:** yearly need grows from 55 to 93 million tonnes and refining capacity only from 57 to 73. Refiners supply themselves first, so importers carry the whole shortage. Refined fuel costs 2.8 times normal by 1961, but nobody builds refineries because of that until step 4.

**Embargo test:** Mazheran and Oravento stop selling oil and fuel in July 1942. In 1943 world fuel output is 46% lower, twelve nations are at least 86% short, and fuel there costs about 3.8 times normal. Food is unaffected.

**What is still wrong**

- **Tamaruq's tax falls to 49% of its 1942 level in 1948,** just below the step 1 limit. Crude oil is plentiful because refineries are full, so it sells at about two thirds of the normal price.
- **Small rice sellers earn less.** Rice settles at 0.7 and wheat at 0.6 times normal. Vairao, Walaroa and Orunaka drop to about 75% of their 1942 tax.
- **Medicine, explosives and vehicles sit at the top price,** because nobody makes them yet.
- **Nobody reacts to prices yet.** Families, factories and investors do in step 4.

**Tried and changed:** without the basic share, Walaroa went 77% short of fuel. Before exporters followed world prices, Tamaruq sold oil at 60% of normal.

These are single 20-year runs, so small differences may be noise. With the switches off, a 12-month run matches step 2 exactly. All 66 unit tests pass.

## New 1942, step 4: families, factories, wages and investors react — passed

The switches are the features `families`, `factories`, `wages` and `investors`. All need `prices`. The rules and dials are in `engine/market_response.py`.

- **Families** buy less of what is dear. When pay falls they cut luxuries first and food last. Army and crown orders do not change.
- **Factories** cut output when they lose money, and start to close after a year of losses. A tenth of each is kept so the trade can restart. Very profitable ones add up to 10% more output.
- **Wages** follow the need for factory workers, and people move into industry where pay is good.
- **Investors** build where profit should be best, at home or in friendly nations, and stop when enough is already being built. Foreign owners receive part of the profit. The treasury builds only arsenals, and only while arms are dear.
- **Goods nobody makes yet** (medicine, explosives, vehicles) are left for step 7.

| 1961 | Step 3 | Step 4 |
|---|---|---|
| World output, bn | 172.1 | **185.2** |
| Tax income, bn | 19.0 | **20.4** |
| Food shortage | 0.01% | **0.00%** |
| Fuel shortage | 15.8% | **4.7%** |
| Worst nation's fuel shortage | 48% | **23%** (Indravai) |
| Consumer goods made, Mt | 3.2 | **5.5** |
| Consumer goods shortage | 37% | **3%** |
| Cement shortage | 21% | **0%** |
| Nations refining fuel | 20 | **37** |
| Emergency loans, bn | 11.9 | **10.9** |
| Warships | 1,806 | **2,172** |

**"Unprofitable plants shrink": passed.** Lines that lost money at two year-ends in a row shrank by 2.9% on average over that year. Lines that earned money at both grew by 3.8%.

**"World output is no lower": passed.** It is higher than step 3 in every one of the twenty years, and 7.6% higher in 1961.

**Read the shortages with care.** Part of the fall comes from families wanting less at high prices, so the tonnes made matter more. Consumer goods output is up 69%, cement 44%, steel 17% and refined fuel 16%.

**Investment:** $53 bn over twenty years, $7 bn of it abroad. The lowest any nation's tax falls is 82% of 1942 (Walaroa, 1943). Tamaruq, which fell to 49% in step 3, stays above that.

**Embargo test:** Mazheran and Oravento stop selling oil and fuel in July 1942. In 1943 the world makes 45% less refined fuel, twelve nations are at least 71% short of it, and it costs about 3.8 times normal there. Food is unaffected.

**What is still wrong**

- **Three currencies reach their upper limit:** Oravento, Tamaruq and Veyland. Crude oil costs twice the normal price by 1961. Tamaruq earns 28% of its GDP more abroad than it spends, and Oravento 16%. No currency hit a limit in step 3.
- **Crude oil is the next bottleneck.** Refineries could make 103 million tonnes but make 85. The fuel shortage grows again from 1954.
- **Investors overbuild.** 20 of the 76 million tonnes of new cement capacity closed again, and 27 of the 68 million of processed food. By 1961, 57% of machinery capacity loses money.
- **Emergency loans still grow every year.** Indravai, Chavaran and Zhaoren owe the most.
- **World tax is up to 2% below step 3 until 1945,** then higher.

**Tried and changed:** in the first 20-year run nobody expanded arsenals, so arms ran 9% short, and only $0.4 bn went abroad because investors chased markets too small to build for. Without investors, the other three switches give 175.0 bn of output and a 10.6% fuel shortage.

These are single 20-year runs, so small differences may be noise. With the switches off, a 12-month run matches step 3 exactly. All 80 unit tests pass.

## Real uses plan, step A: stop overbuilding — passed, with two nations worse off

This is step A of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). The switches are the features `careful`, `scale` and `docks`, and all need `investors`. The rules and dials are in `engine/careful_growth.py`.

- **Careful investors** count upkeep and the cost of the building. They build only after goods have been short for months and present factories are full. Idle, poorly paid factories slowly wear out.
- **Size:** a big national industry makes a good up to 6% cheaper, and a small one up to 6% dearer. The world average does not move.
- **Ports and border railways** that stay full are enlarged by the nation's companies, using real cement, steel and machinery.

| 1961 | Step 4 | Step A |
|---|---|---|
| World output, bn | 185.2 | **189.6** |
| Tax income, bn | **20.4** | 19.6 |
| Factory output against rated size | 74% | **108%** |
| Factories losing money | 19% | **2%** |
| Invested over twenty years, bn | 53 | **13** |
| Goods sold abroad, share of all goods made | 31.3% | **37.9%** |
| Goods sold abroad, share of world output | 11.2% | **13.9%** |
| Food shortage | 0.00% | 0.00% |
| Fuel shortage | 4.7% | **0.7%** |
| Worst nation's fuel shortage | 23% (Indravai) | **17%** (Isandlmarke) |
| Consumer goods shortage | 3% | 4% |
| Emergency loans, bn | **10.9** | 12.1 |
| Warships | 2,172 | **2,465** |

**"Factories stay about 85% full": passed** in 14 of 16 industries. Electrical goods (72%) and finished luxuries (33%) are not; steps B, C and F deal with those. Output passes 100% because better methods and extra shifts beat the rated size.

**"Trade stops shrinking": passed for goods, not for the whole economy.** Trade keeps its share of all goods made. Its share of world output still falls from 16.2% to 13.9%, because services keep growing by formula.

**"Shortages are no worse": passed,** except consumer goods, one point higher.

**The cause of shrinking trade was full ports.** In step 4 nearly every port was full by 1961. Without port works the goods share still falls, to 34.8%. Port room now nearly doubles, and 5 of 134 ports are full in 1961.

**Late embargo:** Mazheran and Oravento stop selling oil and fuel for 1955 and 1956. The fuel shortage reaches 19% in 1956, against 28% in step 4, and world output falls 1.8% in both. So fuller factories did not make the world more fragile.

**What is still wrong**

- **Tamaruq's tax falls to 57% of 1942 in 1946.** Mazheran enlarges its ports too and takes oil customers. Tamaruq sells 8.1 million tonnes of crude in 1961, against 10.1 in step 4. Its large trade surplus is smaller, 11% of GDP instead of 28%.
- **Isandlmarke's tax falls to 59% in 1948** and is only about level with 1942 by 1961. It has no coast, and rivals with bigger ports undersell it. Wider border railways did not cure it.
- **Yaxara and Walaroa earn 16–18% of GDP more than they spend.** Full ports used to hold back their exports. Their currencies sit at the upper limit, as Aravela's does by 1961. Isandlmarke's and Taluyr's reach the lower limit.
- **Ilaron makes 92% of precision instruments and 82% of electrical goods.** Step C brings in rivals.
- **World tax is 4% lower than in step 4,** and emergency loans are higher. Banks come later.

These are single 20-year runs. With the switches off, a 24-month run matches step 4 exactly. All 94 unit tests pass.

## Real uses plan, step B: real users for materials — passed

This is step B of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). The switch is the feature `uses`, and it needs `families` and `factories`. The tables and dials are in `engine/real_uses.py`.

- **Trades:** builders, power stations, transport, mines, farms, and offices with schools and hospitals now buy the materials that "families" used to take. They buy more when busy and work less well when supplies stay short.
- **Small factory inputs:** tungsten and nickel for machine tools, arms and steel, tin and steel for cans, ceramics for furnace linings, and so on.
- **Side ingredients run down slowly.** Tin, copper, rubber and aluminum no longer stop a whole consumer goods factory. Stocks go first, then substitutes where they exist, then part of the output. Main ingredients can still stop a factory.
- **Construction earns by real building,** and freight suffers when transport lacks fuel, coal or rubber.

| 1961 | Step A | Step B |
|---|---|---|
| World output, bn | 189.6 | 189.7 |
| Tax income, bn | 19.6 | 19.5 |
| Food shortage | 0.00% | 0.00% |
| Fuel shortage | 0.7% | **0.1%** |
| Consumer goods shortage | 4% | **1%** |
| Hardwood shortage | **21%** | 27% |
| Timber shortage | **3%** | 8% |
| Marble shortage | **8%** | 19% |
| Emergency loans, bn | 12.1 | **11.0** |
| Warships | **2,465** | 2,379 |

**"No industrial material sends more than about a third to the vague bucket": passed, except salt.** Homes take 38% of the salt in 1942 and 45% in 1961, which is mostly table salt. The next highest in 1961 is coal at 30%, for heating. In 1942 homes take 3% of cement, 15% of copper, 2% of tungsten and 11% of ceramics.

**"Food and fuel are unharmed": passed.** The worst year for food is 0.04% short, as in step A. The worst year for fuel is 0.6% short, also as in step A.

**Cut-off tests:** nobody sells one material abroad in 1944 and 1945. The figures compare 1945 with the same year of the normal run.

| Material | World output | Who suffers |
|---|---|---|
| Cement | -2.0% | Building work down as much as 36% (Nalaru); Maravia's output down 11% |
| Rubber | -0.9% | Transport works 6% less well on average; machinery output down 7% |
| Copper | -0.4% | Electrical goods down 27%, precision instruments down 11% |
| Tin | about 0 | Machinery factories lose about 4% of their potential, food factories 2% |
| Tungsten | about 0 | Machinery factories lose about 9% of their potential, arms factories 7% |

**Tried and changed:** the first cut-off tests used the old recipes, where side ingredients stopped a factory. Losing tin cut consumer goods by 86%, and losing rubber stopped every electrical factory. That is why side ingredients now run down slowly.

**What is still wrong**

- **Isandlmarke is still in trouble.** Its consumer goods factories run at 38-50% of normal because side ingredients do not reach it. Its tax falls to 57% of 1942 in 1948, then recovers to 138% by 1961.
- **Tamaruq sells less oil:** 6.1 million tonnes in 1961, against 8.1 in step A.
- **Hardwood, timber and marble are shorter,** because builders cut back less than families did when prices rise.
- **Yaxara and Walaroa still earn 17-19% of GDP more than they spend,** and their currencies sit at the upper limit.
- **Tungsten and tin are still mild.** They should matter more with alloy steel, tanks and shells in steps C and D.
- **Households still pay for what the trades buy.** The materials are real, but the bills do not yet pass through the trades.

These are single runs, so small differences may be noise. With the switch off, a 12-month run matches step A exactly. All 105 unit tests pass.

## Transit pacts, forests, quarries and Isandlan mines — passed after one fix

The feature `pacts` lets Isandlmarke ship through the ports of Mazheran and Ner for a rail toll. In return they get its minerals duty-free and with preference. Ner does not border Isandlmarke, so that route crosses Mazheran. War between nations on the way closes a route. The world step `resources` adds timber and hardwood in Kalven (Mazheran), timber in Farvik, marble quarries in Suravena and Taluyr, and 25% more output from Isandlmarke's mines. Both are in `engine/pacts.py`.

| 1961 | No pacts | First version | Final version |
|---|---|---|---|
| Isandlmarke's tax income, $M | 166 | 92 | **226** |
| Isandlmarke's output, $M | 1,616 | 1,442 | **1,962** |
| Hardwood shortage | 27% | **19%** | **19%** |
| Timber shortage | 8% | **4%** | **4%** |

Marble shortage fell from 19% to 2% in the first version.

**Tried and changed:** the first version kept 60% of the border trains for Isandlmarke's imports even when it could not afford any. That blocked its own coal exports, and it ended up worse off than without a pact. Kept room now follows recent use, and what nobody uses is open to everyone.

## Real uses plan, step C: nine new industries — passed

This is step C of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). The switch is the world step `modern_goods`. It needs `fold` and the feature `uses`. The tables are in `engine/new_industries.py`.

- **The goods:** motor vehicles, electrical goods, precision instruments, alloy steel, explosives, medicine, marine engines, rubber goods and canned food. They open in the approved nations.
- **Their buyers already existed.** Farms, freight, mines, hospitals, homes and armies now buy these goods instead of some plain machinery, chemicals, steel, rubber and food, for the same money. The older industries open 6-24% smaller to match.
- **Alloy steel uses the tungsten and nickel** that went straight into machinery and arms before.
- **Hulls cost the same** but contain marine engines, alloy steel, wiring and instruments. Missing parts slow a hull by up to 60%; they do not stop it.
- **As incomes rise, people want more vehicles and electrical goods,** and buy a little less cloth and other consumer goods.
- **Ports keep up to 15% of their room for valuable cargo** while it is being used. Without this, coal and fish filled Seyakara's main port and none of its new goods could leave.

**"At least 80% of demand is met, and at least six makers of each stay active": passed in every year from 1942 to 1961.** A maker counts when it makes more than 1% of the world's output.

| Good | Worst year's shortage | Fewest makers | Makers in 1961 | Largest share in 1961 | Output 1942 to 1961, thousand t |
|---|---|---|---|---|---|
| Motor vehicles | 1% | 9 | 16 | Navarisse 19% | 882 to 1,593 |
| Electrical goods | 0% | 9 | 17 | Zhaoren 16% | 669 to 1,135 |
| Precision instruments | 0.3% | 9 | 14 | Ilaron 23% | 292 to 440 |
| Alloy steel | 2% | 9 | 15 | Chavaran 20% | 974 to 1,616 |
| Explosives | 11% (1942) | 8 | 14 | Merekhet 20% | 507 to 633 |
| Medicine | 4% | 10 | 17 | Varmeya 12% | 559 to 914 |
| Marine engines | 5% | 8 | 13 | Aravela 17% | 215 to 282 |
| Rubber goods | 0.1% | 8 | 13 | Navarisse 18% | 701 to 1,065 |
| Canned food | 8% (1943) | 11 | 15 | Koralen 15% | 2,321 to 4,369 |

| 1961 | Without step C | With step C |
|---|---|---|
| World output, bn | **190.5** | 188.9 |
| Tax income, bn | 19.5 | 19.4 |
| Food shortage | 0.00% | 0.00% |
| Fuel shortage | 0.2% | 0.2% |
| Warships | 2,355 | 2,404 |

**Cut-off tests:** nobody sells one material abroad in 1944 and 1945. The figures are for 1945.

| Material | World output | Who suffers |
|---|---|---|
| Alloy steel | -0.3% | Machinery factories lose about 10% of their potential, Merekhet 21%; arms factories lose 4% |
| Rubber | -0.4% | Rubber goods down 27%, vehicles down 7%; Yaxara's output down 7% |
| Tungsten | -0.2% | Alloy steel down 7%; machinery and arms factories lose about 3% of their potential |

**Changed after these runs:** "homes" were still buying 17% of the alloy steel and 11% of the explosives. That is now 1-2%. The change was checked with a three-year run, which passes, but not with another 20-year run.

**What is still wrong**

- **Isandlmarke gains less with step C:** $197M of tax in 1961 instead of $226M. Its coal exports fall from $125M to $16M.
- **Tamaruq's output is 8% lower,** at $1,332M in 1961, though its tax is 13% higher. It sells 5.9 million tonnes of oil instead of 7.4.
- **Doramet's output is 8% lower,** and Walaroa's 7%.
- **Losing a strategic material still hurts factories more than nations.** Tanks, guns and shells in step D should make it matter more.
- **Hardwood is still 17% short in 1961.**
- **Yaxara and Walaroa still earn 13-17% of GDP more than they spend.**

These are single runs, so small differences may be noise. With the switch off, a 12-month run matches the economy without step C exactly. All 130 unit tests pass.

## Real uses plan, step D: tanks, artillery, ammunition and small arms — passed, with warships 1% behind

This is step D of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). The switch is the world step `arms`. It needs `modern_goods`. The tables are in `engine/arms.py`.

- **Four goods replace the single arms good.** Every nation spends the same on arms as before, but what it buys follows its divisions in `canon/FORCE_ESTABLISHMENTS_1942.md`. Only nations with armor divisions buy tanks. Guns go to artillery divisions, coastal batteries and warships.
- **The works open in the approved nations.** They are now ordinary firms: they follow prices, investors may build more, and they can close. A treasury still enlarges its own works when arms are dear.
- **Warships carry real guns and shells,** paid for out of the hull's other costs, so a hull costs the same. Missing guns slow a hull; they do not stop it.
- **Buyers come back to their supplier.** Foreign equipment in service takes up to 12% off that maker's price when bids are compared, and it wears out over about eight years.
- **Rivals and enemies cannot buy any of the four.**
- **A crown can order more** through `arms_orders` in the scenario. Nobody does by default.

**"At least six nations export arms": passed.** Between 13 and 17 nations sell more than $1M of arms a year, and each of the four goods has at least six such exporters in every year.

**"Warships are built no slower than today": missed by about 1%.** There are 2,388 warships in 1961 instead of 2,404. Step D was slightly ahead in 1950 and from 1953 to 1955, so this may be noise, but that was not tested.

| Good | Worst year's shortage | Fewest makers | Makers in 1961 | Largest share in 1961 | Output 1942 to 1961, thousand t | Exported in 1961 |
|---|---|---|---|---|---|---|
| Tanks | 4% (1956) | 8 | 9 | Navarisse 29% | 76 to 110 | 51% |
| Artillery | 7% (1957) | 9 | 12 | Navarisse 21% | 97 to 149 | 50% |
| Ammunition | 4% (1956) | 10 | 12 | Navarisse 19% | 219 to 351 | 44% |
| Small arms | 5% (1953) | 12 | 15 | Navarisse 28% | 179 to 274 | 45% |

| 1961 | Before step D | With step D |
|---|---|---|
| World output, bn | 188.9 | 189.5 |
| Tax income, bn | 19.4 | 19.7 |
| Food shortage | 0.00% | 0.00% |
| Fuel shortage | 0.2% | 0.2% |
| Arms exports, $M | 213 | 278 |

**Orders test:** Navarisse, Varmeya, Nurakai, Samarvan, Chavaran and Mazheran order 5 times as many tanks in 1944, 15 times in 1945 and 25 times from 1946 to 1951.

| Against no extra orders | 1945 | 1946 | 1948 | 1951 |
|---|---|---|---|---|
| Tanks made, thousand t | 150 (was 74) | 290 (was 74) | 837 (was 77) | 840 (was 84) |
| Tank orders not filled | 66% | 61% | 3% | 2% |
| Alloy steel | +4% | +14% | +37% | +38% |
| Tungsten | +3% | +5% | +16% | +12% |
| Machinery | +4% | +1% | +8% | +4% |
| Steel | +3% | +1% | +4% | +1% |
| Coal | +1% | +1% | +4% | +1% |

So orders do make industry grow without anyone forcing it, after about three to four years of shortage.

**Tried and changed:** in the first version every crown filled its war reserve at once in 1942. Ammunition ran 15% short, investors built 40% more works, and half of them stood idle by 1944. Reserves now fill over about two years, and the works open slightly smaller.

**What is still wrong**

- **Navarisse grows into the leading arms seller,** with a third of all arms exports in 1961. Its tank and small arms shares are above the quarter we aimed for.
- **A huge tank program is too easy.** Six crowns made about ten times as many tanks as the whole world did, and still built the same number of warships. Crews, fuel and upkeep are not counted yet; that belongs in step E.
- **The tank boom spread to nations that would not plausibly build tanks,** such as Farvik and Tamaruq, and ended in a glut with tanks at 64% of their normal price.
- **Arms ran short for a few years in the 1950s,** because investors waited until works were full.
- **Isandlmarke's tax is 10% lower,** at about $178M in 1961. Without its transit pact it was $166M.
- **Peacetime arms are small,** so in quiet years they barely move steel or coal.

These are single runs. With the switch off, a 12-month run matches the economy without step D exactly. All 145 unit tests pass.

## Real uses plan, step E: war and mobilization — passed, with lasting damage after a total war

This is step E of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). The switch is the feature `war`. It needs the world step `arms` and the features `uses`, `factories` and `currency`. The code is in `engine/war.py`. Nothing happens unless a scenario lists `wars` or `mobilizations`.

- **Armies grow month by month,** up to 2% of the people when mobilized, 5% at war and 8% in total war. They cannot grow faster than rifles and packs arrive. The men leave farms, factories and offices.
- **Equipment is destroyed and replaced.** Tanks, guns, trucks and small arms stay in service for years. Fighting destroys some each month and burns shells and fuel. An army without them is weaker.
- **The crown buys first,** so families go short. It also turns consumer goods, cloth and machinery works over to arms, and turns them back in peace.
- **Money:** taxes rise with the cost of the war and pay about half. War bonds come next, then printing. Printed money raises prices and weakens the currency.
- **Losses:** men, warships and merchant ships. Battles are not simulated. `intensity` says how hard the fighting is, so real battles can set it later.

**The test war is not canon.** Varmeya and Chavaran mobilize in July 1942 and fight through 1943 and 1944. Each run lasts ten years and is compared with the same ten years at peace.

| In 1944, against peace | Varmeya, war | Chavaran, war | Varmeya, total war | Chavaran, total war |
|---|---|---|---|---|
| Army, millions | 3.5 | 2.8 | 5.4 | 3.8 |
| Military share of output | 31% | 33% | 40% | 39% |
| Tax income | +112% | +116% | +251% | +223% |
| Families' household and luxury goods | -25% | -52% | -38% | -64% |
| Extra prices from printed money | 3% | 13% | 83% | 73% |
| Soldiers killed by the end | 169,000 | 274,000 | 182,000 | 330,000 |

The tax figures for total war are swollen by those higher prices.

**"Strains both": passed.** Shells ran 47% short in Varmeya and 64% short in Chavaran in the first year of fighting, and 16% and 25% short in the second.

**"Enriches neutrals": passed.** Neutral output was 1.3% higher in 1944 and 1.8% higher in 1945, when 32 of 36 neutrals were ahead. Their tax income was about 7% higher in both years.

**"The world recovers": passed.** World output in 1951 is 0.9% below peace after the war and 1.0% below after the total war. There are 1,398 warships instead of 1,434. Hunger never passed 0.1% of the world's food need.

| 1951, against peace | Output after war | Output after total war | Families' goods after war | Families' goods after total war |
|---|---|---|---|---|
| Varmeya | -1.0% | -8.4% | -12% | -32% |
| Chavaran | -4.5% | -5.9% | -21% | -37% |

**Changed after the first trial:** armies stuck at 1.5 million because rifles were ordered only for men already called up, each man was issued about 100 kg of small arms, and taxes rose by a fixed amount whatever the war cost.

**Problems that remain:**

- **The warring nations stay poorer for years.** After the ordinary war each owed about $1 bn abroad, and Varmeya still owes $0.7 bn in 1951. Their currencies stay weak, so imports are dear.
- **After a total war they do not rebuild by 1951.** Varmeya still makes about half its peacetime machinery and consumer goods. Neither nation has begun repaying its foreign debt.
- **The rescue fund lends to nations at war.** It lent Varmeya and Chavaran most of that money automatically. Nobody chooses to back a side yet.
- **World exports are 6% lower in 1951** after the ordinary war, mostly refined fuel, food and steel. The cause is not traced.
- **Arms works suffer after a war.** Old equipment is used up first, so neutral arms exports are $40 to $80M a year below peace from 1946 on.
- **Single numbers are guesses,** such as losses, shells fired and army limits.

These are single runs of one war. With the switch off, and with it on but no war, a 12-month run matches step D exactly. All 165 unit tests pass.

## Real uses plan, step F: luxuries and fashions — passed

This is step F of [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). It has two switches: the world step `luxuries` adds the goods and growers, and the feature `fashions` adds changing tastes and crazes. The code is in `engine/luxuries.py`. The approved growers are in section 6 of the plan.

- **Eighteen luxury goods** replace the old single "spices" and "gems". Spices, drinks and smoke, delicacies, jewels, finery and scent are groups, and goods compete inside each one.
- **Families switch** to a cheaper rival in the group when a price rises. Pepper is a staple and moves half as much.
- **Fashions drift** all the time. A **craze** starts in one nation, spreads through trade partners, lifts demand to two or three times normal, then burns out from high prices and boredom.
- **The money comes from other luxuries,** never from food.
- **Growers plant in the boom** and harvest years later: ten months for chili, eight years for sandalwood. A new nation with the right climate can join in when a good stays dear.
- **Very valuable goods travel by courier.** Anything above $10,000 a ton skips the queue for ports and railways. Before this, Isandlmarke's diamonds waited behind its coal.
- `fashion_seed` picks the run of luck. The same number always gives the same fashions.

**The test:** two twenty-year worlds with different luck, each compared with the same luxuries and no fashions.

| | Luck 1942 | Luck 7 |
|---|---|---|
| Crazes started | 26 | 21 |
| Ended by 1961 | 23 | 18 |
| Nations that ever hit their borrowing limit | 0 | 0 |
| World output, largest gap in the years compared | 0.5% | 0.4% |
| Worst world hunger in any year | 0.012% | 0.015% |
| Warships in 1961 (2,375 without fashions) | 2,417 | 2,400 |

Crazes last 21 to 41 months, and each group has one about every five years. The ones still running in 1961 had not had time to end.

| Luxury income, $M a year | Before | At the top | Low point after | All tax at the top |
|---|---|---|---|---|
| Savarene, wine (top 1957, luck 7) | 137 | 266 | 101 | 423 |
| Naviraya, tea (top 1953, luck 1942) | 54 | 93 | 43 | 208 |
| Aruhanga, coffee (top 1947, luck 1942) | 72 | 100 | 40 | 112 |
| Yaxara, cocoa (top 1947, luck 7) | 18 | 42 | 19 | 97 |

**Problems that remain:**

- **Swings are hard on a few nations.** Against the calm world, Tamaruq's tax was 19% lower in 1946 with one luck and 5% lower with the other. Vairao's was 14% to 16% lower in its worst years and 14% to 18% higher in 1961. Tamaruq's tax falls 17% that year even without fashions. The cause of the extra fall is not traced.
- **The new list has losers before any craze.** Compared with step D, tax in 1961 is lower in Vairao (9%), Taluyr (7%), Farvik (7%) and Merekhet (5%). Isandlmarke gains 29%.
- **Some goods still have one strong leader in 1961:** chili (Rakhthai, 99% or more), amber (Farvik, about 80%), furs (Nurakai, 64%) and diamonds (Isandlmarke, 59% to 74%).
- **Furs cost 2.3 to 3.6 times normal for the whole twenty years,** and pearls about 3 times for much of the 1940s. Little new supply can appear, so a craze there raises the price or does nothing.
- **Crazes are small news for big nations.** Luxuries are too small a part of their trade.
- **The strength of fashions, the growing times and the size of new growers are guesses.**

With both switches off, a 12-month run matches step D exactly. A four-year run with the step E war and fashions together finished with crazes and war both working, no nation at its borrowing limit, and neutral output 1.8% ahead in 1945, the same as in step E. All 186 unit tests pass.

## Banks, part 1: real lenders — passed, with one nation collapsing

This is part 1 of the [Banks plan](Banks%20-%20Plan.md). The switch is the feature `lenders`, and the code is in `engine/banks.py`.

- **The free money ends in January 1942.** Every foreign loan now has a named lender, who is paid interest.
- **Nine banking centers** take in foreign savings and lend them on, using the approved shares.
- **Risk sets the price,** from 3% to 12% a year. A nation owing about two and a half years of foreign earnings is refused.
- **Friends lend more cheaply, and enemies refuse.** Neutrals may lend to both sides.
- **A small emergency fund** lends only for food and fuel, up to one month of a nation's services income.
- **Debt payments are capped** at 15% of foreign earnings. Unpaid interest is recorded but does not earn more interest.
- **Currencies bite harder.** A weak currency now makes imports dearer and exports cheaper than before.

**The test:** two twenty-year worlds with different luck, each compared with the same luck and the old free money.

| In 1961 | Luck 1942 | Luck 7 | Needed |
|---|---|---|---|
| World output | -1.4% | -1.1% | at most 2% lower |
| World hunger | 0.028% | 0.017% | under 0.5% |
| Every loan has a paid lender | yes | yes | yes |
| World tax | +1.8% | +2.9% | |
| Trade | -8.3% | -3.1% | |
| Warships | -19 | -25 | |
| Fuel shortage (free money: 0.21%, 0.14%) | 0.81% | 0.65% | |
| Owed to named lenders | $22.5bn | $22.4bn | |

The worst output gap in the years checked was 1.6%, and the worst hunger was 0.043%.

**The test war,** Varmeya against Chavaran for two years from January 1943, with the first year of recovery:

| | Varmeya | Chavaran |
|---|---|---|
| Foreign debt, end of 1942 | $0.07bn | $0.47bn |
| Foreign debt, end of 1944 | $1.38bn | $1.45bn |
| Interest offered, 1942 and 1944 | 3.1%, 11.8% | 5.6%, 12% |
| Largest lenders outside the banks | Aravela, Mazheran, Tamaruq | Oravento |
| Hunger in 1945 (free money) | 0.03% (0.01%) | 4.24% (0.07%) |
| Fuel shortage in 1945 (free money) | 21% (0%) | 30% (0%) |

Suravena's banks are the largest lender to both sides. Both nations run out of credit in 1944. Neutral output was 1.4% higher than in peace in 1945, against 1.8% with free money. World hunger peaked at 0.19%.

**Problems that remain:**

- **Taluyr collapses** in both standard worlds: output 40% lower and hunger of 1.2% to 2.0% in 1961. It loses its credit around 1949, then can't buy coal and fuel, so its cement and canned food exports stop and it can't earn its way out. In a third world with even stronger currency effects it ends 6.7% ahead, so the outcome is finely balanced.
- **World debt keeps climbing,** from $10.7bn in 1949 to $22.5bn in 1961. The whole step does not pass until this levels off. Nothing yet cuts a debt that can't be paid.
- **Samarvan and Talumara** stay at the lowest currency value allowed and in arrears, although both are banking centers. Talumara owes about four years of foreign earnings.
- **Strong currencies hurt some small lenders' exports.** Output in 1961 is lower in Walaroa (13%), Aruhanga (10% to 12%), Yaxara (5% to 11%), Aravela (6% to 7%) and Farvik (5% to 7%). Tamaruq's tax is 18% to 21% lower.
- **About $5bn sits idle** in bank vaults by 1961, and the emergency fund is nearly empty.

**Tried and changed:** in the first version debt payments took almost all foreign money, and world output fell 4.4%. The payment cap, the higher debt limit and the stronger currency effect fixed that. The debt limit was first 1.5 years.

**Tried and left off:** `true_prices`, which stops imports being sold below their cost. On its own it changed output by 0.1%, and it did not explain Samarvan's overspending. With the first version of `lenders` it made things worse.

The dials are at the top of `banks.py` and are guesses. With the switch off, a 12-month run matches step F exactly. All 204 unit tests pass.

## Banks, part 2: default — passed

This is part 2 of the [Banks plan](Banks%20-%20Plan.md). The switch is the feature `defaults`, which needs `lenders`. The code is in `engine/defaults.py`.

- **Default comes after six months of missed interest.** Payments stop, old war debts included. So do luxury imports.
- **A deal comes about a year later,** and never during a war. Lenders cut the debt to about 1.25 years of foreign earnings, but never by more than 60%, and charge at most 5% on the rest.
- **A restart loan comes with the deal:** four months of foreign earnings, so the nation can buy coal and fuel again. Each later one is half the size.
- **Afterwards** the nation gets five years of small trade credit only, and dearer loans for ten. It pays lenders before it buys new imports.
- **Lenders really lose the money.** Banking centers hold back part of their interest for bad loans. When that and their capital run out, their home nation helps, and savers lose the rest. If savers lose 5% or more at once, the bank has failed and is trusted less for five years.

**The test:** the same two twenty-year worlds, compared with part 1.

| In 1961 | Luck 1942 | Luck 7 |
|---|---|---|
| World output against free money (part 1) | -0.6% (-1.4%) | -0.3% (-1.1%) |
| World hunger (part 1) | 0.000% (0.028%) | 0.000% (0.017%) |
| Foreign debt, share of world output (part 1) | 9.7% (14.1%) | 10.0% (13.9%) |
| The same in 1952 | 8.5% | 8.7% |
| Nations that defaulted at least once | 12 | 12 |
| Of those, twice | 3 | 2 |
| Bank failures | 4, all in November 1954 | 1 |
| Debt given up by lenders over 20 years | $6.1bn | $6.3bn |

No defaulting nation went hungry in the years checked, outside the test war. Every one that had made a deal at least a year before the end had passed its output from before the default.

**Taluyr** defaults in 1950, makes a deal in 1951 and ends 4% to 6% ahead of the free-money world, instead of 40% behind.

**The test war,** run on to 1951: Chavaran defaults in June 1944 and Varmeya in December 1944. After the war the lenders write off 60% of Chavaran's bank debt and 48% of Varmeya's, about $1.0bn together. Chavaran's hunger peaks at 2.4% in 1945, against 4.2% in part 1. Over the ten years Oravento and Suravena's banks lose the most.

**Tried and changed:**

- **No restart loan:** Taluyr stayed trapped. It had already stopped paying its lenders, so a smaller debt did not buy it any coal.
- **First version:** Samarvan defaulted four or five times and got a full restart loan each time, and nearly every bank failed at nearly every deal. Smaller repeat loans, paying lenders first and holding money back for bad loans fixed both.

**Problems that remain:**

- **The same twelve nations default in both worlds:** Navarisse, Chavaran, Samarvan, Talumara, Zhaoren, Taluyr, Maravia, Dunseol, Koralen, Savarene, Doramet and Vairao. Luck changes the date and not the list, so the cause is what they buy and sell.
- **Debt still creeps up** by about one point of output in the last nine years. Varmeya, Merekhet, Indravai and Ner climb in both worlds and have not defaulted by 1961, so the test for the whole banks step is not met yet.
- **Samarvan and Talumara** keep the weakest currency allowed and both get into trouble again around 1960.
- **Strong currencies still hurt** Walaroa (output 13% to 18% lower than with free money), Aruhanga (9%) and Yaxara (5% to 8%).
- **War costs too little in the long run.** By 1951 Varmeya and Chavaran are each 3% ahead of the peaceful world, in a war with no loss of land or factories to conquest.

The dials are at the top of `defaults.py` and are guesses. With the switch off, a 12-month run matches part 1 exactly. All 220 unit tests pass.

## Living within what nations earn — passed, with Tamaruq badly hurt

The switch is the feature `means`, which needs `families` and `lenders`. The code is in `engine/means.py`. It follows one rule for all 38 nations and replaces the extra shopping list that step 2 set by hand for each nation.

- **Basics:** everyone gets the same basic basket of food, cloth, medicine and household goods. It is worth 75% of what a person in the middle nation bought in 1942. This rule never cuts it, and nations that opened below it are brought up to it.
- **Comforts:** everything above the basics, and all luxuries. Families slowly buy more while their nation earns more abroad than it spends, and less while it overspends. A nation that owes more than half a year of earnings aims for a small surplus.
- **Customers:** what debtors give up, nations with a surplus buy instead.
- **Building:** a nation that owes more than one year of earnings puts less of its own money into new factories, down to a fifth at two years.
- **Currencies** move four times as fast with trade, by at most 2% a month, or 4% in a crisis.
- **War:** a nation at war or mobilized is let off the cuts until the fighting ends.

**The test:** two twenty-year worlds, compared with the same worlds before this rule.

| In 1961 | Luck 1942 | Luck 7 |
|---|---|---|
| Nations that defaulted (before) | 0 (12) | 1, Maravia in 1953 (12) |
| World hunger | 0.000% | 0.000% |
| Foreign debt, share of world output (before) | 2.8% (9.7%) | 2.9% (10.0%) |
| Nations whose debt keeps climbing | none | none |
| World output against before | +0.7% | +0.0% |
| World trade against before | +4.9% | +3.3% |
| World tax income against before | -4.0% | -4.4% |
| Warships against before | -3.9% | -4.6% |

**Shock test:** Isandlmarke, which had no debt, loses half its livestock output for good in January 1945. Its livestock exports fall 60% that year and national output is 16% lower than without the shock. It borrows about a quarter of a year of earnings, families cut back, and the debt is gone by 1949. No default and no hunger. Output stays about 6% lower.

**Test war:** Chavaran and Varmeya still borrow heavily and default in February and June 1944. Output is back level with the peaceful world by about 1950.

**Tried and changed:**

- **Dropping the hand-made list outright** cut world trade by 35% and output by 8%. The list was also $5.4bn a year of the world's customers. Its world total is kept, because that is what farms and factories can make, but it is now shared by raising every nation's usual purchases of a good by the same percentage.
- **Slower rises for currencies,** to help Tamaruq: world trade was 17% lower by 1950 and Tamaruq was only half cured. Dropped.
- **Half the reaction speed:** debtors owed more, with no gain.
- **The first shock test** lasted one month because farm output is rebuilt every month, so it was redone.
- **The war exception** first lasted until the last soldiers were home, about eight years. It now ends with the war.

**Problems that remain:**

- **Tamaruq** pays for its oil money: its currency rises to the highest level allowed, which makes its own oil too dear for buyers abroad. In 1950 it makes $73M of oil at normal prices instead of $176M; its other industries shrink much less. In 1961 its output is about 20% lower than before, and its tax income is roughly half. Its families have among the most comforts in the world.
- **Samarvan's** families stay at or near the basics for all twenty years.
- **Maravia** stays at the basics until about 1958 and owes the most of any nation around 1950.
- **Taluyr and Chavaran** end 7% to 10% lower in output than before, Dunseol about 7%. Before, much of their debt was simply written off.
- **Governments collect about 4% less tax** and build about 4% fewer warships.
- **Fuel shortage** reaches 0.8% to 0.9% of need in 1955 and then eases.

The dials are at the top of `means.py` and are guesses. With the switch off, a 12-month run matches part 2 exactly. All 234 unit tests pass.

## Trial: a wealth fund for Tamaruq — failed and removed

Three nine-year runs with the spending rule on. The marks were set beforehand: output within 5% and tax income at least 90% of the world before the spending rule, world output and trade less than 1% lower, and no new defaults.

| Tamaruq in 1950, against before the spending rule | Output | Tax income | Currency | World trade against no fund |
|---|---|---|---|---|
| No fund | 83% | 54% | 2.21 | - |
| Oil tax of 20% only | 84% | 59% | 2.17 | -0.3% |
| Oil tax, half of oil sales saved abroad | 84% | 56% | 2.19 | -3.0% |
| Oil tax, saving more while the currency is strong | 87% | 62% | 2.03 | -1.7% |
| Slow-rising currencies everywhere (earlier trial) | 93% | 69% | 1.30 | -17.2% |
| Pass mark | 95% | 90% | | -1% |

- **It helps for three years.** In 1944 the smart fund keeps output and tax level with before. Then it reaches its limit of two years of imports, about $500M, and the problem comes back.
- **A bigger fund would not be enough.** Even when the currency was held near 1.3, tax income only reached 69%.
- **The oil tax fades with the oil:** $54M in 1944 and $11M in 1950.
- **No nation defaulted** in any of the runs.

The code was taken out again, and the engine files are exactly as they were before the trial.

## One world price for oil, and new works for Samarvan and Maravia — in, with Tamaruq and Maravia only partly helped

**Oil.** The switch is the feature `posted`; the code is in `engine/free_market.py`. Crude oil has one world price in foreign money, which follows what all exporters together would ask. A seller can go at most 5% above it, or 10% below it to clear full tanks. Buyers then choose mostly by shipping cost. A currency changes what the oil is worth at home, not what buyers pay. Refined fuel still has its own price in each nation.

**New works.** The switch is the world step `new_works`; the table is `NEW_WORKS` in `engine/new_1942.py`. Everything opens in January 1942.

| Nation | Thousand tonnes a year |
|---|---|
| Samarvan | canned food 240, refined fuel 830, electrical goods 48, wine 160, tobacco 55 |
| Maravia | canned food 120, medicine 31 |

Phosphates were approved for Maravia but left out: its present mines already cut output by more than half by 1950 for lack of buyers. Their share went to canning and medicine.

**The test:** two twenty-year worlds, compared with the spending rule alone.

| | Luck 1942 | Luck 7 |
|---|---|---|
| Nations that defaulted (before) | 0 (0) | 0 (1) |
| World hunger in 1961 | 0.000% | 0.000% |
| Foreign debt in 1961, share of world output (before) | 3.0% (2.8%) | 2.8% (2.9%) |
| World output in 1961 | -0.2% | -0.0% |
| Goods traded in 1961, by volume | -1.1% | -0.3% |
| Goods traded in 1950, by volume | -2.9% | -0.6% |

**Tamaruq,** as a share of the world before the spending rule:

| | 1946 | 1950 | 1955 | 1961 |
|---|---|---|---|---|
| Output | 107% / 109% | 106% / 103% | 99% / 91% | 85% / 84% |
| Output with the spending rule alone, luck 1942 | 88% | 83% | 82% | 78% |
| Tax income in home money | 97% / 108% | 62% / 64% | 63% / 48% | 62% / 60% |

It passes the 95% output mark until the early 1950s and misses it afterwards. It misses the 90% tax mark from 1950. Its currency stays near the highest level allowed, so tax buys more abroad than it seems: about 30% more than before in 1950, but 20% to 30% less by 1961. It owes nothing, has about $2bn abroad and its families have the most comforts in the world.

**Samarvan** ends about 3% higher in output, and its families are about 10% above the basics instead of at them. **Maravia** owes roughly half as much in 1961 and does not default in either world, but its families still stay at the basics until 1957 or 1958.

**Tried and changed:**

- **At most 5% below the world price:** Mazheran's crude exports in 1950 fell from $338M to $82M, because the nearest seller took everything.
- **At most 15% below:** well balanced, but Tamaruq only reached 89% of its output in 1950.
- **A world price for refined fuel too:** better for Tamaruq's tax, but Mazheran's output fell 6%.
- **More luxuries for families that already have plenty:** no effect. Taken out.

**Problems that remain:**

- **Oil sales are sensitive** to the size of the discount. Mazheran sells much less crude in the late 1940s and recovers by 1958.
- **Isandlmarke** ends 5% to 9% lower in output, and Yaxara 1% to 6%. Not traced.

The test war still ends in two defaults, in April and June 1944. With both switches off, a 12-month run matches the spending rule exactly. All 238 unit tests pass.

## Banks, part 3: insurance — passed

Seven nations now insure the world's sea cargo. The code is in `engine/insurance.py`, with two switches: `insurance` (premiums, losses and payouts) and `war_risks` (danger pricing and failures).

- **Premiums** on sea cargo go to the insurers instead of the ship's owner. In peace the rate is the same as before. Cargo that travels by land is not covered and works as before.
- **Losses:** storms and accidents sink 0.6% of every sea cargo. The owner is paid what the cargo cost.
- **War:** up to 1% more of a cargo is lost for each month of heavy fighting, if its buyer, seller or carrier is at war. Neutral cargo passing within 500 km of a fighting nation's port faces 30% of that danger. Premiums rise with the danger, by at most 10% of the cargo's value.
- **Ships:** owners in a nation at war also insure their merchant ships. The price follows recent sinkings, so insurers lose money at first.
- **Insurers** opened with $100M, moved from the old clearing bank's idle money. They keep about eight months of premiums in reserve, and most of it sits in banks that lend it on. Clerks' pay and the profit go home. They share 40% of every risk, help each other when one runs short, and lose customers for five years if they fail. None insures a nation that its own is fighting.

**Twenty years of peace, against the same world without insurance:**

| | World 1 | World 2 |
|---|---|---|
| World output, 20-year average | 0.0% | 0.0% |
| World trade by volume, 20-year average | +0.6% | +0.5% |
| World trade, 1958 to 1961 | +1.1% | +1.1% |
| Tax income, 20-year average | +0.1% | +0.2% |
| Nations that defaulted | 0 | 0 |
| Food shortage, 1961 | 0% | 0% |
| Insurers that failed | 0 | 0 |

Trade is slightly higher because sunk cargo is ordered again. In the last years that is just over the 1% mark, on the high side.

**What insurers keep in a year:**

| Nation | 1942 | 1960 |
|---|---|---|
| Suravena | $15M | $18M |
| Savarene | $9M | $11M |
| Aravela | $9M | $10M |
| Rakhthai | $6M | $7M |
| Omarvik | $5M | $6M |
| Orunaka | $4M | $4M |
| Walim | $4M | $4M |

Chavaran and Navarisse, the shipping nations most at risk, stay within about 2% of their earlier output and tax.

**The test war (Varmeya against Chavaran, 1943 and 1944), against the same war without insurance:**

- Payouts rise from $85M to about $190M a year, and every claim is paid.
- Premiums on the two nations' imports go from about 1.1% to 2.4% of their value. Nearby neutrals pay more as well: Yaxara goes from 0.9% to 1.3%.
- World output is 0.4% lower over the six years and world trade 0.7% lower. Both nations still default, two or three months earlier. Varmeya's output is 8% lower in 1947 and Chavaran's 3%.
- A much larger war, three pairs of nations in total war for two and a half years, sinks almost $500M a year. Premiums on the fighting nations' imports reach about 3%. Reserves fall to 58% of what insurers want, but nobody fails.

**Mistakes found while testing:** the first version quoted the war premium and then charged the normal one, so in the large war every insurer failed. It also let buyers with their own ships order goods without setting money aside for the premium, which stopped a run. Both are fixed, and all long runs were repeated.

**Problems that remain:**

- **Insurers have not failed in any run of the finished version.** Failure works in the unit tests, but it would take a worse war than the large one above.
- **Single nations move** by up to about 7% in single worlds, in different directions. That is usual between runs.
- The loss rates and reserves are guesses. The dials are at the top of `insurance.py`.

With both switches off, a 12-month run matches the economy without insurance exactly. All 247 unit tests pass.

**Changed afterwards: Suravena is the home of insurance.** The trade gathers where the firms, records and clerks already are, so Suravena now has 80% and Aravela 20%. The other five no longer insure anyone. All figures above were measured with seven insurers. Only two one-year runs were made with two, because the change moves who earns the money and not how much there is:

- **In peace** Suravena keeps $41M in 1942 instead of $15M, and Aravela $10M instead of $9M. World output changes by less than 0.1%. Suravena's own output is 0.7% lower in that year; not traced.
- **With a war from April 1942** Suravena keeps $32M and Aravela $8M. Every claim is paid and neither fails.

## Living world, stages 1 and 2: luck, families and relationships — passed, with Tamaruq's decline coming earlier

The same 1942 world can now have many different histories. The plan is in [Living World - Plan.md](<Living World - Plan.md>).

**What was added**

- **Luck** (`luck`, in `living.py`): weather, crop failures and good years, strikes and record runs, finds and mines giving out, storms, epidemics, and scandals or successes at court. Good and bad events are equally common. A world number decides everything, and the same number always gives the same history. The dial is off, calm, normal or wild.
- **Royal families and great houses** (`dynasties`, in `dynasties.py`): births, marriages, deaths, regents, disputed thrones and new dynasties. All 89 great houses have power and a feeling about their crown.
- **Relationships** (`relations`, in `relations.py`): old history and culture, slowly fading memories, trade, and shared enemies. Loans, investment, insurance and trade follow the live score.
- **The opening tables** (`world_1942.py`): family trees, houses, ruler traits from 1 to 10, cultures and old quarrels. The traits, house power, cultural closeness and quarrel points are my readings of canon and can be edited there.
- **A batch runner** (`many_worlds.py`): runs several worlds and writes a short history for each and one comparison page, in `engine/Many Worlds`.

**Results**

| | Measured |
|---|---|
| World output, five normal worlds after 6 years | -0.1% to +0.5% against the calm world |
| World output, one normal world over 20 years | -0.3% |
| Worst year of hunger in those worlds | 0.08% of food needed |
| Defaults | None |
| New rulers in 20 years | About half of the 38 thrones |
| Royal marriages with another crown | About one in five in eight family-only worlds; 8 of 68 in the 20-year world |
| Pairs that changed status in the 20-year world | 19 changes |
| Wild luck, one world for 3 years | Output within 0.3% of the calm world |

The 20-year world was compared with a run that had seven insurers instead of two.

**Mistakes found while testing:** at first nearly all royal matches went abroad, because unnamed people counted as canon's hoped-for matches. Rivalries also piled up until open enemies tripled in twenty years. Both are fixed.

**Problems that remain:**

- **Tamaruq loses oil buyers earlier.** Its output is 9% to 20% lower in 1947 in all five worlds, and 7% lower in the last four years of the 20-year world. Its strong currency makes its oil about $4 a tonne dearer than Mazheran's. The calm world loses the same sales several years later. Relationships bring it forward; with luck alone Tamaruq was back to normal by 1947. Making traders care less about mild feelings did not help and was removed.
- **Rulers still decide nothing** (added in stage 4, below). No war starts by itself yet, no alliance is made, and the feelings of the great houses affect only marriages and disputes.
- **Ships near a war** are probably not charged extra on most sea routes, because the stored routes have no drawn line to measure from. This is an older fault in the insurance work, not yet fixed or measured. It should be fixed with stage 5.
- Only one 20-year world has been run. Twenty or more are needed to judge the targets in the plan.

With all three switches off, a 12-month run matches the earlier economy exactly. All 262 unit tests pass.

## Living world, stage 3: the peacetime levers — passed

Every crown now has 38 levers, in `levers.py` (feature `levers`). They are pulled by a script. Computer rulers and players will use the same ones later. A lever that makes no sense is refused with a reason, such as "its own people are short of food".

**What was added**

- **Trade:** tariffs, export taxes, bans, limits, treaties, preferred suppliers, producers' agreements and crown reserves.
- **Treasury:** taxes, levies, crown lands, loans at home and abroad, and refusing to pay debts.
- **Industry:** paying for works, supporting an industry, charters, national direction, foreign investors and seizures.
- **Food and people:** cheaper food, rationing, schools, hospitals, homes and food aid.
- **Money and insurance:** refusing insurance or loans, rescue loans, freezing money and interest rates.
- **Straits, transit and arms:** tolls, closures, transit rights, military budgets, gifts of arms and royal visits.
- **Support at home:** the people and the great houses each have a level from 0 to 100. Low support means dodged taxes, strikes and refused levers.

**Results.** Each lever was pulled alone for two years and compared with the same world without it. "Sold" is what the nation exported in 1943.

| Lever tested | What happened |
|---|---|
| Suravena, tariff on Navarisse's machinery | Bought 8 tonnes there instead of 13,860, and more from Aravela |
| Savarene, full trade ban on Chavaran | Trade between them stopped. Savarene's output fell 1.1%, Chavaran's 0.8% |
| Merekhet, limit fertilizer exports to half, from 1943 | Sold 59% of the usual amount |
| Oravento, Tamaruq and Mazheran, sell a quarter less oil, from 1943 | Sold 66% of the usual amount. Oil abroad rose from $42 to $50. Tamaruq's output fell 6% |
| Merekhet, trade treaty with Samarvan | Bought 32% more there |
| Merekhet, support for fertilizer | Made 21% more for $23M |
| Merekhet, charter for steel | Made 33% more, and the crown got $27M |
| Ilaron, taxes up 3 points | Tax income up 18%. The people's support fell from 59 to 53 |
| Naviraya, cheaper food | The people's support rose from 60 to 66, for $63M |
| Chavaran, refuse its debts | No loans until a deal a year later. Seven relationships fell by 1.4 to 2.1 |
| Suravena and Aravela, refuse to insure Talumara | Talumara's output fell 1% |
| Mazheran, end transit for Isandlmarke | Isandlmarke's tax income fell 6% and its arms 16% |

World output stayed within 0.2% in every one of the final tests. Small nations such as Walaroa and Naviraya swing 1% to 3% in any run, so smaller changes than that mean nothing.

In a three-year world with normal luck and 28 levers pulled, one nation defaulted because it was told to. World output in 1943 was 0.3% below the world without luck or levers. Savarene, made to tax, ration and ban at once, fell to 38 support.

With no lever pulled, two years match the world without levers exactly. With the switch off, 12 months match the earlier economy exactly. All 305 unit tests pass.

**Mistakes found while testing**

- Export limits first cut sales by 95% instead of half, because "usual" was measured while trade was still starting up. In the first year a line that has hardly begun to sell can no longer be limited.
- Ending transit left the road through the same nation to the next port open. Isandlmarke's cargo then filled Ner's harbors, and Ner lost 10% of its output. Both roads now close, and guests may fill at most 40% of a partner's harbor.
- Tolls angered nations that paid nothing. Now only those who pay object.

**Problems that remain**

- **Crowded harbors and straits leave cheap goods unsold.** Aravela's steel costs $35 at home and about $90 elsewhere. It is the cheapest offer for most buyers, but almost none leaves. Port space was the usual reason. This is older than the levers. Talumara's sugar and Seyakara's sulfur have the same trouble.
- **A toll at Teluk Ramba earns Talumara nothing,** because the ships there carry its own trade. Vinh Talo brings about $1M to $2M a year at 40 cents a tonne.
- **Public works are slow.** Walim ordered schools, hospitals and homes together. After 21 months the schools were done, the hospitals nearly, and the homes not begun, because its treasury pays for one at a time.
- **A crown that loses all support** has been tested only in the unit tests, not in a full world.
- Levers have been tested for two or three years, not for twenty.

## Crowded harbors and straits — passed, with dues left off

Code: `crowding.py`. Tests: `test_crowding.py`.

**The bay of Teluk Ramba.** It is a great natural bay, like San Francisco's, with three of Talumara's cities on it. Its mouth now lets through about 10 million tonnes a month from January 1942. The two harbors inside open with room for about 1.7 million, so the mouth never limits them. This is a deliberate exception for one place, set in `DREDGED` in `modern_world.py`. After three years Talumara's output was 9% higher and its tax 10% higher.

**In use**

- **`dredging`:** companies that run a full strait pay to deepen it, one project at a time, up to three times its opening size.
- **`release`:** harbor room held for valuable cargo or for a landlocked partner goes to others at the end of the month if nobody took it.

**Built but switched off**

- **`dues`:** a full harbor or strait charges up to $2.50 more a tonne until the cargo fits, and orders that only fill up food and fuel stores wait in line. The crowding eased, from about 41 full harbors to about 10. But tax fell by about 1%, bank debts rose by about 7%, and the losses fell on Tamaruq, Tharawa and Vairao.

**Results in 1944, one world each, all with the open bay**

| | Neither | Dredging and release | Those and dues |
|---|---|---|---|
| Output | $114.47 bn | $114.70 bn | $114.25 bn |
| Tax | $12.22 bn | $12.19 bn | $12.10 bn |
| Food missing | 0.043% | 0.026% | 0.025% |
| Owed to banks | $5.19 bn | $5.32 bn | $5.55 bn |
| Aravela's steel sold, tonnes | 320,000 | 816,000 | 990,000 |
| Defaults | 0 | 0 | 0 |

**Ten years, with and without dredging and release**

| 1951 | Calm, without | Calm, with | Random, without | Random, with |
|---|---|---|---|---|
| Output | $141.67 bn | $141.56 bn | $141.83 bn | $141.78 bn |
| Tax | $13.92 bn | $13.94 bn | $13.97 bn | $13.87 bn |
| Owed to banks | $5.02 bn | $5.20 bn | $4.72 bn | $4.63 bn |
| Aravela's steel sold, tonnes | 1,250,000 | 1,410,000 | 1,150,000 | 1,540,000 |

None of the four had a default or a fuel shortage in the years compared. With all three switches off and the old channel, three years are identical to the version before this change.

**What this means**

- **Crowded harbors are mostly an early problem.** By 1951 companies have built enough room that only 1 to 4 harbors are full, with or without these rules. The rules mainly help in the first years.
- **Four straits stay full for ten years without dredging:** Tafavai, Vinh Talo, Sarn and Tanjare. With it they run at 80% to 97%. Tafavai, Sarn and Vinh Talo are deepened almost without a pause.
- **Differences of 2% or 3% for one nation may be luck.** Maravia was 2% to 3% lower in both ten-year pairs, and Walaroa 3% to 8% higher.
- **Aravela's steel is still cheap at home,** at a little under 60% of its normal price.
- The ten-year effect of the open bay alone was not measured against the old channel.

## Living world, stage 4: rulers who choose — built, with the 20-world test still to run

Code: `rulers.py` (feature `rulers`). Tests: `test_rulers.py`.

**How it works.** Once a season each court looks at its hunger, treasury, industries, markets and quarrels. It lists what it could do, ministers strike out the dangerous options, and the ruler picks by need, habit, character and some luck. Doing nothing is always an option and often wins. Peacetime only: no ruler starts a war yet.

**What holds rulers back**

- At most two small acts a season and one major act a year. Most policies stay at least a year.
- No quarrel with a nation that supplies over 10% of its food and fuel, and no food ban on the hungry.
- No act that would cost over 5% of what it earns abroad, or 10% against an open enemy.
- No new spending when a default is near.
- An act that hurts its own nation for two seasons is dropped. Proud rulers take five.

**How quarrels heal.** Everyday insults together count for at most 2.5 points. For grave ones, only the freshest of each kind counts. Two crowns can settle a quarrel, more easily under mild or new rulers or when they share an enemy. After that, the same two cannot settle again for three years.

**Results: four ten-year worlds with normal luck** (worlds 3, 5, 8 and 11), against one calm ten-year world without rulers

| 1951 | World 3 | World 5 | World 8 | World 11 |
|---|---|---|---|---|
| Output | +0.2% | +0.5% | +0.6% | +0.6% |
| Tax | +0.4% | -0.7% | +0.4% | +0.8% |
| Worst year of hunger | 0.014% | 0.009% | 0.032% | 0.010% |
| Defaults in ten years | 0 | 0 | 1 (Maravia, 1949) | 0 |
| Open enemy pairs | 14 | 11 | 11 | 8 |
| Settlements in ten years | 14 | 27 | 21 | 27 |

Rulers make about 70 decisions a year between them. The most common are visits, tariffs and treaties. Nurakai, Oravento, Yaxara, Chavaran and Savarene quarrel most.

**Worlds now have different feuds.** With the first rules, the same 14 pairs hated each other in every world. Now only three do: Oravento and Yaxara, Seyakara and Merekhet, and Chavaran and Yaxara. Fifteen other pairs are open enemies in at least one world.

**Mistakes found while testing**

- Rulers first made 150 decisions a year, 35 nations rationed fuel at once, and quarrels raced to full trade bans. Acts are now paced.
- Small insults piled up without limit, so every feud ended at -10. That led to the healing rules above.
- The same two crowns sometimes settled twice within a year or two. The three-year pause was added after the ten-year runs above. Three worlds run for three years with it had no repeats, and output stayed within 0.2% of the same worlds without it.

**Problems that remain**

- **The top four never change.** Navarisse, Varmeya, Nurakai and Talumara lead in every world. Rulers' big choices have too little lasting weight.
- **Tamaruq is weaker:** 2% to 14% below the calm world in the four runs, 8% on average. Yaxara averages 5% lower and Walaroa 6% higher. One run each, so part of this is chance.
- **Maravia is fragile.** Its people's support ends between 34 and 45, the lowest anywhere, and it is the only nation that defaulted.
- **Seyakara and Merekhet** return to -10 soon after settling.
- **The plan's targets need at least 20 worlds of 20 years.** That has not been run.

With the switch off, two years match the world without rulers exactly. All 341 unit tests pass.

## Still wrong

- **Maravia and Tamaruq** are the weakest nations: Maravia's people lose faith in the crown, and Tamaruq declines as its oil earnings fall.
- **The full test has not been run:** 20 worlds of 20 years.
- **Ships near a war** probably pay too little for insurance on most sea routes. To be fixed with stage 5.
- **Dues** for crowded straits are built but left off.

### Older notes

Measured before separate national money and the later steps, and not measured again. Some no longer hold.

- **Without `currency`, the economy does not survive twenty years.** See above.
- **Five nations are at their borrowing limit in 1951:** Naviraya, Seyakara, Samarvan, Talumara and Navarisse each owe about ten months of service output. Tax falls sharply once lending stops. The port upgrade brought this forward for Navarisse, which sold about 10% less over the decade and bought 5% more, and for Samarvan, which sold about 9% less.
- **Talumara still lives on loans.** It owes about $4.0 bn by 1951 and will reach its limit later. It needs more to sell.
- **Seven other passages are full for most of 1942:** Tafavai, Ranatuma, Sarn, Tanjare, Vinh Talo, Askeborg and Kamuyotu. All these limits were guessed from the width of the water. Teluk Ramba no longer limits anything, and the others can now be deepened: see the section on crowded harbors and straits.
- **Fertilizer is concentrated again:** the leader makes 41%.
- **Tin is still 38% short,** and consumer goods with it.
- **The deficits are financed, not cured.** By 1951 several nations, Navarisse and Talumara among them, are close to the most they may borrow. My prediction is that they would hit their limit a few years later. The new industries have to earn that money.
- **Food shortages peak in the middle.** The world figure reaches about 0.75% in 1944 and 1946 before falling.
- **Gold is a small help.** Mines add only about $30 M of new money a year.
- **Consumer goods and aluminum** are still too concentrated. Varmeya makes 38% of consumer goods, and aluminum has only five makers.

## Run it

From `engine`. After a fresh download, run this once. It makes two map files that are too large to keep in the repository, and several tests and every run need them. Routes already found are read from `Known Routes 1942.txt.gz`, so nothing has to be searched again:

```powershell
python warfighting_lab.py prepare
```

Then:

```powershell
python warfighting_lab.py run stage2 --stage 2 --features exports circulation foreign_bonds contracts industry yards payrolls recycle lifeline licensing gold
```

```powershell
python economy_checks.py stage2
```

For stage 3 add `--world fold`, and for stage 4 add `--world fold materials`. Add `ports` to that list for the port upgrade, and `farms fertilizer` for the balance fixes. `straits` and the feature `brake` are optional. Add `currency` to the features list for separate national money; its dials are at the top of `currency.py` and its tests are in `test_currency.py`. For step 2 also add `people industry` to the `--world` list and `war_debts` to the features; its tests are in `test_new_1942.py`. For step 3 also add the features `prices sellers`; its tests are in `test_free_market.py`. For step 4 also add `families factories wages investors`; its tests are in `test_market_response.py`. For step A also add `careful scale docks`; its tests are in `test_careful_growth.py`. For step B also add `uses`; its tests are in `test_real_uses.py`. For the pacts add the feature `pacts` and the world step `resources`; their tests are in `test_pacts.py`. For step C add the world step `modern_goods`; its tests are in `test_new_industries.py`. For step D also add the world step `arms`; its tests are in `test_arms.py`. For step E also add the feature `war` and list `wars` or `mobilizations` in the scenario settings, as shown at the top of `war.py`; its tests are in `test_war.py`. For step F also add the world step `luxuries` and the feature `fashions`, and set `fashion_seed` in the scenario settings for different luck; its tests are in `test_luxuries.py`. For part 1 of the banks also add the feature `lenders`; its tests are in `test_banks.py`. For part 2 also add `defaults`; its tests are in `test_defaults.py`. For nations that live within what they earn also add `means`; its tests are in `test_means.py`. For one world price for oil add the feature `posted`, and for the new works in Samarvan and Maravia the world step `new_works`; their tests are in `test_free_market.py` and `test_new_1942.py`. For insurance also add `insurance`, and `war_risks` for danger pricing, which needs `war`; their tests are in `test_insurance.py`. For the living world also add `luck dynasties relations`, and set `world_number` and `luck_level` in the scenario settings; their tests are in `test_living.py`. For the levers also add `levers` and list what crowns do under `levers` in the scenario settings, as shown at the top of `levers.py`; its tests are in `test_levers.py`. For crowded harbors and straits also add `dredging release`; `dues` is optional; their tests are in `test_crowding.py`. For rulers who choose also add `rulers`, which needs `levers` and `dynasties`; list nations under `seat` in the scenario settings to leave them to a person; its tests are in `test_rulers.py`. The feature `true_prices` is optional. The grower table is at the top of `modern_world.py`, and the money dials are at the top of `modern_economy.py`. Unit tests: `python test_modern_economy.py`, `python test_modern_world.py` and `python test_warfighting.py`. Saved runs stay on this computer in `engine/Warfighting Test` and are not part of the repository.

To run many worlds, three at a time, with everything switched on:

```powershell
python many_worlds.py run --worlds 1-6 --years 10
```

Finished worlds are kept, so the same command continues a stopped batch. After a change to the rules, use `--out` with a new folder, or old and new worlds get mixed.

To let crowns pull levers, write a list of them in a file and add it. The shape of a row is shown at the top of `levers.py`:

```powershell
python many_worlds.py run --worlds 1-3 --years 5 --script my_levers.json
```

If you change the script, give the file a new name or delete its folder in `Many Worlds`, or the finished worlds are kept as they were.
