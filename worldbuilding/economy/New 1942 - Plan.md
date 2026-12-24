# New 1942: starting conditions and a working market

**Design approved by Alexander on 22 December 2026. Steps 1 to 4 are built and tested. Step 5 became the [banks plan](Banks%20-%20Plan.md).** Results are in the [build log](README%20-%20Modern%20Economy.md). Money is in game dollars per year. "Today" means the 1942 test year with the new farms and fertilizer works. GDP and balance estimates are arithmetic on that year, not a simulation.

## 1. What is wrong today

**The start is lopsided.** The biggest nation has 40 times the people of the smallest. Navarisse, Varmeya, Samarvan and Chavaran live on foreign loans from the first year. Oravento earns 22% of its GDP more abroad than it spends.

**The market is only half free.** This is what the simulation really does:

| Part | Today |
|---|---|
| Buying | **Free.** Buyers compare every seller's price, shipping, tariff and politics, and pick the best |
| Selling | **Not free.** Sellers can't choose. Buyers are served by need and a rotating order, whatever they would pay |
| Prices | **Fenced in.** Most goods can only move between about 0.8 and 1.7 times a fixed world price |
| Factories | **Ignore profit.** They run while they have materials and storage room, even at a loss |
| New factories | **Chosen by shortage and policy,** not by what would make money |
| Families | **Ignore price and pay.** They want the same goods when prices double or wages stop |
| Wages | **A fixed share** of what is produced |
| Loans | **Nearly the same interest for everyone,** however risky |
| Services | **Mostly a formula** based on population. A hidden $1.4bn a year also props up nations short of cash |
| Money | **One world currency.** Heavy importing drains the cash that pays wages and taxes |
| Governments | **Many controls, but nobody turning them.** Tariffs, taxes and embargoes stay wherever the scenario sets them |

## 2. New starting conditions

### The rules I used

1. **No ordinary nation has more than 8 times the people of another.** The range is 10 to 76 million. Walaroa and Vairao stay tiny. Tharawa stays at 10 million.
2. **World population barely changes:** 1,078 to 1,085 million.
3. **History decides the ranking.** The great powers stay the great powers. Borders, wars, rulers, armies and fleets do not change.
4. **Every nation starts within 3% of GDP of balance.** Oravento and Tamaruq may earn up to 5%, because oil money is part of who they are.
5. **Every nation keeps a real weakness,** so trade, straits and blockades still matter.
6. **Nobody gets people its farmland can't support** without good exports to pay for food.

### The nations

"Foreign balance" is what a nation earns abroad minus what it spends abroad, as a share of GDP: **today → with new populations only → target**. Industry has to close the last step.

### Great powers

| Nation | People, M | GDP, $bn | Foreign balance | Industry change | What history keeps |
|---|---|---|---|---|---|
| Navarisse | 96 → **76** | 8.7 → 6.9 | -7% → +1% → **-1%** | Refine its own oil. Keep the new farms. Vehicles later | Still the most populous crown, with the strongest industry |
| Varmeya | 78 → **68** | 7.5 → 6.5 | -8% → -4% → **-1%** | Bigger refinery at Sreva, a second steelworks, more consumer goods to sell | Still first on its continent, and still short of oil and coal |
| Nurakai | 67 → **62** | 6.7 → 6.2 | -1% → +2% → **0%** | Cloth mills. Loses some steel customers | Mass industrialization, and still a match for Samarvan |
| Talumara | 62 → **56** | 6.1 → 5.5 | -2% → +2% → **0%** | Fertilizer and chemicals for export. Medicine later | Rising commercial challenger to Varmeya |
| Samarvan | 64 → **56** | 5.9 → 5.1 | -9% → -5% → **-2%** | Refineries for Oraventine crude, cement, copper goods. Railway goods later | Four Roads trade and lending; still short of coal and oil |
| Chavaran | 60 → **54** | 5.9 → 5.3 | -5% → -2% → **-2%** | Cement and consumer goods beside its steel. Ships for sale later | Industrial empire rebuilding; still short of oil |
| Mazheran | 60 → **52** | 5.9 → 5.1 | +1% → +6% → **+1%** | Sells less fuel. Builds steel and machinery | Oil wealth being turned into industry |
| Indravai | 50 → **48** | 4.3 → 4.1 | -6% → -4% → **-1%** | Cotton for its idle mills, a refinery, cement | Textiles, and balance to Navarisse |
| Zhaoren | 40 → **42** | 3.9 → 4.1 | +1% → -1% → **0%** | Consumer goods and cloth. Electrical goods later | Coal and steel; still imports ore and food |
| Aravela | 29 → **34** | 3.1 → 3.7 | +2% → -3% → **0%** | Iron contracts to restart idle steelworks, paid shipping. Ships for sale later | Largest navy, and trade as its lifeblood |

