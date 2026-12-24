const tradeLayers = [['marketRoutes', 'Trade routes'], ...economyLayers];
const campaignView = new URLSearchParams(window.location.search);
const campaignMonth = campaignView.get('month');
const campaignRealm = campaignView.get('realm');
const tradeState = {month: /^(?:[1-9]|1[0-2])$/.test(campaignMonth) ? campaignMonth : '1',
  realm: /^\d{2}[A-Z]$/.test(campaignRealm) ? campaignRealm : '', direction: '', commodity: '', mode: '', phase: 'departures',
  port: '', passage: '', tab: 'overview', selection: null, advanced: false, scenario: '0'};
const tradeCache = new WeakMap();
const tradePathCache = new WeakMap();
const tradeColors = {general: '#6adbd0', bulk: '#92afff', tanker: '#ffc06c', land: '#b5dc9a'};
const tradeModes = {general: 'General cargo', bulk: 'Dry bulk', tanker: 'Tanker', land: 'Overland'};
const tradeMonth = new Intl.DateTimeFormat('en', {month: 'long', timeZone: 'UTC'});
const tradeUnit = (n) => n > 0 && n < .001 ? economyNumber.format(n * 1_000_000) + ' g' :
  n > 0 && n < 1 ? economyNumber.format(n * 1000) + ' kg' : economyCompact.format(n || 0) + ' t';
const tradeCash = (n) => economyCompact.format(n || 0) + ' CU';
const tradePercent = (n, total) => total ? (100 * n / total).toFixed(0) + '%' : '—';
const tradeName = (r) => nation(r)?.name || r;
const cargoName = (id) => world.economy.catalog[id]?.name || id;
const tradeOrder = (items) => items.sort((a, b) => a[1].localeCompare(b[1]));
const tradeMonthLabel = (year, m) => tradeMonth.format(new Date(Date.UTC(year, m - 1, 1)));
function tradeCases(data = world.economy) {
  return [data.market, ...(data.market_cases || [])];
}

function activeTradeMarket(data = world.economy) {
  return tradeCases(data)[Number(tradeState.scenario)] || data.market;
}

function tradeIndex(market) {
  if (!tradeCache.has(market)) {
    tradeCache.set(market, {
      routes: new Map(market.routes.map((r) => [r.id, r])),
      ports: new Map(market.ports.map((p) => [p.id, p])),
      passages: new Map(market.passages.map((p) => [p.id, p])),
      active: market.months.map(({month}) => market.shipments.filter((s) => s.departure_month <= month && s.arrival_month >= month)),
      viewKey: '',
    });
  }
  return tradeCache.get(market);
}

function tradeView(market) {
  const index = tradeIndex(market);
  const {realm, direction, commodity, mode, phase, port, passage} = tradeState;
  const number = Number(tradeState.month);
  const month = market.months[number - 1];
  const key = [number, realm, direction, commodity, mode, phase, port, passage].join('|');
  if (index.viewKey === key) return index.view;
  const source = passage ? index.active[number - 1].filter((s) => s.crossings?.[passage] === number) :
    phase === 'sailing' ? index.active[number - 1].filter((s) => s.arrival_month > number) :
    phase === 'activity' ? index.active[number - 1] : month[phase].map((id) => market.shipments[id]);
  const rows = source.filter((s) => {
    const r = index.routes.get(s.route);
    if (commodity && s.commodity !== commodity || mode && r.mode !== mode) return false;
    if (port && r.from_port !== port && r.to_port !== port) return false;
    if (!realm) return true;
    const transit = s.from !== realm && s.to !== realm && r.realms.includes(realm);
    if (direction === 'imports') return s.to === realm;
    if (direction === 'exports') return s.from === realm;
    if (direction === 'transit') return transit;
    return s.from === realm || s.to === realm || transit;
  });
  const group = new Map();
  const usedPorts = new Set();
  const usedPassages = new Set();
  let total = 0;
  for (const row of rows) {
    const route = index.routes.get(row.route);
    if (!group.has(route.id)) group.set(route.id, {route, rows: [], tonnes: 0, from: row.from, to: row.to});
    const lane = group.get(route.id);
    lane.tonnes += row.tonnes;
    lane.rows.push(row);
    total += row.tonnes;
    if (route.from_port) usedPorts.add(route.from_port);
    if (route.to_port) usedPorts.add(route.to_port);
    for (const id of route.passages) usedPassages.add(id);
  }
  const lanes = [...group.values()].sort((a, b) => b.tonnes - a.tonnes);
  const limit = realm || commodity || passage || port ? 155 : 78;
  index.viewKey = key;
  index.view = {month, index, group, rows, lanes, displayed: lanes.slice(0, limit), total, usedPorts, usedPassages};
  return index.view;
}

