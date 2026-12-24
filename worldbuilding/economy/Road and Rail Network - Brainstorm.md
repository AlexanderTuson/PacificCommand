# Pacific Command road and rail network: planning toolkit (brainstorm)

Status: brainstorm only. Nothing here is implemented yet.

The core idea is to stop thinking about roads one at a time. A realistic network comes from three things working together:

1. **A cost surface** that says how hard it is to build and travel through every cell of the map.
2. **A set of places that need connecting**, each with an importance score.
3. **A network-building process** that routes the most important links first and makes later links reuse earlier ones, so trunks, junctions and corridors emerge on their own.

Mountains, coasts, rivers, and passes are handled by the cost surface. Cities, resources, and strategy are handled by the importance scores. The interconnected look comes from the build order and corridor reuse.

---

## 1. What the Atlas already gives us

| Data | Where it lives | Use for roads |
|---|---|---|
| Elevation, rain, temperature, land mask, biome | Terrain engine, already sampled by `atlas_resource_terrain.py` (~15 km cells) | Slope, altitude, relief, swamp, desert, forest costs |
| Coast distance, river distance, height above river, local relief | Not kept in the repository; to be worked out again | Coastal and valley corridors, flood-risk penalties |
| 89 rivers with width and basin | `features` of type River | Valley following, bridge and ford placement |
| 256 cities | `features` of kind city | Main network nodes. Population is 0 everywhere, so importance must come from other signals |
| 195 province seats, 214 provinces, 38 nations | `provinces`, `nations`, `pieces` | Administrative hierarchy, borders, who builds what |
| 345 industries, 142 extraction sites, 799 economic regions | `economy` | Resource nodes and freight demand |
| Trade flows marked "transport unmodeled" | `economy.trade_flows` | Demand between nations, and a future consumer of transport costs |
| Nation development index, army, trade anchor | `economy.nations` | Network density, military roads, main ports |
| Line features: Road, Highway, Railway, Bridge, Tunnel, Canal, Sea lane | Atlas renderer and validator | The output format already exists and draws correctly |
| `planRoute` A* route snapper | Atlas HTML | A starting cost function: slope plus a high-altitude penalty |

The existing in-app `planRoute` already avoids water and penalizes climbing. The toolkit is a much richer version of the same idea, run in Python across the whole map at once.

---

## 2. The cost surface

Every land cell gets a cost per km. A route is the cheapest path across those cells. Separate surfaces for **road** and **rail** matter, because rail is far stricter about grades.

### 2.1 Terrain factors

| Factor | Road behavior | Rail behavior | How to compute |
|---|---|---|---|
| **Slope** between cells | Cost rises smoothly with grade. Very steep is expensive but possible | Hard ceiling near 2 to 3 percent sustained grade. Above it, impassable or tunnel-only | Elevation difference divided by cell distance, checked on each step |
| **Absolute altitude** | Mild penalty above ~1,500 m, strong above ~3,000 m. Snow, thin air, short seasons | Stronger. Few 1942 lines above ~3,500 m | Elevation directly, scaled by latitude and temperature |
| **Local relief** (ruggedness) | Penalty, since rugged land means switchbacks and cuttings | Strong penalty | Max minus min elevation in a small window. Already computed |
| **Ocean and lakes** | Impassable, except at designed crossings | Impassable, except train ferries | Land mask |
| **River crossing** | One-off cost on entering a river cell, scaled by river width. Wide lower rivers cost much more | Same, but higher | Rasterize rivers with width. Charge the cost per crossing, not per cell along the river |
| **Floodplain and delta** | Moderate penalty for flooding, unless on raised ground near the river edge | Moderate | Biome plus height above river |
| **Swamp, rainforest, monsoon forest** | High penalty | High penalty | Biome |
| **Sand desert** | Moderate. Rocky desert is cheaper | Moderate | Biome, with an oasis bonus near water |
| **Tundra, taiga** | Moderate. Permafrost and short building season | High | Biome plus temperature |
| **Grassland, steppe, fertile plains** | Cheapest | Cheapest | Biome |

### 2.2 Corridor bonuses (the "follow rivers, follow coasts" rules)

These are discounts, not rules, so roads follow rivers and coasts when it helps and leave them when it doesn't.

- **River valley corridor.** Discount cells that sit just above a river, within a few cells of it, and not on the floodplain itself. This produces the classic road along a valley terrace, then a crossing at a good spot.
- **Coastal shelf corridor.** Discount flat land within a small band of the coast. Add a penalty right on the shoreline, so roads run slightly inland rather than on the beach.
- **Cliff coast exception.** Where the coastal band is steep, drop the bonus so roads go inland around headlands.
- **Rail loves valleys even more.** Give rail a stronger river-terrace bonus, since valley floors are the only way to keep grades low.