### Regional powers

| Nation | People, M | GDP, $bn | Foreign balance | Industry change | What history keeps |
|---|---|---|---|---|---|
| Merekhet | 43 | 3.8 → 3.8 | -1% → -1% → **-1%** | Turn about half its idle fertilizer works into chemicals. Explosives later | Rebuilding after the lost foothold |
| Suravena | 32 → **34** | 3.0 → 3.2 | 0% → -2% → **+1%** | Real banking and insurance income, small refinery | Mediator and commercial lawgiver |
| Oravento | 30 → **32** | 3.7 → 3.9 | +22% → +19% → **+5%** | Sells about half as much refined fuel and more crude. Buys machinery and cement | Oil money and foreign lending; still wants Vitoria back |
| Ilaron | 24 → **28** | 2.9 → 3.4 | +11% → +5% → **+2%** | Machine tools and electrical equipment | Engineers, railways and arms houses |
| Seyakara | 23 → **27** | 2.2 → 2.6 | -4% → -8% → **-3%** | Restart idle chemicals, more machinery. Radio and optics later | Ambitious, small in numbers, costly fleet and garrison |
| Doramet | 27 | 2.1 → 2.1 | -3% → -3% → **0%** | Meat packing. Water-powered metals if the map supports it | Highland faith and valley farms |
| Veyland | 25 → **27** | 2.7 → 2.9 | +9% → +6% → **+2%** | Refine its own oil. Buys more machinery and cloth | Largest of the three Avarni crowns |
| Walim | 25 → **27** | 2.2 → 2.4 | +4% → +1% → **+1%** | Aluminum and paper. Film later | Trusted go-between in the south |
| Koralen | 24 → **26** | 1.9 → 2.0 | -2% → -5% → **-2%** | Meat packing, wool cloth, arms, refinery using Tamaruqi crude | Industry born of the Koralen War |
| Savarene | 21 → **24** | 2.0 → 2.3 | +1% → -3% → **-1%** | Wine and consumer goods. Spirits and ships for sale later | Aravela's naval and financial rival |
| Dunseol | 20 → **21** | 1.9 → 2.0 | -5% → -6% → **-1%** | Consumer goods and steel. Tungsten alloy steel later | Independent between Nurakai and Oravento |
| Rakhthai | 20 → **21** | 1.7 → 1.7 | -6% → -8% → **-1%** | Silk and cotton cloth, paid banking. Universities later | Neutral broker of the 1913 peace |
| Daranow | 18 → **21** | 2.1 → 2.4 | +15% → +9% → **+3%** | Sells less grain and cement. Buys machinery | Warsame estates and coal |
| Ner | 18 → **21** | 1.8 → 2.1 | +8% → +3% → **+1%** | Cement and wine. Engineering work abroad later | Cement, wine and shipyards |

### Smaller crowns

