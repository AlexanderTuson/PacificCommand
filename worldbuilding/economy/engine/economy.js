// Extends the Atlas application with a frame-level, read-only economic atlas.
const economyLayers = [
  ['all', 'All production'],
  ['Strategic', 'Strategic resources'],
  ['Agriculture', 'Agriculture'],
  ['Luxury', 'Luxury resources'],
  ['marine', 'Fishing and pearl grounds'],
  ['industry', 'Industry and shipyards'],
  ['extraction', 'Extraction sites'],
  ['trade', 'Trade balances'],
];
const economyColors = {
  Strategic: '#e5bb69',
  Agriculture: '#a4d694',
  Luxury: '#e1a3d9',
  Manufactured: '#92d2f4',
  Infrastructure: '#92d2f4',
};
const landUseColors = {
  rice: '#63d8be',
  wheat: '#f0c276',
  fruit: '#edacaa',
  livestock: '#c4d19a',
  wool: '#c4d19a',
  field: '#a4d694',
  fish: '#70c7e8',
  pearls: '#dfa8e5',
};
const economyState = {
  layer: '',
  commodity: '',
  realm: '',
  river: '',
  includeUndeveloped: true,
  selection: null,
};
const economyIndexes = new WeakMap();
const economyNumber = new Intl.NumberFormat('en', {maximumFractionDigits: 1});
const economyCompact = new Intl.NumberFormat('en', {notation: 'compact', maximumFractionDigits: 2});
const economyAmount = (n) => Number.isFinite(n) ? economyCompact.format(n) + ' t/year' : '—';
const economyValue = (n) => Number.isFinite(n) ? economyNumber.format(n) : '—';

function validateEconomy(data) {
  const message = 'Invalid economic atlas data.';
  assert(data?.version === 1 && Number.isInteger(data.year), message);
  const {catalog, nations, sites, industries, extraction_sites, balances, trade_flows} = data;
  assert(catalog && typeof catalog === 'object' && !Array.isArray(catalog), message);
  assert(Object.entries(catalog).every(([id, entry]) =>
    idOK(id) && typeof entry?.name === 'string' && Object.hasOwn(economyColors, entry.category)), message);
  const commodity = (id) => Object.hasOwn(catalog, id);
  assert([nations, sites, industries, extraction_sites, balances, trade_flows,
    data.unplaced_candidates, data.unplaced_review].every(Array.isArray), message);
  const nationIds = new Set();
  for (const row of nations) {
    assert(idOK(row?.id) && !nationIds.has(row.id) && validPoint(row.trade_anchor), message);
    nationIds.add(row.id);
  }
  const locationIds = new Set();
  for (const rows of [sites, industries, extraction_sites]) {
    for (const row of rows) {
      assert(idOK(row?.id) && !locationIds.has(row.id) && commodity(row.commodity) &&
        nationIds.has(row.realm_id) && idOK(row.province_id) && validPoint([row.x, row.y]), message);
      if (row.products_tonnes_year)
        assert(Object.entries(row.products_tonnes_year).every(([id, amount]) =>
          commodity(id) && Number.isFinite(amount) && amount >= 0), message);
      locationIds.add(row.id);
    }
  }
  const regionIds = new Set(sites.map((row) => row.id));
  for (const row of sites)
    assert(Array.isArray(row.rings) &&
      (row.geometry_type === 'point' ? row.rings.length === 0 : row.rings.length > 0) &&
      row.rings.every((ring) => Array.isArray(ring) && ring.length >= 3 && ring.every(validPoint)), message);
  for (const row of extraction_sites) assert(regionIds.has(row.region_id), message);
  for (const row of industries)
    assert(row.inputs_tonnes_year && Object.entries(row.inputs_tonnes_year).every(([id, n]) =>
      commodity(id) && Number.isFinite(n) && n >= 0), message);
  assert(balances.every((row) => commodity(row.commodity) && nationIds.has(row.realm_id) &&
    Number.isFinite(row.surplus_tonnes_year)), message);
  assert(trade_flows.every((row) => commodity(row.commodity) && nationIds.has(row.exporter_id) &&
    nationIds.has(row.importer_id) && Number.isFinite(row.tonnes_year) && row.tonnes_year > 0), message);
}