function splitTradePath(points, width) {
  const segments = [];
  let current = [];
  for (let i = 0; i < points.length; i++) {
    const [x, y] = points[i];
    const mapX = (x % width + width) % width;
    if (i) {
      const [px, py] = points[i - 1];
      if (Math.floor(x / width) !== Math.floor(px / width)) {
        const edge = x > px ? width : 0;
        const seam = (x > px ? Math.floor(x / width) : Math.floor(px / width)) * width;
        const intercept = py + (y - py) * (seam - px) / (x - px);
        current.push([edge, intercept]);
        if (current.length > 1) segments.push(current);
        current = [[width - edge, intercept]];
      }
    }
    current.push([mapX, y]);
  }
  if (current.length > 1) segments.push(current);
  return segments;
}

function tradeSegments(route, width) {
  if (!tradePathCache.has(route)) tradePathCache.set(route, splitTradePath(route.path, width));
  return tradePathCache.get(route);
}

function traceTradePath(c, points, width, color, weight, dash = []) {
  for (const segment of splitTradePath(points, width)) {
    trace(c, segment.map(toScreen));
    stroke(c, color, weight, dash);
  }
}

function drawTradeRoutes(c, market) {
  const view = tradeView(market);
  const s = tradeState.selection;
  const focus = s?.kind === 'route' ? view.group.get(s.id) : null;
  const lanes = [...view.displayed].reverse();
  c.save();
  c.lineCap = 'round';
  c.lineJoin = 'round';
  for (const zone of market.rules?.zones || []) {
    const month = Number(tradeState.month);
    if (month < (zone.first_month || 1) || month > (zone.last_month || 12)) continue;
    const outline = [zone.points[0]];
    for (const [x, y] of [...zone.points.slice(1), zone.points[0]]) {
      const previous = outline.at(-1)[0];
      const w = market.width;
      outline.push([previous + ((x - previous + 1.5 * w) % w) - w / 2, y]);
    }
    traceTradePath(c, outline, market.width, '#ff958c', 2.2, [5, 4]);
  }
  for (const lane of lanes) {
    const route = lane.route;
    const weight = .75 + 3.5 * Math.sqrt(lane.tonnes / view.displayed[0].tonnes);
    c.globalAlpha = focus ? .3 : .63;
    traceTradePath(c, route.path, market.width, tradeColors[route.mode], weight, route.mode === 'land' ? [3, 4] : []);
  }
  if (focus) {
    const r = focus.route;
    c.globalAlpha = 1;
    traceTradePath(c, r.path, market.width, '#14212c', 7);
    traceTradePath(c, r.path, market.width, tradeColors[r.mode], 3.6, r.mode === 'land' ? [4, 4] : []);
    const jobs = [...focus.rows].sort((a, b) => b.tonnes - a.tonnes);
    const legs = new Set(jobs.slice(0, 5).flatMap((row) => [row.origin, row.destination]).filter(Boolean));
    for (const id of legs) traceTradePath(c, market.feeders[id].path, market.width, '#fce4b3', 1.9, [4, 3]);
    const segment = tradeSegments(r, market.width).reduce((a, b) => b.length > a.length ? b : a, []);
    if (segment.length > 2) {
      const mid = Math.floor(segment.length / 2);
      const [a, b] = [toScreen(segment[mid - 1]), toScreen(segment[mid])];
      const angle = Math.atan2(b[1] - a[1], b[0] - a[0]);
      c.save();
      c.translate(b[0], b[1]);
      c.rotate(angle);
      c.beginPath();
      c.moveTo(6, 0);
      c.lineTo(-5, -4.5);
      c.lineTo(-5, 4.5);
      c.closePath();
      c.fillStyle = tradeColors[r.mode];
      c.fill();
      c.restore();
    }
  }
  c.globalAlpha = 1;
  for (const p of market.ports) {
    const selected = s?.kind === 'port' && s.id === p.id || tradeState.port === p.id;
    const [x, y] = toScreen(p.point);
    if (x < -15 || x > cw + 15 || y < -15 || y > ch + 15) continue;
    if (selected || tradeState.realm === p.realm || view.usedPorts.has(p.id))
      dot(c, [x, y], selected ? 6.5 : 3.1, selected ? '#f8e9c3' : '#accbd2', '#172b37', 1.1);
  }
  for (const g of market.passages) {
    const selected = s?.kind === 'passage' && s.id === g.id || tradeState.passage === g.id;
    if (!selected && !view.usedPassages.has(g.id)) continue;
    if (selected) traceTradePath(c, g.gate, market.width, '#fdce87', 2.8, [3, 3]);
    const [x, y] = toScreen(g.point);
    const radius = selected ? 6 : 3.7;
    trace(c, [[x, y - radius], [x + radius, y], [x, y + radius], [x - radius, y]], true);
    c.fillStyle = '#ffd188';
    c.fill();
    stroke(c, '#172b37', 1);
  }
  c.restore();
}