| Nation | People, M | GDP, $bn | Foreign balance | Industry change | What history keeps |
|---|---|---|---|---|---|
| Taluyr | 16 → **18** | 1.2 → 1.4 | -6% → -9% → **-1%** | Meat packing, sulfur, transit fees | Everyone needs its roads |
| Nalaru | 15 → **18** | 1.5 → 1.8 | +10% → +3% → **+1%** | Processed food and cloth from its own cotton. Spirits later | Two crowns, one river and island trade |
| Naviraya | 17 | 1.4 → 1.4 | -13% → -13% → **-3%** | Tea, gems, fish canning, small refinery | Exile court; little land, wary of Mazheran |
| Omarvik | 11 → **15** | 1.3 → 1.8 | +19% → +7% → **+3%** | Paid merchant shipping | Keeper of the northern passage |
| Isandlmarke | 10 → **14** | 0.8 → 1.1 | +7% → -4% → **0%** | Gold, copper goods and canned meat | Landlocked, growing army |
| Orunaka | 7 → **11** | 0.9 → 1.4 | +23% → +5% → **+3%** | Paid freight. Ship repair later | Sea power through neutrality |
| Farvik | 6 → **10** | 0.5 → 0.8 | -10% → -22% → **-3%** | Fish canning, timber and paper. Alloy steel later | Still paying for the 1914 defeat |
| Tamaruq | 5.5 → **10** | 0.7 → 1.3 | +43% → +15% → **+5%** | Small refinery. Buys more cloth, food and machinery | Vast, empty and oil-rich |
| Aruhanga | 5 → **10** | 0.6 → 1.2 | +26% → 0% → **+1%** | Coffee and processed food. Quinine later | Chiefly trade network |
| Yaxara | 7 → **10** | 0.6 → 0.8 | 0% → -11% → **-2%** | Smelts Vinh Saran bauxite. Rubber, port fees | Independent, but lives off the straits |
| Maravia | 7 → **10** | 0.6 → 0.8 | +3% → -9% → **-2%** | Copper goods, cement, paper | Mountain crown that puts industry first |
| Tharawa | 10 | 0.8 → 0.8 | -6% → -6% → **-1%** | Paper from its timber, tea, cloth | Unchanged size, as you asked |
| Walaroa | 2.8 | 0.2 → 0.2 | +2% → +2% → **+1%** | Cocoa and salt. Ship repair later | Stays small |
| Vairao | 2.4 | 0.3 → 0.3 | +11% → +11% → **+3%** | Nickel. Ship repair later | Stays small |

Items marked "later" belong to industries from the approved 1940s plan that don't exist yet, so the first version can't rely on them.

### Resources

- **Fuel is the biggest change.** Mazheran and Oravento sell about two thirds of the world's traded fuel. Refineries go to nations with their own oil or safe crude suppliers, so crude is traded more and refined fuel less. No one keeps more than 30% of refining.
- **No new oil fields.** Oil stays where history put it.
- **Cement** is short by about $320M and is too heavy to ship well, so large users make more of their own.
- **Merekhet's fertilizer works are mostly idle.** Part of them become chemical works.
- **Idle factories come first.** Indravai's mills, Aravela's steelworks and Seyakara's chemicals get materials before anyone builds new ones.
- **Smaller crowns that grow also get more farms, mines and workshops,** so new people arrive with jobs.

### Debts from history

Some nations would open 1942 owing money, which gives the world a past. My suggestions:

- **Owing:** Navarisse (Koralen War), Seyakara (Peninsular War), Farvik (Northern Passage War), Savarene (Eastern Crowns War), Chavaran (rearmament).
- **Lending:** Oravento, Suravena, Samarvan, Ilaron.

Each would be small enough to repay, at most 10% of GDP.

## 3. Rules for a real market

### Money
1. **Every crown has its own home money.** Wages and taxes are paid in it, so imports can no longer bankrupt a government.
2. **Imports need foreign money,** earned by selling abroad or borrowed.
3. **Exchange rates move.** If a nation buys too much, its money slowly falls. Imports get dearer and its exports get cheaper, so the gap shrinks by itself. This is the main cure for runaway debt.
4. **A crown can print money, but prices rise.** Printing is a wartime tool with a cost.

### Buying and selling
5. **Prices follow cost and scarcity.** The fence is widened to roughly 0.3 to 4 times normal, so shortages and blockades hurt.
6. **Sellers choose their buyers.** They take the best offer after shipping, risk and politics. A rival can still buy, at a higher price.
7. **Families react.** When prices rise or pay falls, they cut luxuries first, then clothing and goods, and food last.