function economyIndex(data) {
  let index = economyIndexes.get(data);
  if (index) return index;
  const regions = new Map(data.sites.map((row) => [row.id, row]));
  const locations = new Map();
  for (const [kind, rows] of [
    ['region', data.sites], ['industry', data.industries], ['extraction', data.extraction_sites],
  ]) {
    for (const row of rows) {
      const path = row.rings?.length ? new Path2D() : null;
      if (path) for (const ring of row.rings) {
        path.moveTo(...ring[0]);
        for (const point of ring.slice(1)) path.lineTo(...point);
        path.closePath();
      }
      locations.set(row.id, {
        ...row,
        kind,
        point: [row.x, row.y],
        path,
        box: path ? bounds(row.rings.flat()) : null,
        name: row.site_name || regions.get(row.region_id)?.site_name ||
          data.catalog[row.commodity].name,
        color: data.revision && row.region_class === 'agriculture'
          ? landUseColors[row.commodity] || landUseColors.field
          : data.revision && row.region_class === 'marine'
            ? landUseColors[row.commodity]
            : economyColors[data.catalog[row.commodity].category],
      });
    }
  }
  index = {locations, nations: new Map(data.nations.map((row) => [row.id, row]))};
  economyIndexes.set(data, index);
  return index;
}

function economyFilters(data) {
  const index = economyIndex(data);
  const commodity = Object.hasOwn(data.catalog, economyState.commodity) ? economyState.commodity : '';
  const realm = index.nations.has(economyState.realm) ? economyState.realm : '';
  const hasTradeRoutes = data.market && typeof tradeRoutesPanel === 'function';
  const layer = economyState.layer && (economyState.layer !== 'marketRoutes' || hasTradeRoutes) ?
    economyState.layer : hasTradeRoutes ? 'marketRoutes' : data.revision ? 'Agriculture' : 'Strategic';
  const river = ['all', 'Agriculture', 'Strategic', 'Luxury'].includes(layer) ? economyState.river : '';
  return {layer, commodity, realm, river, index};
}

function economicLocations(data, filters) {
  const {layer, commodity, realm, river, index} = filters;
  return [...index.locations.values()].filter((row) => {
    const products = Object.keys(row.products_tonnes_year || {});
    const categories = [row.commodity, ...products].map((id) => data.catalog[id].category);
    if (commodity && row.commodity !== commodity && !products.includes(commodity)) return false;
    if (realm && row.realm_id !== realm || river && row.terrain_evidence?.river !== river) return false;
    if (!economyState.includeUndeveloped && row.status === 'undeveloped') return false;
    if (layer === 'all') return row.kind !== 'extraction';
    if (layer === 'industry' || layer === 'extraction') return row.kind === layer;
    if (layer === 'marine') return row.kind === 'region' && row.region_class === 'marine';
    return row.kind === 'region' && categories.includes(layer) &&
      !(data.revision && layer === 'Agriculture' && row.region_class === 'marine');
  });
}

const economyMarketBalances = new WeakMap();

function simulatedEconomyBalances(market, commodity) {
  if (!economyMarketBalances.has(market)) economyMarketBalances.set(market, new Map());
  const cache = economyMarketBalances.get(market);
  if (cache.has(commodity)) return cache.get(commodity);
  const balances = Object.keys(market.profiles).map((realm_id) => {
    const row = {realm_id, commodity, production_tonnes_year: 0, total_demand_tonnes_year: 0,
      industrial_input_demand_tonnes_year: 0, indicative_imports_tonnes_year: 0,
      indicative_exports_tonnes_year: 0, unserved_tonnes_year: 0};
    for (const month of market.months) {
      const value = month.goods[realm_id][commodity];
      row.production_tonnes_year += value.produced;
      row.total_demand_tonnes_year += value.needs.reduce((a, n) => a + n, 0) + value.input;
      row.industrial_input_demand_tonnes_year += value.input;
      row.indicative_imports_tonnes_year += value.arrived;
      row.indicative_exports_tonnes_year += value.departed;
      row.unserved_tonnes_year += value.final_shortage;
    }
    row.surplus_tonnes_year = row.production_tonnes_year - row.total_demand_tonnes_year;
    return row;
  });
  const pairs = new Map();
  for (const shipment of market.shipments) {
    if (shipment.commodity !== commodity || shipment.departure_month <= 0) continue;
    const key = shipment.from + '/' + shipment.to;
    if (!pairs.has(key)) pairs.set(key, {commodity, exporter_id: shipment.from, importer_id: shipment.to, tonnes_year: 0});
    pairs.get(key).tonnes_year += shipment.tonnes;
  }
  const result = {balances, flows: [...pairs.values()]};
  cache.set(commodity, result);
  return result;
}