function tradeSegmentDistance(point, a, b) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const length = dx * dx + dy * dy;
  const t = length ? Math.max(0, Math.min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length)) : 0;
  return Math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy);
}

function inspectTradeRoutes(point, market) {
  if (captureMarketZone(point, market)) return true;
  const view = tradeView(market);
  let hit;
  let best = 9 / scale;
  for (const [kind, markers] of [['port', market.ports], ['passage', market.passages]]) {
    for (const marker of markers) {
      const visible = kind === 'port' ? view.usedPorts.has(marker.id) || marker.realm === tradeState.realm || marker.id === tradeState.port :
        view.usedPassages.has(marker.id) || marker.id === tradeState.passage;
      const distance = dist(point, marker.point);
      if (visible && distance < best) {
        hit = {kind, id: marker.id};
        best = distance;
      }
    }
  }
  if (!hit) {
    best = 7 / scale;
    for (const lane of view.displayed) {
      for (const segment of tradeSegments(lane.route, market.width)) {
        for (let i = 1; i < segment.length; i++) {
          const distance = tradeSegmentDistance(point, segment[i - 1], segment[i]);
          if (distance < best) {
            hit = {kind: 'route', id: lane.route.id};
            best = distance;
          }
        }
      }
    }
  }
  if (!hit) {
    const realm = atLand(point)?.owner;
    if (realm && Object.hasOwn(market.profiles, realm)) {
      tradeState.realm = realm;
      tradeState.tab = 'overview';
    }
  }
  tradeState.selection = hit || null;
  if (hit) tradeState.tab = 'routes';
  ui.scrollTop = true;
  renderUI();
  return true;
}

