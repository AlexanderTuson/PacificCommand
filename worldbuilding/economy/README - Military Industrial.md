# Military-Industrial Development Update

This edition uses the last user-approved targeted resources v2 opening atlas, 38 realms and their established political relations. All money is fictional CU. It is a scenario candidate, not new history. No new commodity categories or borders were introduced.

## Player controls

Edit the scenario JSON and rerun the campaign. Each realm has an ID (see the scenario's countries or opening map).

* industrial_policy: naval, continental, agriculture, heavy_industry, commerce, resources, technology, self_sufficiency. These modify investment scoring and viable project choices, not free output; the same options remain available to other countries.
* food_policy: market, strategic_reserve, self_sufficiency, export, rationing. This sets paid stock targets; rationing reduces modeled nonessential/baseline food demand by 5%. Actual stock remains physical; no reserves are granted.
* realms: tax_rate, tariff_rate, export_duty bounded respectively to 0–45%, 0–50%, 0–35%. Existing imports and repayment schedules, diplomatic scores, duty preferences, embargoes, quotas, and bilateral foreign loans remain available.
* development_orders: realm, kind, optional commodity, budget, first_month, months, bond_finance. All projects consume actual materials and money and only add capacity when completed. Project classes include farm, irrigation, factory, power, rail, extraction, research, port, bulk_terminal, oil_terminal, storage, merchant, yard, yard_expansion, heavy_slip, repair_yard, plus existing civic investments. Port/terminal upgrades apply diminishing returns. Heavy-slip construction raises a suitable yard's tier by one; tier 5 is required for heavy hull capacity. Yard expansion adds a distinct lower-tier installation. Yard modernization affects actual procurement work rate. Repair yards improve the repair capacity index; the engine does not yet simulate battle damage or individual repair queues.
* procurement_programs: the standing user-approved programs remain, with optional cash-constrained autonomous programs in naval/continental policy realms. Orders create paid requests for existing manufactured goods, including specialized outputs. There is no automatic commissioning or invented fleet canon.
* Existing bilateral trade policies approximate export contracts with preferential terms and quota limits rather than take-or-pay contracts; banks can make funded short-term domestic loans and existing bilateral development loans. Fixed project appropriations can target strategic industries; the simulation does not represent individual private firm equity ownership, full foreign direct investment contracts, or a separate subsidy law.

## Implementation

Stage 1: strategic reporting (common-price real GDP, goods value added, treasury receipts, hull throughput, heavy slips, induction, food and energy, shipping, research, lending, debt).
Stage 2: finance actual feasible landed orders, redeem bank-owned clearing claims only against liquid cash, relax export surplus thresholds for established grain and mineral exporters. Revision 2 additionally funds real payroll requirements out of bank deposits with reserve and exposure limits; loans are repaid only from available firm cash.
Stage 3: bounded cultivated hectares and potential land approximated from development of existing mapped agricultural districts, funded irrigation, actual fertilizer/equipment/fuel-dependent agronomy, finite storage, national food policies. This is not a detailed cadastral land survey; geographic expansion outside existing districts requires a further map edit.
Stage 4: alternative fertilizer lines (gas, coal, and mixed mineral recipes) carved out of existing factory capacity, with the same fertilizer commodity. No new opening industrial output granted. Existing approved phosphate deposits in Aruhanga and Maravia are retained.
Stage 5: more productive industry and extraction investment; account for prospective inputs and funded orders in factory inventory targets. Extraction projects develop the existing national mineral/oil/gas portfolio rather than creating new deposits.
Stage 6: distinct port/terminal, storage, rail, merchant, yard, heavy-slip and repair projects. Projects require resources, payer balances, eligible geography and construction time. Heavy slips have an explicit minimum capital requirement.
Stage 7: flexible industry strategies across every realm. No mandatory exclusive niche. Opening specialties are informed by the existing historical motivations, with authored defaults that can be edited.
Stage 8: credible procurement needs enter input forecasts and recurrent trade orders; actual material and cash prerequisites still decide progress.
Stage 9: incorporate all user-approved resource changes from targeted resources v2; no extra unapproved geographical changes.
Stage 10: compare completed ten-year candidate to prior recovery run with independent stock, money, freight and population accounting audits. Supplemental independent stage/shock screens are runnable, not claims of guaranteed success.

## Run

From the extracted directory, enter Pacific Command Recovery. Requires Python with NumPy, SciPy, Shapely, Playwright and Chrome.

```powershell
python run_military_industrial.py revised
python military_report.py "Military Industrial Revised Campaign"
python military_stress.py
```

The opening Atlas and scenario are supplied in the package. The runner reads the targeted opening geography from the sibling outputs directory and produces new annual ledgers. For exact prior comparisons, restore the Recovery Banking Campaign directory from the preceding Recovery Economy archive. Route calculations are cached when prior campaign ledgers are supplied; without them the terrain route solver recomputes valid routes from the map.

No growth multiplier or guaranteed GDP figure is imposed. Use the audited results to distinguish successful gameplay changes from targets still not met. Annual shipbuilding and recruitment are estimates, not actual ship count or operational battle outcome.