function economyTrade(data, {commodity, realm, index}) {
  if (!commodity) return {balances: [], flows: []};
  const market = data.market && activeTradeMarket(data);
  const simulated = market?.scenario_config?.balance_rules && market.months[0].goods[Object.keys(market.profiles)[0]][commodity];
  const ledger = simulated ? simulatedEconomyBalances(market, commodity) : {balances: data.balances, flows: data.trade_flows};
  return {
    balances: ledger.balances
      .filter((row) => row.commodity === commodity && (!realm || row.realm_id === realm))
      .sort((a, b) => b.production_tonnes_year - a.production_tonnes_year)
      .map((row) => ({...row, point: index.nations.get(row.realm_id).trade_anchor})),
    flows: ledger.flows.filter((row) =>
      row.commodity === commodity && (!realm || row.importer_id === realm || row.exporter_id === realm))
      .sort((a, b) => b.tonnes_year - a.tonnes_year).slice(0, 35),
  };
}

function economyMarkerSize(row) {
  return 2 + (row.abundance ?? row.capacity_tier ?? 1) * .55;
}

function drawEconomy(c, data) {
  if (!data) return;
  const filters = economyFilters(data);
  if (filters.layer === 'marketRoutes' && data.market) return drawTradeRoutes(c, activeTradeMarket(data));
  const selection = economyState.selection;
  if (filters.layer === 'trade') {
    const {balances, flows} = economyTrade(data, filters);
    c.save();
    for (const row of flows) {
      trace(c, [row.exporter_id, row.importer_id].map((id) =>
        toScreen(filters.index.nations.get(id).trade_anchor)));
      stroke(c, '#ffe19abf', 1 + 3 * Math.sqrt(row.tonnes_year / flows[0].tonnes_year), [5, 4]);
    }
    for (const row of balances)
      dot(c, toScreen(row.point), selection?.balance === row.realm_id ? 7 : 5,
        row.surplus_tonnes_year >= 0 ? '#91dba7' : '#f0a093', '#172b37', 1.3);
    c.restore();
    return;
  }

  const rows = economicLocations(data, filters);
  const viewBox = [...toMap([0, 0]), ...toMap([cw, ch])];
  c.save();
  c.translate(...toScreen([0, 0]));
  c.scale(scale, scale);
  for (const row of rows) {
    if (!row.path || !overlap(row.box, viewBox)) continue;
    const chosen = selection?.location === row.id;
    c.fillStyle = row.color;
    c.globalAlpha = chosen ? .75 : filters.layer === 'all' ? .35 : .58;
    c.fill(row.path, 'evenodd');
    c.globalAlpha = chosen ? 1 : .78;
    c.strokeStyle = chosen ? '#fff2c5' : row.color;
    c.lineWidth = (chosen ? 2 : .7) / scale;
    c.stroke(row.path);
  }
  c.restore();
  c.save();
  for (const row of rows) {
    const [x, y] = toScreen(row.point);
    if (x < -12 || y < -12 || x > cw + 12 || y > ch + 12) continue;
    const size = economyMarkerSize(row);
    if (selection?.location === row.id) dot(c, [x, y], size + 3, null, '#fff2c5', 2);
    if (row.kind === 'industry') {
      c.fillStyle = row.color;
      c.fillRect(x - size, y - size, size * 2, size * 2);
      c.strokeStyle = '#172b37';
      c.lineWidth = 1;
      c.strokeRect(x - size, y - size, size * 2, size * 2);
    } else {
      const open = row.status === 'undeveloped';
      dot(c, [x, y], size, open ? null : row.color, open ? row.color : '#172b37', open ? 1.6 : 1);
    }
  }
  c.restore();
}

function inspectEconomy(point) {
  const data = world.economy;
  if (!data) return false;
  const filters = economyFilters(data);
  if (filters.layer === 'marketRoutes' && data.market) return inspectTradeRoutes(point, activeTradeMarket(data));
  const closest = (rows, radius) => {
    let hit, best = Infinity;
    for (const row of rows) {
      const distance = dist(point, row.point) * scale;
      if (distance <= radius(row) && distance < best) {
        hit = row;
        best = distance;
      }
    }
    return hit;
  };
  const land = atLand(point);
  if (filters.layer === 'trade') {
    const {balances} = economyTrade(data, filters);
    const hit = closest(balances, () => 10) || balances.find((row) => row.realm_id === land?.owner);
    economyState.selection = hit ? {balance: hit.realm_id} : null;
  } else {
    const rows = economicLocations(data, filters);
    const hit = closest(rows, (row) => economyMarkerSize(row) + 3) ||
      rows.find((row) => row.path && inBox(point, row.box) &&
        row.rings.reduce((insideRegion, ring) => insideRegion !== inside(point, ring), false));
    economyState.selection = hit ? {location: hit.id} : land?.prov ? {province: land.prov} : null;
  }
  ui.scrollTop = true;
  renderUI();
  return true;
}