function tradeRealmGoods(market, view) {
  const r = tradeState.realm;
  if (!r) return block(sub('Goods ledger'), hint('Choose a realm or select its territory on the map.'));
  const rows = view.month.goods[r];
  const commodity = tradeState.commodity;
  if (!commodity || !rows[commodity]) {
    const entries = Object.entries(rows).sort((a, b) => b[1].shortage - a[1].shortage || b[1].produced - a[1].produced);
    return block(sub(tradeName(r) + ' goods ledger'), ...entries.map(([c, row]) => item('tradeCommodity', c, swatch(tradeColors.general), cargoName(c),
      tradeUnit(row.produced) + ' made · ' + tradeUnit(row.arrived) + ' received · ' + tradeUnit(row.departed) + ' sent',
      row.shortage ? tradeUnit(row.shortage) + ' short' : tradeUnit(row.close) + ' in stock')));
  }
  const goods = rows[commodity];
  const separate = ['Households', 'Civil government', 'Armed forces'];
  const monthlyOrders = view.month.departures.map((id) => market.shipments[id]).filter((s) => s.to === r && s.commodity === commodity);
  const arrivals = view.month.arrivals.map((id) => market.shipments[id]).filter((s) => s.to === r && s.commodity === commodity);
  const yearOrders = market.shipments.filter((s) => s.to === r && s.commodity === commodity);
  const annual = {};
  for (const s of yearOrders) annual[s.from] = (annual[s.from] || 0) + s.tonnes;
  const plants = world.economy.industries.filter((row) => row.realm_id === r &&
    (row.commodity === commodity || Object.hasOwn(row.potential_inputs_tonnes_year || {}, commodity)));
  return block(sub(tradeName(r) + ' · ' + cargoName(commodity)),
    statLine('Opening stock', tradeUnit(goods.open)), statLine('Domestic production', tradeUnit(goods.produced)),
    statLine('Imports received', tradeUnit(goods.arrived)), statLine('Exports dispatched', tradeUnit(goods.departed)),
    ...separate.map((name, i) => statLine(name, tradeUnit(goods.use[i] + (goods.substituted?.[i] || 0)) + ' of ' + tradeUnit(goods.needs[i]))),
    statLine('Factory inputs', tradeUnit(goods.input) + ' of ' + tradeUnit(goods.input_need)),
    statLine('Current demand shortfall', tradeUnit(goods.shortage)),
    statLine('Storage loss', tradeUnit(goods.storage_loss)), statLine('Closing stock', tradeUnit(goods.close)),
    goods.curtailed ? statLine('Potential output held back', tradeUnit(goods.curtailed)) : '',
    goods.substituted?.some(Boolean) ? statLine('Need met with alternate grain', tradeUnit(goods.substituted.reduce((a, n) => a + n, 0))) : '',
    statLine('Target reserve', tradeUnit(goods.reserve)), statLine('Imports still in transit', tradeUnit(goods.in_transit)),
    statLine('Local price per tonne', tradeCash(goods.price)),
    ...Object.entries(goods.unfilled).map(([key, qty]) => statLine(key, tradeUnit(qty)))) + marketOffers(goods.competition) +
    block(sub('Suppliers'), ...Object.entries(annual).sort((a, b) => b[1] - a[1]).map(([id, qty]) => statLine(tradeName(id) + ' · dispatched in ' + market.year, tradeUnit(qty))),
      ...monthlyOrders.map((s) => item('tradeRoute', s.route, swatch('#ffc06c'), tradeName(s.from) + ' · dispatched ' + s.depart.slice(5), 'Due ' + s.eta, tradeUnit(s.tonnes))),
      ...arrivals.map((s) => statLine(tradeName(s.from) + ' · received ' + s.eta.slice(5), tradeUnit(s.tonnes))),
      yearOrders.length ? '' : hint('This realm has no imports of this commodity in the opening scenario.')) +
    (plants.length ? block(sub('Related industry'), ...plants.map((row) => {
      const activity = view.month.industries[row.id];
      return statLine(row.city + ' · ' + cargoName(row.commodity), activity ? tradeUnit(activity[0]) +
        (activity[1].length ? ' · limited by ' + activity[1].map(cargoName).join(', ') : '') : '');
    })) : '');
}