### 2.3 Passes and saddles

Passes should be found, not hand-placed.

- **Detect saddle points.** A pass is a cell that is a local maximum along one axis and a local minimum across it. Equivalently, the lowest point on the ridge between two basins. A watershed or "lowest crossing between neighboring basins" analysis finds them.
- **Rank passes** by height, approach steepness, and how much land they connect.
- **Make passes magnets.** Give pass cells a small discount, and let the pathfinder find them naturally. The steep penalty everywhere else on the ridge does most of the work.
- **Named passes.** Each detected pass can become a landmark or label, which helps the map feel real.
- **Rail tunnels.** For rail, allow a "tunnel edge" through the top of a high pass at a large fixed cost. Use it only for high-importance links.

### 2.4 Human and political factors

- **Borders.** Add a crossing cost at national borders. Make it higher or prohibitive between hostile pairs.
- **Existing network discount.** Once a road exists, its cells become cheaper for later routes. This is the single most important trick for realism (see section 4).
- **Settlement attraction.** A small discount near cities, so roads pass through towns instead of skirting them.
- **Resource footprints.** Avoid cutting through mines and dense plantations, but connect to their edges.

### 2.5 Road versus rail cost profiles

| Aspect | Road | Rail |
|---|---|---|
| Slope tolerance | Steep with a cost | Strict ceiling |
| Curvature | Doesn't matter | Penalize sharp turns, by tracking heading in the search state |
| River crossings | Fords and ferries on small rivers are fine | Every crossing is a bridge |
| Tunnels | Rare | Allowed on high-value links |
| Who builds | Everywhere, density from population and development | Concentrated: ports, coal, iron, capitals, industrial belts |

---

## 3. Places to connect and how important they are

### 3.1 Node types

- **Cities.** All 256.
- **Capitals and province seats.** Seats are already known. The capital can come from the nation's trade anchor or a manual flag.
- **Ports.** Coastal cities, ranked by trade flow tonnage and nearness to sea lanes.
- **Extraction sites.** Mines, oil fields. Coal, iron, oil, copper, and tungsten matter most in 1942.
- **Industrial cities.** Cities holding industries, weighted by output and by bulk inputs, like coal for steel and cement.
- **Agricultural regions.** The district centroid, or the nearest town to it, as a collection point.
- **Border crossings.** Chosen where two nations' best routes meet the border.
- **Passes and river crossings.** Act as waypoints once detected.
- **Military points.** Garrison cities and contested borders, driven by the nation's army size.

### 3.2 Importance score

Population is zero for every city, so importance needs a proxy:

```
importance = capital bonus
           + province seat bonus
           + sum of industry output in the city
           + sum of nearby extraction tonnage, decaying with distance
           + port trade tonnage
           + nation development index multiplier
```

A useful side effect: this score could also be used to back-fill city populations later.

### 3.3 Which pairs deserve a link

- **Gravity model.** Demand between two places equals importance A times importance B, divided by travel cost raised to a power. Classic and easy to tune.
- **Freight pairs.** Every industry's inputs need a path from the source of that commodity. Coal mine to steel works. Iron mine to port. These pairs come straight from the economy data.
- **Administrative tree.** Every seat links to its national capital. Every city links to its province seat.
- **Trade flows.** International flows need a route to a port or a border crossing.
- **Strategic links.** Capital to each border region, and to every major port. Prioritized higher for nations with big armies.

---

## 4. Building the network

Routing every pair independently gives a spaghetti of parallel roads. The goal is shared corridors with real junctions.

### 4.1 Recommended pipeline

1. **Compute the cost-distance between nearby nodes.** Use multi-source Dijkstra on the cost surface. Only neighbors within a reasonable radius are needed.
2. **Guarantee connectivity with a backbone.** Build a minimum spanning tree over cost-distances within each landmass and nation. Every city becomes reachable.
3. **Route the backbone in importance order.** Start with capital to capital and capital to major port, then seats, then the rest.
4. **Reuse corridors.** After each route, discount the cells it used. Later routes snap onto existing roads when that's cheaper. Trunks form and branches split off at natural junctions.
5. **Add redundancy where it's worth it.** For each candidate pair, compare the network travel cost to a direct new road. If the detour ratio exceeds a threshold, like 1.4, and demand is high, build the shortcut.
6. **Assign a class to each segment.** Count how much demand flows across it. High flow becomes Highway, then Road, then track.
7. **Plan rail separately**, with the rail cost surface. Run it after roads, so rail can share proven corridors with a smaller discount.

### 4.2 Useful graph ideas