function economyRealmName(index, id) {
  return nation(id)?.name || index.nations.get(id)?.name || id;
}

function economyDetails(data, row, index) {
  const region = index.locations.get(row.region_id) || row;
  const place = (row.city_id ? feature(row.city_id)?.name : '') || row.city ||
    province(row.province_id)?.name || region.province;
  const output = row.commodity === 'shipyard'
    ? ['Dockwork capacity', economyValue(row.capacity_index)]
    : ['Annual output', economyAmount(row.production_tonnes_year ?? row.output_tonnes_year)];
  const metrics = [
    output,
    ['Abundance or capacity tier', economyValue(region.abundance ?? row.capacity_tier)],
    ['Development', Number.isFinite(region.development) ? economyValue(region.development * 100) + '%' : '—'],
  ];
  if (row.status) metrics.push(['Status', row.status]);
  if (region.area_km2 != null)
    metrics.push(['Region area', economyValue(region.area_km2) + ' km²']);
  if (region.terrain_evidence) {
    const {river, river_reach, biome, annual_temperature_c, rain_mm, elevation_m} = region.terrain_evidence;
    if (river) metrics.push(['River reach', river + ' · ' + river_reach]);
    metrics.push(['Dominant biome', biome],
      ['Mean temperature', economyValue(annual_temperature_c) + ' °C'],
      ['Annual rainfall', economyValue(rain_mm) + ' mm'],
      ['Typical elevation', economyValue(elevation_m) + ' m']);
  } else if (region.marine_evidence) {
    metrics.push(['Typical water depth', economyValue(region.marine_evidence.median_depth_m) + ' m'],
      ['Modeled landing', region.landing],
      ['Distance to landing', economyValue(region.marine_evidence.landing_distance_km) + ' km']);
  } else if (region.area_km2 != null && !data.revision) {
    metrics.push(['Biome estimate', region.dominant_biome_proxy || '—'],
      ['Elevation estimate', Number.isFinite(region.estimated_elevation_m_proxy)
        ? economyValue(region.estimated_elevation_m_proxy) + ' m' : 'Coastal water'],
      ['Warmth / moisture', economyValue(region.warmth_index) + ' / ' + economyValue(region.moisture_index)]);
  }
  if (region.production_basis?.worked_hectares != null)
    metrics.push(['Worked area', economyValue(region.production_basis.worked_hectares) + ' ha'],
      ['Yield per harvest', economyValue(region.production_basis.yield_tonnes_per_ha) + ' t/ha']);
  if (row.capacity_used != null)
    metrics.push(['Capacity used', economyValue(row.capacity_used * 100) + '%'],
      ['Capacity at full supply', economyAmount(row.potential_output_tonnes_year)]);
  if (row.industry_specialty) metrics.push(['Works', row.industry_specialty]);
  if (region.world_reserve_share_pct != null)
    metrics.push(['Share of world oil reserves', economyValue(region.world_reserve_share_pct) + '%']);
  const inputs = Object.entries(row.inputs_tonnes_year || {});
  const outputs = Object.entries(region.products_tonnes_year || {}).filter(([id]) => id !== region.commodity);
  return block(
    sub(row.name),
    hint(esc([place, economyRealmName(index, row.realm_id)].filter(Boolean).join(' · '))),
    ...metrics.map(([label, value]) => statLine(label, value)),
    region.placement_reason ? hint(esc(region.placement_reason)) : '',
    region.terrain_evidence?.water_management ? hint(esc(region.terrain_evidence.water_management)) : '',
    region.local_crop_mix ? hint(esc(region.local_crop_mix)) : '',
    region.production_basis?.method ? hint(esc(region.production_basis.method)) : '',
    outputs.length ? sub(region.status === 'undeveloped' ? 'Other prospects' : 'Other products') : '',
    ...outputs.map(([id, amount]) => statLine(data.catalog[id].name, economyAmount(amount))),
    row.limited_by?.length ? hint('Input shortages · ' +
      esc(row.limited_by.map((id) => data.catalog[id].name).join(', '))) : '',
    region.area_limit_warning ? hint('Suitable area fell below the original target. The output estimate still uses the original assumptions.') : '',
    inputs.length ? sub('Industrial inputs') : '',
    ...inputs.map(([id, value]) => statLine(data.catalog[id].name, economyAmount(value))),
    btn('economyZoom', 'locate-fixed', 'Zoom to location', 'btn', '', row.id),
  );
}