function tradeRealmFinance(market, view) {
  const r = tradeState.realm;
  if (!r) return block(sub('Money and population'), hint('Choose a realm or select its territory on the map.'));
  const p = market.profiles[r];
  const f = view.month.realms[r];
  const annualGDP = market.months.reduce((total, entry) => total + entry.realms[r].gdp, 0);
  const monthStart = Date.UTC(market.year, view.month.month - 1, 1);
  const days = (Date.UTC(market.year, view.month.month, 1) - monthStart) / 86400000;
  const settlements = Object.entries(p.settlements).sort((a, b) => b[1] - a[1]);
  const cashLabels = {households: 'Households', estates_firms: 'Estates and firms', crown: 'Crown treasury', merchants: 'Merchants'};
  return block(sub(tradeName(r)), hint(esc(p.government + ' · ' + p.confidence)),
    statLine('Population', economyNumber.format(p.population)),
    statLine('Estimated urban share', tradePercent(p.population - p.rural_population, p.population)),
    statLine('Army personnel', economyNumber.format(p.army)), statLine('Warships', economyNumber.format(p.warships)),
    statLine('Estimated monthly GDP', tradeCash(f.gdp)), statLine('Gross goods output', tradeCash(f.production_value)),
    statLine('Intermediate goods used', tradeCash(f.intermediate_value)), statLine('Estimated services', tradeCash(f.services_value)),
    statLine('Household wages and rents', tradeCash(f.household_income)), statLine('Estimated 1942 GDP', tradeCash(annualGDP)),
    statLine('1942 GDP per resident', tradeCash(annualGDP / Math.max(1, p.population)))) +
    block(sub('Cash and credit'), statLine('Foreign reserves', tradeCash(f.foreign_reserves)), statLine('Credit drawn', tradeCash(f.debt)),
      statLine('Credit limit', tradeCash(p.credit_limit)), statLine('Money received from abroad', tradeCash(f.incoming_money)),
      statLine('Money sent abroad', tradeCash(f.outgoing_money)), statLine('External net cash flow', tradeCash(f.incoming_money - f.outgoing_money)),
      ...Object.entries(f.cash).map(([id, value]) => statLine(cashLabels[id], tradeCash(value))),
      hint('CU is the scenario’s common unit of account. Domestic purchasing balances are held separately from foreign reserves.')) +
    block(sub('Monthly payments'), ...Object.entries(f.ledger).sort(([a], [b]) => a.localeCompare(b)).map(([key, value]) =>
      statLine(key.replaceAll('_', ' ').replace(/^./, (c) => c.toUpperCase()), tradeCash(value)))) +
    block(sub('Merchant shipping'), ...Object.entries(p.merchant_payload).map(([mode, payload]) =>
      statLine(tradeModes[mode], tradeUnit(payload) + ' payload · ' + tradePercent(view.month.fleet[r][mode], payload * days) + ' of ship-days used')),
      hint('Merchant fleets supply trade capacity independently of military ships.')) +
    (settlements.length ? block(sub('Estimated settlement population'), ...settlements.map(([id, n]) =>
      statLine(feature(id)?.name || id, economyNumber.format(n)))) : '');
}