- **Relative neighborhood graph or Gabriel graph.** A good candidate set of "natural" neighbor links that avoids long, redundant edges.
- **Steiner points.** Junctions that are not cities. These appear on their own from corridor reuse. They can be promoted to small crossroads towns.
- **Edge betweenness.** Measures how many shortest paths use a segment. A good way to rank roads into classes.
- **Islands.** Cities on islands with no land link get a ferry or sea lane to the nearest port instead of a road.

### 4.3 Era and time frames

The Atlas supports multiple frames by year, so the network could grow over time:

- **Pre-1850.** Old roads along rivers and coasts, pilgrim and caravan routes, mountain passes.
- **1850 to 1914.** Railway boom in high-development nations. Colonial lines run port to mine, not as networks.
- **1914 to 1942.** Motor roads, strategic military roads, rail electrification in some places.

Each frame keeps the earlier network and adds the next era's links.

---

## 5. Rail-specific realism

- **Grade limit first.** Strictly enforce it. This alone makes rail hug valleys and coasts.
- **Turn radius.** Track heading in the search state, and penalize sharp direction changes.
- **Break of gauge.** Different nations may use different gauges. Cross-border lines then need transfer stations, which is a fun strategic detail.
- **Development drives density.** High-development nations get dense meshes. Low-development nations get a few trunk lines or port-to-resource spurs.
- **Mineral lines.** A dedicated spur from each major coal, iron, and oil site to the nearest industry or port.
- **Strategic railways.** Capital to frontier lines for militarized nations, even through difficult terrain.
- **Terminals.** Railheads stop at ports, and the gap to the next landmass becomes a train ferry or sea lane.

---

## 6. Geometry clean-up

- **Smooth** the raw grid path, since 8-direction moves look jagged.
- **Simplify** with Douglas–Peucker, keeping points at bends and crossings.
- **Snap** endpoints exactly onto city points.
- **Merge** nearly parallel segments into one shared line.
- **Generate Bridge and Tunnel features** where a route crosses a river or uses a tunnel edge. The Atlas already draws both types.
- **Name roads.** For example, by the two end cities, or by river valley and pass names.

---

## 7. Audit, in the same style as the resource audit

A generated network should come with a report, like the existing resource distribution audit:

- **Zero segments in water**, except Bridges and ferries.
- **Grade and altitude checks.** No road over the maximum altitude without a pass. No rail over the maximum grade without a tunnel.
- **Connectivity.** Percent of cities connected by road and by rail, and a list of isolated places with reasons.
- **Detour ratios.** Network distance against straight distance for important pairs. Flag anything over ~2.
- **Resource access.** Every operating extraction site within a set distance of a road, and major ones on rail.
- **Network km per nation**, compared with development index.
- **Border crossings** per nation pair.
- **Rendered previews** of test regions, like the pilot provinces used for resources.

---

## 8. Feeding back into the economy

The trade flows are currently marked "transport unmodeled." Once a network exists:

- **Transport cost per tonne-km** by mode: road, rail, river, sea.
- **Re-run supply allocation** with real costs, so the closest supplier by network wins, not the closest by straight line.
- **Strategic chokepoints.** Bridges, passes, and junctions with high betweenness become natural military targets.

---

## 9. Suggested script layout

Following the pattern of the resource scripts:

| Script | Job |
|---|---|
| `transport_terrain.py` | Sample terrain once with the existing sampler, then build road and rail cost surfaces, passes, and river crossings |
| `transport_nodes.py` | Build the node list and importance scores from cities, seats, industries, extraction, ports |
| `transport_demand.py` | Gravity, freight, administrative, and strategic pairs |
| `plan_network.py` | Backbone, corridor reuse, redundancy, classes. Writes Atlas line features |
| `network_audit.py` | Checks and statistics, written to a JSON audit and a short review note |
| `embed_project` in `atlas_resource_terrain.py` | Existing; embeds the new save into the HTML |

Start with two or three pilot regions, check them visually in the Atlas, tune the weights, then run the whole map.

---

## 10. Questions to settle before building

1. **Scope.** Roads only first, or roads and rail together?
2. **Era.** A single 1942 snapshot, or growth over several Atlas frames?
3. **Density.** Every city connected, or only important ones, with minor towns left to tracks?
4. **Borders.** Which nation pairs are hostile enough to block or limit crossings?
5. **Gauges.** Should break of gauge exist, and if so, which nations share a gauge?
6. **Capitals.** Is there an authoritative capital per nation, or should it be inferred?
7. **Pilot regions.** Which regions do you know well enough to judge the result by eye?
8. **Manual overrides.** Should hand-drawn roads in the Atlas be kept and treated as fixed?
