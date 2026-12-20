# Pacific Command — 1942 Economic Atlas (working register)
 
This opening-world economic design extends the approved 38-realm atlas and force establishments. It is a **scenario planning model**, not historical observations, a geological survey, or an implementation of the game engine. All production tonnages, industrial capacities, prices, and bilateral trade estimates are synthetic and subject to balancing. No borders, settlements, sovereigns, armies, naval registers, or game code are changed.

## Files
- RESOURCE_REGISTER_1942.csv — 605 geocoded natural-resource districts; province IDs, commodity, abundance, exploitation, year output, approximate map XY, oil reserve share where applicable.
- INDUSTRIAL_REGISTER_1942.csv — 345 city-linked factories, refineries, steelworks, shipyards, and other installations; annual output and recipe inputs. Shipyards use dockwork capacity indices, not arbitrary ship tonnage.
- COMMODITY_CATALOG.json — 40 primary commodities, 14 manufactured goods, one shipyard capacity category; recipe inputs, model consumption and relative value benchmarks.
- NATIONAL_BALANCES_1942.csv — 2,014 country/commodity production, civilian/public demand, industrial demand, modeled trade and residual balances.
- NATIONAL_PROFILES_1942.csv — 38 national profiles, development estimates, indicative trade totals and leading commodities.
- INDICATIVE_TRADE_1942.csv — 1,773 suggested surplus-to-deficit allocations; reference value units are arbitrary modeling weights, not currency or actual commodity prices. No signed trade agreements or navigable routes are established.
- UNPLACED_CANDIDATES.csv — legacy provinces without polygons: Oravento's Vitoria, Nurakai's Outer Roads, Talumara's Oceanside Stations, Chavaran's Palevau and Aravela's North Isles. These records are excluded from output; don't restore ownership from old names. One unassigned Seyakaran piece is also outside this resource placement.
- placements.txt, industry.txt, populations.json, build.py — editable seed data and deterministic generation/validation. Run with Python, NumPy and Matplotlib, passing the exact atlas file path as the first argument.

Source: user's Pacific Command - 1942.atlas (9).json, 214 province records and 38 realms. The builder generates complete economic JSON and simplified map geometry as local review artifacts, with source hash recorded. The separate standalone viewer combines the JSON and geometry, permitting layer/commodity/realm filtering, province inspection, and indicative trade visualization. It is NOT a modified original editor file.

## Model
- Abundance levels 1–5 have relative weights 1, 3, 6, 12, 24. Exploitation is separate; development is an estimated ratio informed by national industrialization, adjusted by site tier. Under- or unexploited sites do not automatically produce.
- Natural-resource points are approximate anchors within valid province polygons. River-dependent crops favor nearby rivers; fishing markers favor coastline proximity. These are not surveyed mines, ports, exact field boundaries, or geological simulations. Resource/site names identify districts rather than established proper names.
- Manufacturing facilities are linked to existing atlas cities. Facility output is allocated across developed capacity, with a modest global production buffer. Inputs are tonnes per tonne of output, simplified for a 1942 game model; untracked materials (e.g. limestone, ceramic clay, power) are implicit. No circular production chains.
- Annual demand uses canon populations, approximate civilian consumption, industrial development, recipe inputs and modest military fuel/equipment demand proxies. Wheat/rice consumption mix reflects local agricultural patterns. It is independent of actual household wealth or price elasticity, neither modeled yet.
- Primary production is calibrated against model demand while preserving site weights and specified national shares; production is a scenario equilibrium estimate, not a measured geological output. Reserve quantities other than oil are qualitative abundance. Oil shares exactly match approved 1942 design: Mazheran 27%, Tamaruq 24%, Oravento 22%, Nurakai 8%, Talumara 6%, Navarisse 5%, Merekhet 3%, others 5%. Reserve shares: Tamaruq 35%, Mazheran 24%, Oravento 18%, Nurakai 6%, Talumara 4%, Navarisse 4%, Merekhet 3%, others 6%. Vairao supplies 9% of iron output. Tamaruq's Koruq Plateau reserves are undeveloped, while accessible Tazranuq and Tamarvik fields operate.
- All national balances use tonnes/year. Livestock means marketed animal-product equivalent, not number of animals; wine and silk are primary specialty commodities in this model. Ivory is historical stock only, not a modeled production or market commodity. Gas is local/regional; no LNG/ocean flows modeled. Uranium has no default international flows.
- Trade uses greedy nearby surplus–deficit matching based on approximate wrap-aware country distances. It does not consider tariffs, actual rail/port capacity, national relations, sanctions, estrangement, financing, or existing maritime contracts. Isandlmarke transfers are flagged as needing land transit. Links are indicative only and must not be interpreted as shipping lanes or through-land ship movements.
- Quantities are intentionally approximate; no game balance, merchant fleet size, exact economic currency or historical contract is fixed yet.

## Next implementation stage (not yet authorized/implemented)
1. Review strategic geology and resource quantities and confirm map marker positioning, particularly on small islands and split provinces.
2. Establish actual port capacity, railway and river freight, refining/storage infrastructure, and ocean routing using the wrapping map.
3. Add supplier contracts, tariffs, insurance, warehousing, inventory buffers, financing, ownership, variable price responses, merchant fleet classes and freight cost.
4. Integrate production and consumption into the original game loop only after the player approves gameplay development.

Validation: 214 province records accounted for (209 with polygons), 38 realm profiles, 605 resource locations verified inside their province, 345 city-linked industry entries, 2,014 balances and 1,773 trade allocations. Duplicate province/commodity locations rejected, national shares checked, trade allocations bounded by net output/deficit. Original game tests not run; no game code touched.