function tradeInspectPanel(market, view) {
  const s = tradeState.selection;
  if (!s) return '';
  if (s.kind === 'port') {
    const p = view.index.ports.get(s.id);
    const activity = view.month.ports[p.id] ?? {};
    const adjustment = campaignCapacity(view.month, p.id, 'port') / campaignCapacity(market.months.at(-1), p.id, 'port');
    return block(sub(p.name), hint(esc(tradeName(p.realm) + ' · Estimated port')), statLine('Handled this month', tradeUnit(activity.total)),
      statLine('Total monthly handling capacity', tradeUnit(Math.round(p.monthly_tonnes * adjustment))),
      ...Object.entries(p.capacity).map(([mode, qty]) => statLine(tradeModes[mode], tradeUnit(activity[mode]) + ' of ' + tradeUnit(Math.round(qty * adjustment)))),
      statLine('Map evidence', p.evidence.join(', ')),
      btn('tradeFilterPort', 'filter', 'Filter by this port', 'btn', '', p.id), btn('tradeZoom', 'locate-fixed', 'Zoom to port', 'btn', '', p.id));
  }
  if (s.kind === 'passage') {
    const g = view.index.passages.get(s.id);
    const volume = view.month.passages[g.id] || 0;
    return block(sub(g.name), hint(g.estimated ? 'Estimated navigable passage' : 'Scenario passage'),
      statLine('Cargo crossed this month', tradeUnit(volume)), statLine('Monthly capacity', tradeUnit(g.monthly_tonnes)),
      statLine('Capacity used', tradePercent(volume, g.monthly_tonnes)),
      btn('tradeFilterPassage', 'filter', 'Show crossings this month', 'btn', '', g.id), btn('tradeZoom', 'locate-fixed', 'Zoom to passage', 'btn', '', g.id));
  }
  const lane = view.group.get(s.id);
  if (!lane) {
    const route = view.index.routes.get(s.id);
    return route ? block(sub('Lane outside current filters'), btn('tradeShowLane', 'route', 'Show lane in this month', 'btn', '', s.id)) : '';
  }
  const r = lane.route;
  const a = view.index.ports.get(r.from_port);
  const b = view.index.ports.get(r.to_port);
  const sum = (keys) => lane.rows.reduce((total, shipment) => total + keys.reduce((n, k) => n + shipment[k], 0), 0);
  const moneyIn = ['supplier', 'freight', 'insurance', 'origin_fee', 'destination_fee', 'tariff'];
  const jobs = [...lane.rows].sort((a, b) => b.tonnes - a.tonnes);
  return block(sub(tradeName(lane.from) + ' → ' + tradeName(lane.to)),
    statLine(r.mode === 'land' ? 'Freight corridor' : 'Ports', a && b ? a.name + ' → ' + b.name : r.source + ' → ' + r.target),
    statLine('Cargo and distance', tradeModes[r.mode] + ' · ' + economyNumber.format(r.km) + ' km'),
    statLine('Cargo on lane', tradeUnit(lane.tonnes)), statLine('Delivered cost', tradeCash(sum(moneyIn))),
    statLine('Average delivered cost per tonne', tradeCash(sum(moneyIn) / lane.tonnes)),
    statLine('Paid to supplier realm', tradeCash(sum(['supplier']))), statLine('Freight and insurance', tradeCash(sum(['freight', 'insurance']))),
    statLine('Terminal fees', tradeCash(sum(['origin_fee', 'destination_fee']))), statLine('Import tariff', tradeCash(sum(['tariff']))),
    statLine('Export duty collected by seller realm', tradeCash(sum(['export_duty']))),
    r.wrap ? hint('This lane crosses the east–west map seam.') : '',
    ...r.passages.map((id) => item('tradePassage', id, swatch('#ffd188'), view.index.passages.get(id).name, 'Passage')),
    btn('tradeZoom', 'locate-fixed', 'Zoom to lane', 'btn', '', r.id)) +
    block(sub('Shipments'), ...jobs.map((s) => block(
      statLine(cargoName(s.commodity), tradeUnit(s.tonnes)), statLine('Dispatched / expected arrival', s.depart + ' / ' + s.eta),
      statLine('Carrier realm', tradeName(s.carrier)), statLine('Trade terms', s.policy),
      s.origin ? statLine('Modeled production feeder', market.feeders[s.origin].place) : '',
      s.destination ? statLine('Modeled inland destination', market.feeders[s.destination].place) : '')));
}