function economyBalanceDetails(data, row, index) {
  const balanced = data.market && activeTradeMarket(data)?.scenario_config?.balance_rules && row.commodity !== 'shipyard';
  return block(
    sub(economyRealmName(index, row.realm_id) + ' · ' + data.catalog[row.commodity].name),
    ...[
      ['Production', row.production_tonnes_year],
      ['Domestic demand', row.total_demand_tonnes_year],
      [balanced ? 'Industrial inputs used' : 'Industrial inputs', row.industrial_input_demand_tonnes_year],
      ['Surplus or deficit', row.surplus_tonnes_year],
      [balanced ? 'Imports received' : 'Modeled imports', row.indicative_imports_tonnes_year],
      [balanced ? 'Exports dispatched' : 'Modeled exports', row.indicative_exports_tonnes_year],
      [balanced ? 'Final demand unserved' : 'Unserved demand', row.unserved_tonnes_year],
    ].map(([label, value]) => statLine(label, economyAmount(value))),
  );
}

function economyPanel() {
  const data = world.economy;
  if (!data) return head('Atlas', 'Economy') + block(hint('This map year has no economic atlas.'));
  const filters = economyFilters(data);
  const {layer, commodity, realm, river, index} = filters;
  if (layer === 'marketRoutes' && data.market) return tradeRoutesPanel(data);
  const selection = economyState.selection;
  const values = (entries) => entries.sort((a, b) => a[1].localeCompare(b[1]));
  const controlFor = (name, label, options, value) =>
    select(name, label, options, value, 'data-economy-filter="' + name + '"');
  let legend = [
    ['Strategic', 'Strategic'], ['Agriculture', 'Agriculture'],
    ['Luxury', 'Luxury'], ['Manufactured', 'Industry'],
  ].map(([id, label]) => [economyColors[id], label]);
  if (data.revision && layer === 'Agriculture')
    legend = [['rice', 'Rice'], ['wheat', 'Wheat'], ['fruit', 'Orchards'],
      ['livestock', 'Grazing'], ['field', 'Other cultivated land']]
      .map(([id, label]) => [landUseColors[id], label]);
  if (data.revision && layer === 'marine')
    legend = [[landUseColors.fish, 'Fishing grounds'], [landUseColors.pearls, 'Pearl beds']];
  const riverNames = [...new Set(world.features.filter((row) => row.type === 'River').map((row) => row.name))];
  const riverControl = data.revision && riverNames.length &&
    ['all', 'Agriculture', 'Strategic', 'Luxury'].includes(layer)
    ? controlFor('river', 'River', [['', 'All rivers'], ...values(riverNames.map((name) => [name, name]))], river) +
      (river ? btn('economyRiverZoom', 'locate-fixed', 'Zoom to river', 'btn', '', river) : '')
    : '';
  let content = head('Atlas · ' + data.year, 'Economy') + block(
    controlFor('layer', 'Layer', data.market && typeof tradeRoutesPanel === 'function' ? tradeLayers : economyLayers, layer),
    controlFor('commodity', 'Commodity', [['', 'All commodities'],
      ...values(Object.entries(data.catalog).map(([id, entry]) => [id, entry.name]))], commodity),
    controlFor('realm', 'Realm', [['', 'All realms'],
      ...values([...index.nations.keys()].map((id) => [id, economyRealmName(index, id)]))], realm),
    riverControl,
    layer === 'trade' ? '' : '<label class="row"><input type="checkbox" data-economy-filter="includeUndeveloped"' +
      (economyState.includeUndeveloped ? ' checked' : '') + '> Show undeveloped deposits</label>',
    hint('Estimates for the ' + data.year + ' opening scenario.'),
  );
  if (layer === 'trade') {
    const {balances, flows} = economyTrade(data, filters);
    if (!commodity) return content + block(hint('Choose a commodity to see production, demand, and trade links.'));
    const chosen = balances.find((row) => row.realm_id === selection?.balance);
    if (chosen) content += economyBalanceDetails(data, chosen, index);
    return content + block(
      sub('Production and demand'),
      statLine('Total production', economyAmount(balances.reduce((n, row) => n + row.production_tonnes_year, 0))),
      statLine('Total demand', economyAmount(balances.reduce((n, row) => n + row.total_demand_tonnes_year, 0))),
      ...balances.map((row) => item('economyBalance', row.realm_id,
        swatch(row.surplus_tonnes_year >= 0 ? '#91dba7' : '#f0a093'),
        economyRealmName(index, row.realm_id), 'Surplus or deficit',
        economyAmount(row.surplus_tonnes_year), chosen === row)),
      !balances.length ? hint('No balances for this selection.') : '',
    ) + block(
      sub('Modeled trade links'),
      hint('Dashed lines connect trading realms. Use Trade routes to see the paths that shipments take.'),
      ...flows.map((row) => statLine(economyRealmName(index, row.exporter_id) + ' → ' +
        economyRealmName(index, row.importer_id), economyAmount(row.tonnes_year))),
      !flows.length ? hint('No modeled links for this selection.') : '',
    );
  }

  const rows = economicLocations(data, filters);
  const chosen = rows.find((row) => row.id === selection?.location);
  const provinceId = selection?.province || chosen?.province_id;
  const places = provinceId ? rows.filter((row) => row.province_id === provinceId) : rows;
  const title = provinceId ? province(provinceId)?.name || chosen?.province || 'Selected province' : 'Locations';
  if (chosen) content += economyDetails(data, chosen, index);
  content += block(
    sub(title),
    hint(places.length + ' matching locations' + (places.length > 40 ? ' · Showing the first 40' : '')),
    hint('Select a marker, shaded resource region, or province on the map.'),
    ...places.slice(0, 40).map((row) => item('economyLocation', row.id, swatch(row.color),
      row.name, row.city || row.province || province(row.province_id)?.name, '', chosen === row)),
    !places.length ? hint('No locations for these filters.') : '',
  ) + block(
    sub('Map legend'),
    ...legend.map(([color, label]) => row(swatch(color), '<span>' + esc(label) + '</span>')),
    hint('Squares mark industry. Hollow circles mark undeveloped deposits.'),
  );
  const unplaced = [...data.unplaced_candidates, ...data.unplaced_review].filter((row) =>
    (!commodity || row.commodity === commodity) &&
    (!realm || row.realm_id === realm || row.realm === index.nations.get(realm)?.name) &&
    (!provinceId || row.province_id === provinceId) &&
    (layer === 'all' || (layer === 'marine' && ['fish', 'pearls'].includes(row.commodity)) ||
      data.catalog[row.commodity]?.category === layer));
  if (unplaced.length && !chosen && !river)
    content += block(sub('Locations needing review'),
      hint(unplaced.length + ' matching records' + (unplaced.length > 20 ? ' · Showing the first 20' : '')),
      ...unplaced.slice(0, 20).map((row) =>
        hint(esc((row.province || '') + ' · ' + data.catalog[row.commodity]?.name + ' · ' + row.reason))));
  return content;
}

