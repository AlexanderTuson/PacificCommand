# Pacific Command 1942 markets

Open `Atlas - Pacific Command Markets.html` and choose **Economy → Open economy dashboard**. The country, month, and scenario selectors apply to the dashboard and map. **Economy** shows the country’s annual activity and its current trouble spots. **Goods** shows each commodity, its receipts versus orders, and the supplier quotes. **Money** shows the domestic accounts and external payments. **Capacity** shows the yard tiers, estimated shipbuilding, and the army’s supply and intake estimates.

## Play through the two prepared years

1. Open **Varmeya** and look at **Goods → Crude oil**, **Money**, and **Capacity** in the opening market.
2. Choose **April conflict · Varmeya and Oravento** and April or a later month. The economy dashboard compares the new run with the opening market. The routes layer draws the closed area around Sarn in the months it is active. In the conflict case, Varmeya cannot open new trade with Oravento from April, trades on preferential terms with Tamaruq, and faces controlled-goods restrictions with Zhaoren.
3. Open **Diplomacy** to see the active relationship and a separate editable draft. Use the **Relation matrix** to navigate all 38 realms. The example is a test scenario. The opening file uses neutral defaults wherever the scenario supplies no relationship.

## Make a different scenario

In **Diplomacy**, choose the counterpart and months. Set a bilateral relationship, add a directed import tariff, embargo, preference, or quota, or change the selected realm’s mobilization setting. Select a passage or mark two corners on the Atlas to close a maritime area. The draft keeps those changes in memory until downloaded. The finished runs in the scenario selector are recalculated data.

Download the draft, then run the builder from the Atlas folder. The first run in the new edition is the opening market. The downloaded draft is available as the second selectable run. Explicit output folders let you compare multiple editions.

```powershell
python build_trade_atlas.py --reuse-opening "Pacific Command - 1942 Markets.atlas.json" --compare "$env:USERPROFILE\Downloads\Pacific Command - Market Scenario Draft.json" --output "My Market Scenario"
```

To build the supplied comparison again, run:

```powershell
python build_trade_atlas.py --compare "1942 Market Conflict Example.json"
python verify_trade_atlas.py --check-browser
```

Use `--scenario PATH` to make a custom opening case. The builder requires Python, NumPy, SciPy, Shapely, Playwright, and a local Chromium browser. The generated Atlas runs offline.

## How choices are applied

| Choice or change | Effect on the market |
| --- | --- |
| War declaration | New direct orders in either direction are blocked from the declared month. Cargo already dispatched stays booked subject to the route restrictions on its crossing dates. |
| Rival or hostile relation | Controlled manufactures and uranium are restricted. Other goods face less favorable terms and insurance. |
| Trade agreement or alliance | The buyer favors the counterparty’s eligible landed offer and receives lower tariff and insurance assumptions. |
| Directed tariff, license, preference, or quota | This applies to the buyer, seller, commodities, and months selected. The war and controlled-goods rules have priority over preferences. |
| Closed passage or waters | Buyers may take a verified alternate wet path or use another port or seller. Crossing-date and berth checks apply even when a voyage spans multiple months. |
| Mobilization | Existing equipment, supplies, and fuel face a larger public claim during the selected months. Shipyard and recruitment estimates respond to the resulting industry, budget, and supply. |

The model now lets realms cover much of a rice or wheat shortfall with available alternate grain, while keeping the physical withdrawal charged to the commodity consumed. Fertilizer access affects subsequent farm output by a bounded amount. A mill can preserve textile capacity while specializing only a portion in silk. Luxury workshops can use optional premium materials, and traders can settle small, high-value consignments. Realms with higher development and household spending power bid more for luxuries. Gas production follows usable demand, storage, and explicitly licensed land corridors. Crude production is held back as finite storage and outlets fill. Shipyard capacity is tracked separately from the commodity market. Historical ivory retains its archival status.

## What to calibrate next

1. **Set the world’s starting relations and real ports.** Use the matrix and scenario configuration to add established trade pacts, embargoes, and actual heavy yards. Compare the opening run with specific changes to port or import capacity, then adjust from the observed results.
2. **Distinguish domestic distribution from foreign trade.** Add surveyed rail, river and port-to-industry connections once they exist in the Atlas. Replace representative inland feeders with dated capacity reservations and allow staged shipments through hubs.
3. **Turn capacity estimates into orders.** Add treasury-funded construction and recruitment queues with budget commitments, occupied yards, monthly consumption, and crews needed for completion. Compare a fleet expansion with keeping merchant tonnage, refineries and the existing army supplied.
4. **Carry each year forward.** Roll inventories, debt, deployments and capacity investment into the following frame. Add contracts, domestic saving, workshop expansion, and long-run adjustments to wealth and employment.

Capacity figures are game estimates for the opening year. Existing army and warship totals come from the Atlas. Yard tiers provide a provisional test for capital construction, while actual modeled industrial coverage and budget constrain the estimate. The current dashboard reports capacity, and construction queues belong to the next expansion.