function tradeRoutesPanel(data) {
  const market = activeTradeMarket(data);
  if (tradeState.realm && !market.profiles[tradeState.realm]) tradeState.realm = '';
  const view = tradeView(market);
  const filter = (name, label, opts) => select(name, label, opts, tradeState[name], 'data-market-filter="' + name + '"');
  const month = tradeMonthLabel(market.year, view.month.month);
  const pair = (a, b) => '<div style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:.55rem">' + a + b + '</div>';
  const realms = tradeOrder(Object.keys(market.profiles).map((id) => [id, tradeName(id)]));
  const commodities = tradeOrder(Object.entries(data.catalog).filter(([, entry]) => entry.reference_value_per_tonne > 0)
    .map(([id, entry]) => [id, entry.name]));
  const routeList = tradeState.tab === 'routes' ? block(sub('Lanes'),
    view.lanes.length ? statLine('Filtered cargo across ' + view.lanes.length + ' lanes', tradeUnit(view.total)) : hint('No lanes match these filters for ' + month + '.'),
    view.lanes.length ? row(...Object.entries(tradeModes).filter(([mode]) => view.lanes.some(({route}) => route.mode === mode)).map(([mode, name]) =>
      '<span class="row">' + swatch(tradeColors[mode]) + esc(name) + '</span>')) : '',
    view.lanes.length > 78 ? hint('The sidebar lists the 78 busiest matches. Narrow the filters to see smaller lanes.') : '',
    ...view.lanes.slice(0, 78).map(({route: r, tonnes, from, to}) => {
      const a = view.index.ports.get(r.from_port);
      const b = view.index.ports.get(r.to_port);
      return item('tradeRoute', r.id, swatch(tradeColors[r.mode]), tradeName(from) + ' → ' + tradeName(to),
        a && b ? a.name + ' → ' + b.name : tradeModes[r.mode], tradeUnit(tonnes), tradeState.selection?.id === r.id);
    })) : '';
  return head('Economy · ' + market.year, 'Trade routes') + block(
    btn('marketOpen', 'chart-no-axes-combined', 'Open economy dashboard', 'primary', '', 'overview'),
    marketZoneDraft ? hint(marketZoneDraft.first ? 'Select the opposite corner of the closed maritime area.' : 'Select the first corner of the closed maritime area.') : '',
    marketZoneDraft ? btn('marketCancelZone', 'x', 'Cancel area selection', 'btn') : '',
    market.campaign_year_list ? campaignYearControl(market) : '',
    tradeCases(data).length > 1 ? filter('scenario', 'Scenario', tradeCases(data).map((run, i) => [String(i), run.scenario])) : '',
    select('layer', 'Layer', tradeLayers, 'marketRoutes', 'data-economy-filter="layer"'),
    pair(filter('month', 'Month', market.months.map(({month: n}) => [String(n), tradeMonthLabel(market.year, n)])),
      filter('direction', 'Direction', [['', 'All activity'], ['imports', 'Imports'], ['exports', 'Exports'], ['transit', 'Through passages']])),
    pair(filter('realm', 'Realm', [['', 'All realms'], ...realms]), filter('commodity', 'Commodity', [['', 'All commodities'], ...commodities])),
    filter('tab', 'Details', [['overview', 'Country at a glance'], ['routes', 'Lanes and shipments'], ['goods', 'Realm goods ledger'], ['finance', 'Realm money and population']]),
    '<details data-market-advanced' + (tradeState.advanced ? ' open' : '') + '><summary>Shipment, port and passage filters</summary>' +
      filter('phase', 'Shipment status', [['departures', 'Dispatched this month'], ['arrivals', 'Arrived this month'], ['sailing', 'In transit at month end'], ['activity', 'Active at any point this month']]) +
      filter('mode', 'Transport', [['', 'All modes'], ...Object.entries(tradeModes)]) +
      filter('port', 'Port', [['', 'All ports'], ...tradeOrder(market.ports.map((p) => [p.id, p.name + ' · ' + tradeName(p.realm)]))]) +
      filter('passage', 'Passage', [['', 'All passages'], ...tradeOrder(market.passages.map((g) => [g.id, g.name]))]) + '</details>',
    tradeState.passage ? hint('Passage filtering shows crossings in the selected month.') : '',
    pair(btn('tradePilot', 'anchor', 'Varmeya crude oil', 'btn'), btn('tradeReset', 'rotate-ccw', 'Clear filters', 'btn')),
  ) + (tradeState.tab === 'routes' ? tradeInspectPanel(market, view) : '') +
    (tradeState.tab === 'overview' ? marketSidebar(market, view) : tradeState.tab === 'goods' ? tradeRealmGoods(market, view) :
     tradeState.tab === 'finance' ? tradeRealmFinance(market, view) : routeList);
}