topSections.push(['economy', 'pickaxe', 'Economy']);
panels.economy = economyPanel;
actions.economyLocation = (id) => {
  economyState.selection = {location: id};
  ui.scrollTop = true;
  renderUI();
};
actions.economyZoom = (id) => {
  const location = economyIndex(world.economy).locations.get(id);
  if (location) goBounds(location.box || bounds([location.point]), location.box ? 1.6 : 5);
};
actions.economyRiverZoom = (name) => {
  const points = world.features.filter((row) => row.type === 'River' && row.name === name)
    .flatMap((row) => row.pts);
  if (points.length) goBounds(bounds(points), 1.6);
};
actions.economyBalance = (id) => {
  economyState.selection = {balance: id};
  ui.scrollTop = true;
  renderUI();
};
document.addEventListener('change', (event) => {
  const input = event.target;
  const key = input.dataset?.economyFilter;
  if (!key || !Object.hasOwn(economyState, key)) return;
  economyState[key] = input.type === 'checkbox' ? input.checked : input.value;
  if (key === 'layer' && !['all', 'Agriculture', 'Strategic', 'Luxury'].includes(input.value))
    economyState.river = '';
  economyState.selection = null;
  renderUI();
  document.querySelector('[data-economy-filter="' + key + '"]')?.focus({preventScroll: true});
});