### Business
8. **Factories follow profit.** Losing money means cutting output, then closing. Making money means expanding.
9. **Investors build where profit is,** at home or abroad.
10. **Wages follow the need for workers.** People slowly move from farms and failing trades to growing ones.
11. **Banks judge risk.** Safe borrowers pay little and risky ones pay more. A nation can default, and then struggles to borrow for years.
12. **Services are really sold.** Shipping, insurance, banking and repair replace the hidden $1.4bn, a little each year.

### Limits on the free market
Real 1940s markets had limits too, and a war game needs them:

- Families always get basic food first, if the nation has it.
- War, embargoes and strait closures override any deal.
- Controls on arms sales to rivals stay.
- Exchange rates can't jump more than about 2% a month outside a crisis.

## 4. What each government can do

| Lever | What it does | The catch |
|---|---|---|
| Tariffs *(exists)* | Protect home industry, raise money | Dearer goods, others retaliate |
| Export taxes, licenses and embargoes *(exist)* | Starve a rival | Lost sales |
| Trade preferences *(exist)* | Favor friends | Pay more than the best price |
| Income and business tax *(exist)* | Fund fleets and armies | Slower growth |
| Building and industry policy *(exist)* | Factories, ports, farms, yards | Costs cash |
| Food policy and rationing *(exist)* | Survive a blockade | Unhappy families |
| **Interest rate** *(new)* | High supports your money, low grows business | You can't have both |
| **Exchange rate** *(new)* | Let it fall to win exports, or defend it | Defending burns reserves |
| **Subsidies** *(new)* | Win a market below cost | Drains the treasury |
| **Foreign loans and aid** *(new)* | Buy influence | They may not pay |
| **Printing money** *(new)* | Pay for a war | Inflation |
| **Stockpiles** *(new for most goods)* | Outlast a blockade | Money tied up |

**The other nations must use them too.** Each crown would review its economy every three months and act in character. Timur would lend and wait, Pieter would subsidize shipyards, and Samira would trade access for influence. You would control only the nation you play.

## 5. Build order

Each step has an off switch and is tested for twenty years. You see the results before the next.

| Step | Work | It passes if |
|---|---|---|
| 1 *(built)* | Home money and exchange rates | No government loses half its tax income just because it imports |
| 2 *(built)* | New populations, farms, industries, refineries and old debts | Every nation starts within its target, and food shortage stays under 0.5% |
| 3 *(built)* | Free prices and sellers who choose | Shortages raise prices, and nobody loses vital supplies in peacetime |
| 4 *(built)* | Families, factories, wages and investors react | Unprofitable plants shrink, and world output is no lower |
| 5 *(parts 1 to 3 of 4 built, and the spending rule: [Banks plan](Banks%20-%20Plan.md))* | Banks that judge risk; paid services replace hidden help | No nation's debt keeps climbing |
| 6 | Crowns that manage their own economies | They respond to a test blockade sensibly |
| 7 | Return to the approved plan: expertise, medicine, vehicles and the rest | As already agreed |

**Proposed before step 5, awaiting approval:** [Real uses, arms and luxuries](Real%20Uses,%20Arms%20and%20Luxuries%20-%20Plan.md). It would also bring forward most of step 7's new industries.

This replaces the old stage 5. Its prices move into steps 3 and 4 here, and expertise moves to step 7.

## 6. Risks

- **The estimates are rough.** Population changes help, but industry still has to shift about $3.7bn a year of trade. I changed only what people consume, not how many work. Step 2 will need adjusting after its first test.
- **Free markets create losers.** Some factories will close and some nations will slip. That is the point, but it needs watching.
- **Small land, more people.** Maravia, Seyakara and Yaxara must import food, so a blockade could starve them.
- **Canon must change.** If you approve the populations, the 1942 population table and a few biography lines need updating.

## 7. Decisions made (22 December 2026)

1. **Populations:** approved as listed.
2. **Money:** floats. There is no gold standard.
3. **Old war debts:** yes, nations start with them.
4. **Industries:** approved as listed.