function resetTrade() {
  Object.assign(tradeState, {realm: '', direction: '', commodity: '', mode: '', phase: 'departures', port: '', passage: '', tab: 'routes', selection: null});
}

function refreshTrade() {
  ui.scrollTop = true;
  renderUI();
}

actions.tradeReset = () => { resetTrade(); refreshTrade(); };
actions.tradePilot = () => {
  resetTrade();
  Object.assign(tradeState, {realm: '06A', commodity: 'oil', direction: 'imports', tab: 'goods'});
  const m = activeTradeMarket();
  const record = m.shipments.find((s) => s.to === '06A' && s.commodity === 'oil' && s.departure_month === Number(tradeState.month)) ||
    m.shipments.find((s) => s.to === '06A' && s.commodity === 'oil' && s.departure_month > 0);
  if (record) {
    tradeState.month = String(record.departure_month);
    tradeState.selection = {kind: 'route', id: record.route};
  }
  refreshTrade();
};
actions.tradeRoute = (id) => { tradeState.tab = 'routes'; tradeState.selection = {kind: 'route', id}; refreshTrade(); };
actions.tradePassage = (id) => { tradeState.selection = {kind: 'passage', id}; refreshTrade(); };
actions.tradeFilterPort = (id) => { tradeState.port = id; tradeState.passage = ''; refreshTrade(); };
actions.tradeFilterPassage = (id) => { tradeState.passage = id; tradeState.port = ''; refreshTrade(); };
actions.tradeCommodity = (id) => { tradeState.commodity = id; tradeState.selection = null; refreshTrade(); };
actions.tradeShowLane = (id) => {
  const m = activeTradeMarket();
  const closest = m.shipments.filter((s) => s.route === id).reduce((a, b) =>
    !a || Math.abs(b.departure_month - Number(tradeState.month)) < Math.abs(a.departure_month - Number(tradeState.month)) ? b : a, null);
  if (!closest) return;
  resetTrade();
  Object.assign(tradeState, {month: String(Math.max(1, closest.departure_month)), realm: closest.to, direction: 'imports', selection: {kind: 'route', id}});
  refreshTrade();
};
actions.tradeZoom = (id) => {
  const m = activeTradeMarket();
  const index = tradeIndex(m);
  const route = index.routes.get(id);
  const point = index.ports.get(id)?.point || index.passages.get(id)?.point;
  if (point) goBounds(bounds([point]), 5);
  else if (route) goBounds(bounds(route.wrap ? tradeSegments(route, m.width).flat() : route.path), 1.35);
};

document.addEventListener('click', (event) => {
  const summary = event.target.closest?.('details[data-market-advanced] > summary');
  if (summary) tradeState.advanced = !summary.parentElement.open;
}, true);

document.addEventListener('change', (event) => {
  const control = event.target.dataset?.marketFilter;
  if (!control || !Object.hasOwn(tradeState, control)) return;
  const advanced = event.target.closest('details[data-market-advanced]');
  if (advanced) tradeState.advanced = advanced.open;
  tradeState[control] = event.target.value;
  if (control === 'scenario') {
    tradeState.port = '';
    tradeState.passage = '';
    marketZoneDraft = null;
  }
  if (control === 'port' && tradeState.port) {
    tradeState.tab = 'routes';
    tradeState.selection = {kind: 'port', id: tradeState.port};
  } else if (control === 'passage' && tradeState.passage) {
    tradeState.tab = 'routes';
    tradeState.selection = {kind: 'passage', id: tradeState.passage};
  }
  else if (control !== 'tab') tradeState.selection = null;
  renderUI();
  document.querySelector('[data-market-filter="' + control + '"]')?.focus({preventScroll: true});
});
