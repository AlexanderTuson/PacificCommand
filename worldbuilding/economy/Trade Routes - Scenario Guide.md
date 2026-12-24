# Pacific Command 1942 trade atlas

Open Atlas - Pacific Command Trade Routes.html (not included here), then choose **Economy → Trade routes**. The app runs offline. The corresponding Atlas project is `Pacific Command - 1942 Trade Routes.atlas.json`.

Pick a month, realm, and commodity. **Dispatched** reports orders that left their origin. **Arrived** reports goods that reached their destination. **In transit at month end** reports cargo already dispatched and due in a later month. Choose a passage to see crossings dated to that month. Select a lane to see cargo, ports, dates, inland connections, and payments. Cyan indicates general cargo, blue dry bulk, amber tankers, and dashed green overland freight. A selected lane shows its modeled inland connections in pale dashed lines. Lanes that wrap appear on both map edges.

**Varmeya crude oil** opens the first worked example. The goods ledger shows domestic extraction, receipts, consumption at refineries, stock held, and import orders left unfilled. **Realm money and population** shows GDP, household income, crown funds, foreign reserves, credit, and spending by category. Currency values use a common scenario unit, CU. The previous Economy layers still show the opening estimates and resource geography.

## What the model measures

| Area | Calculation |
| --- | --- |
| Population | The Atlas total for each realm is preserved. Development and industrial or port activity estimate the urban share and distribute that share among mapped settlements. |
| Production | Operating resource regions supply raw goods. Latitude adjusts crop timing. Factories consume recipe inputs from available stock and throttle production when those inputs run short. Crude oil and refined fuel have separate ledgers. |
| Demand | The original civilian and public estimate is allocated across households, civil government, and military use. Industrial demand comes from the factory recipes. Military fleet and army sizes inform the public allocation. |
| Inventory | Monthly stock accounts reconcile opening stock, production, receipts, domestic use, industrial inputs, export dispatches, and storage losses. Receipts enter the destination ledger on the scheduled arrival month. |
| Trade | Buyers compare eligible offers by delivered cost, time, and trade policy. The monthly allocation protects local reserves and gives staples and fuel priority. Each order uses shared supply, logistics, and funding capacity. |
| Transport | Sea paths use the Atlas coastline and sampled depth. Inland corridors follow the land terrain and connect producers or consumers with ports or neighboring realms. Port load and unload slots use their respective months. Ships reserve round-trip capacity, including the portion of a voyage in the next month. |
| Wealth | Estimated GDP is the value of goods produced less the intermediate goods used, plus a provisional services estimate. Earnings, taxes, government spending, and overseas purchasing power each have separate ledger entries. |
| Settlement | Orders post cargo payments, freight, insurance, fees and domestic duties. Finite foreign reserves and clearing-bank credit fund purchases. Where available, reserves can also be converted into trade working capital to pay local charges. |

The source establishes resources, terrain, towns, population, military strength and industry. Commercial ports, berth capacity, merchant fleet size, settlement populations, institutional parameters and financial opening balances are scenario estimates. Ocean routes link the selected ports directly. Inland lines are terrain-checked estimates, since the frame has no surveyed road, rail or gas pipeline network. National stock pools use representative production and destination feeders. The solver makes a reproducible monthly allocation, with dispatches placed late in the month. It represents shortages instead of supplying every order automatically. The opening script assumes neutral diplomacy and gives gas a trade route only when an authorized land corridor is present in the scenario. Historical ivory remains an archival resource, and shipyard activity is represented as capacity.

## Rebuild or change the scenario

### Continuing 1942–1951 campaign

Open Campaign Overview.html (not included here) to compare the world or any realm over the full campaign. Each year links to its offline Atlas. Its **Campaign year** selector opens a different year's monthly ledger and map. Stocks, prices, money, foreign debt, ships at sea, industrial investments, training and hull work continue at the December boundary.

Open **Economy → Open economy dashboard → Economic policy**. Pick a realm and month to start a new priority or repayment policy. Queue improvements at mapped machinery works, ports and shipyards. An improvement spends treasury funds and actual goods in each productive work month. A completed improvement starts affecting capacity the following month. It can remain unfunded or wait for materials. **Programs** continues to handle recruitment and naval construction.

The import dashboard reports essential, industrial and discretionary purchases separately. Essentials can use available trade credit. The industry policy allows limited credit for working inputs. Optional imports spend foreign cash within the applicable budget. The repayment choices trade off reserve rebuilding, principal payments and a longer schedule with higher interest.

Domestic freight, producer payments and customs duties clear against local accounts. A portion of existing service output is purchased internationally and paid in foreign currency. Firms distribute part of retained earnings above working cash to households, commercial firms and the treasury. These payments move existing funds between accounts. The **Money** ledger lists each settlement.

Download the draft before changing years. Replay the draft into its own folder from the Atlas directory.

```powershell
python build_campaign_atlas.py --scenario "$env:USERPROFILE/Downloads/Pacific Command - Market Scenario Draft.json" --output "My 1942 Campaign"
```

The builder can recreate the default campaign map and scenario with `--refresh-resources`. A saved campaign ledger can be rendered again with `--render-only`. The default run models the opening diplomatic agreements and scheduled investments. Year-to-year results reflect the economy and those decisions. Population, mapped boundaries and conflict outcomes are inputs to the scenario.

### 1942 Balanced Economy edition

Open the balanced Atlas (not included here) and choose **Economy → Open economy dashboard**. **Goods** separates final demand from the inputs that would be needed to run every factory at capacity. **Programs** shows standing forces, training, yard progress, actual treasury spending and the reason work stops. Coverage in the food basket is a share of modeled tonnes.

A recruitment program takes three months to train each funded intake. A yard can work on one hull at a time and needs the appropriate tier, cash and usable materials. Escorts take seven funded work months. Capital ships take 39, so the 1942 report follows those ships through their opening year. Added forces have recurring supply and payroll costs. The four opening programs are scenario examples.

You can add or remove orders in **Programs** and download the scenario draft. Rebuild the draft into its own folder from this directory.

```powershell
python build_trade_atlas.py --project "1942 Balanced Economy/Pacific Command - 1942 Balanced Resources.atlas.json" --scenario "C:/path/to/Pacific Command - Market Scenario Draft.json" --output "My 1942 Scenario"
```

The balanced source contains the new mapped production districts, deposits and factories. `rebalance_world.py` recreates that source and the default balanced scenario. Demand factors, working inventories, port capacities and procurement costs are scenario estimates.

### Earlier trade editions

Edit a copy of 1942 Trade Scenario.json (not included here) and choose a new output folder to keep the opening edition for comparison. The builder runs Python with NumPy, SciPy, Shapely and Playwright. It samples terrain using the local Atlas and Chrome.

```powershell
python build_trade_atlas.py --scenario "My 1942 Scenario.json" --output "Scenario Output"
```

- `realms` accepts entries keyed by realm ID. Examples include `opening_fx`, `credit_limit`, `tariff_rate`, `export_duty`, `demand_multiplier`, `forces_multiplier`, `production_multiplier`, `urban_share`, `merchant_payload` and `reserve_months`. Rates are fractions. If overriding `reserve_months`, include `food`, `fuel` and `other`. Fleet capacity uses the `general`, `bulk` and `tanker` cargo modes.
- `ports` accepts entries keyed by Atlas city ID. Set `disabled`, `preference`, `monthly_tonnes` or `cargo_tonnes`. A candidate still needs a depth-checked connection to the sea.
- `policies` accepts directed terms with `seller`, `buyer` and `commodities`. An entry can set `first_month`, `last_month`, `embargo`, `license`, `quota`, `tariff`, `export_duty`, `risk` and `preference`. Negative `preference` makes a supplier more attractive. A quota is in tonnes per month. Omit a selector to apply the term to all values of that selector.
- `disruptions` accepts `first_month`, `last_month`, `close_ports` and `close_passages`. Port and passage IDs appear in the generated project. Rebuilding recalculates purchases and routes. Existing booked capacity and dates influence which alternatives the next order can use.
- `passages` accepts authored IDs, names, two shore points in Atlas coordinates under `gate`, and `monthly_tonnes`. Set `estimate_passages` false to use authored passages alone. `gas_corridors` accepts `seller`, `buyer` and `monthly_tonnes` for eligible neighboring realms connected by land.
- `charter_realms` allows listed merchant fleets to carry third-party cargo. The clearing bank’s funding share and interest are editable separately.

This sample changes the Varmeya–Tamaruq crude trade in April and May. Use it as one entry inside the scenario’s `policies` array.

```json
{
  "name": "Temporary crude export license suspension",
  "seller": "05B",
  "buyer": "06A",
  "commodities": ["oil"],
  "first_month": 4,
  "last_month": 5,
  "license": "withheld"
}
```

Run `python verify_trade_atlas.py --check-browser` to compare the opening edition against its source and exercise the offline Atlas. Point `--output` to a different generated folder to audit that edition with the opening scenario’s acceptance checks.
