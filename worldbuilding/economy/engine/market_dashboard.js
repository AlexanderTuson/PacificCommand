const marketDashboard = {realm: '', tab: 'overview', peer: '', commodity: '', message: ''};
let marketZoneDraft = null;
const marketStats = new WeakMap();
const marketEdits = new WeakMap();
const marketStances = [['neutral', 'Neutral'], ['trade', 'Trade agreement'], ['allied', 'Allied'], ['rival', 'Rival'], ['hostile', 'Hostile'], ['war', 'At war']];
const marketTabs = [['overview', 'Economy'], ['goods', 'Goods'], ['industry', 'Industry'], ['money', 'Money'], ['readiness', 'Capacity'], ['relations', 'Diplomacy'], ['matrix', 'Relation matrix']];
const programTypes = [['army', 'Recruit and train troops'], ['escort', 'Build escort ships'], ['capital', 'Build capital ships']];
const marketFood = ['wheat', 'rice', 'food', 'fish', 'livestock'];
const marketEnergy = ['coal', 'oil', 'refined', 'gas'];
const marketPalette = {neutral: '#7690a0', trade: '#55c6b9', allied: '#8dd287', rival: '#e8bf6f', hostile: '#f28e69', war: '#ee777d'};

const marketStyles = document.createElement('style');
marketStyles.textContent = `
  #modal.market-report {width:min(1050px,94vw);max-width:94vw}
  .market-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:12px}
  .market-card {border:1px solid #46606c77;border-radius:9px;padding:12px;background:#1b2d3980;min-width:0}
  .market-card h4 {margin:0 0 .65rem;color:#d7e8ef}
  .market-card p {margin:.4rem 0}
  .market-tabs {display:flex;gap:5px;flex-wrap:wrap;margin:.45rem 0 .75rem}
  .market-bars {margin:.4rem 0;display:grid;gap:.35rem}
  .market-meter {height:6px;border-radius:5px;background:#0e1d27;overflow:hidden}
  .market-meter span {display:block;height:100%;background:#74c7ba}
  .market-chart {height:118px;display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:5px;align-items:end}
  .market-chart-month {display:grid;grid-template-rows:1fr auto;height:100%;text-align:center;font-size:10px;color:#a9bcc7}
  .market-chart-columns {display:flex;gap:2px;align-items:end;justify-content:center}
  .market-chart-columns i {display:block;width:40%;min-width:2px;border-radius:2px 2px 0 0}
  .market-table {width:100%;border-collapse:collapse;font-size:.88rem}
  .market-table th,.market-table td {padding:.4rem .36rem;text-align:right;border-bottom:1px solid #45606b55;white-space:nowrap}
  .market-table th:first-child,.market-table td:first-child {text-align:left}
  .market-table tr:hover td {background:#2d48595c}
  .market-table-scroll {overflow:auto;max-height:44vh}
  .market-matrix {border-collapse:collapse;font-size:.66rem;table-layout:auto}
  .market-matrix th {position:sticky;top:0;background:#172731;padding:2px 3px}
  .market-matrix th[scope=row] {left:0;text-align:left}
  .market-matrix td {padding:1px;height:15px}
  .market-matrix button {display:block;width:12px;height:12px;padding:0;border:0;border-radius:2px;cursor:pointer}
  .market-note {color:#adc2cc;font-size:.86rem}
`;
document.head.append(marketStyles);

function marketSummary(market, realm) {
  if (!marketStats.has(market)) marketStats.set(market, new Map());
  const cache = marketStats.get(market);
  if (cache.has(realm)) return cache.get(realm);
  const records = market.months.map((month) => ({...month.realms[realm], goods: month.goods[realm], month: month.month}));
  const keys = Object.keys(records[0].goods);
  const goods = Object.fromEntries(keys.map((id) => {
    const annual = {produced: 0, outputValue: 0, arrived: 0, departed: 0, shortage: 0, finalNeed: 0, unmetFinal: 0, industry: 0, inputNeed: 0,
                    importsValue: 0, exportValue: 0, delivered: 0, reasons: {}, suppliers: {}};
    for (const {goods: ledger} of records) {
      const entry = ledger[id];
      for (const key of ['produced', 'arrived', 'departed', 'shortage']) annual[key] += entry[key];
      annual.outputValue += entry.produced * entry.price;
      annual.industry += entry.input;
      annual.inputNeed += entry.input_need;
      for (let i = 0; i < 3; i++) {
        annual.finalNeed += entry.needs[i];
        annual.unmetFinal += Math.max(0, entry.needs[i] - entry.use[i] - (entry.substituted?.[i] || 0));
      }
      for (const [reason, tonnes] of Object.entries(entry.unfilled)) annual.reasons[reason] = (annual.reasons[reason] || 0) + tonnes;
    }
    annual.closing = records.at(-1).goods[id].close;
    return [id, annual];
  }));
  const counterparties = {};
  const flows = records.map(() => ({arrived: 0, shipped: 0}));
  let cargoPaid = 0;
  let cargoEarned = 0;
  for (const shipment of market.shipments) {
    const good = goods[shipment.commodity];
    if (shipment.from === realm && shipment.departure_month > 0) {
      cargoEarned += shipment.supplier;
      good.exportValue += shipment.supplier;
      flows[shipment.departure_month - 1].shipped += shipment.tonnes;
      const peer = counterparties[shipment.to] ??= {inbound: 0, outbound: 0, paid: 0, earned: 0};
      peer.outbound += shipment.tonnes;
      peer.earned += shipment.supplier;
    }
    if (shipment.to === realm) {
      const peer = counterparties[shipment.from] ??= {inbound: 0, outbound: 0, paid: 0, earned: 0};
      if (shipment.departure_month > 0) {
        cargoPaid += shipment.supplier;
        good.importsValue += shipment.supplier;
        good.delivered += shipment.supplier + shipment.freight + shipment.insurance + shipment.origin_fee + shipment.destination_fee + shipment.tariff;
        peer.inbound += shipment.tonnes;
        peer.paid += shipment.supplier;
      }
      if (shipment.arrival_month <= 12) {
        flows[shipment.arrival_month - 1].arrived += shipment.tonnes;
        good.suppliers[shipment.from] = (good.suppliers[shipment.from] || 0) + shipment.tonnes;
      }
    }
  }
  const sum = (key) => records.reduce((total, row) => total + row[key], 0);
  const annual = {gdp: sum('gdp'), income: sum('household_income'), externalIn: sum('incoming_money'), externalOut: sum('outgoing_money'),
                  cargoPaid, cargoEarned, imports: flows.reduce((n, f) => n + f.arrived, 0), exports: flows.reduce((n, f) => n + f.shipped, 0),
                  fx: records.at(-1).foreign_reserves, debt: records.at(-1).debt};
  const result = {records, goods, flows, annual, counterparties};
  cache.set(realm, result);
  return result;
}

function marketCard(title, ...parts) {
  return '<section class="market-card"><h4>' + esc(title) + '</h4>' + parts.join('') + '</section>';
}

function marketGrid(...cards) {
  return '<div class="market-grid">' + cards.join('') + '</div>';
}

function marketTop(list, field, limit = 5) {
  return Object.entries(list).filter(([, row]) => row[field] > 0).sort((a, b) => b[1][field] - a[1][field]).slice(0, limit);
}

function marketNeed(goods, group, mode) {
  let need = 0, missing = 0;
  for (const c of group) {
    const row = goods[c];
    if (mode === 'annual') {
      need += row.finalNeed + (c === 'oil' ? row.inputNeed : 0);
      missing += row.unmetFinal + (c === 'oil' ? Math.max(0, row.inputNeed - row.industry) : 0);
    } else {
      need += row.needs.reduce((n, v) => n + v, 0) + (c === 'oil' ? row.input_need : 0);
      missing += row.needs.reduce((n, v, i) => n + Math.max(0, v - row.use[i] - (row.substituted?.[i] || 0)), 0) +
        (c === 'oil' ? Math.max(0, row.input_need - row.input) : 0);
    }
  }
  return [Math.max(0, need - missing), need];
}

function marketMeter(label, values) {
  const [part, total] = values;
  return '<div class="market-bars">' + statLine(label, tradePercent(part, total)) +
    '<div class="market-meter" aria-hidden="true"><span style="width:' + (total ? Math.min(100, Math.max(0, 100 * part / total)) : 0) + '%"></span></div></div>';
}

function householdFood(goods) {
  return marketFood.reduce(([served, needs], id) => {
    const row = goods[id];
    return [served + row.use[0] + (row.substituted?.[0] || 0), needs + row.needs[0]];
  }, [0, 0]);
}

function marketOffers(competition) {
  if (!competition) return '';
  return block(sub('Supplier comparison'), statLine('Realms with stock available', String(competition.possible_sellers)),
    ...competition.offers.map((offer) => statLine(tradeName(offer.realm), tradeCash(offer.landed) + '/t · ' + offer.days + ' days')),
    ...Object.entries(competition.refusals).map(([reason, n]) => statLine(reason, String(n) + ' eligible stock holders excluded')),
    hint('Suppliers ranked by delivered cost, delivery time and policy. Stock, freight capacity and purchasing funds limit awards.'));
}

function marketSidebar(market, view) {
  const realm = tradeState.realm || (market.profiles['06A'] ? '06A' : Object.keys(market.profiles)[0]);
  const summary = marketSummary(market, realm);
  const annual = summary.annual;
  const snapshot = view.month.goods[realm];
  const shortfall = market.scenario_config?.balance_rules ? 'final_shortage' : 'shortage';
  return marketCard(tradeName(realm) + ' · ' + tradeMonthLabel(market.year, view.month.month),
    marketMeter('Household food basket filled', householdFood(snapshot)),
    marketMeter('Fuel and refinery feed', marketNeed(snapshot, marketEnergy, 'month')),
    ...marketTop(snapshot, shortfall, 4).map(([c, row]) => statLine(cargoName(c) + ' final shortfall', tradeUnit(row[shortfall]))),
    statLine('Annual imports received', tradeUnit(annual.imports)), statLine('Annual exports dispatched', tradeUnit(annual.exports)),
    btn('marketOpen', 'landmark', 'Country accounts and industry', 'btn', '', 'overview'),
    market.scenario_config?.campaign_years ? btn('marketOpen', 'landmark', 'Import budgets and investment', 'btn', '', 'campaign') : '',
    btn('marketOpen', 'ship', 'Shipyards and army capacity', 'btn', '', 'readiness'),
    market.scenario_config?.balance_rules ? btn('marketOpen', 'users', 'Recruitment and shipbuilding', 'btn', '', 'programs') : '',
    btn('marketOpen', 'handshake', 'Diplomacy and policy', 'btn', '', 'relations'));
}

function marketTradeChart(flows, year) {
  const max = Math.max(1, ...flows.flatMap((row) => [row.arrived, row.shipped]));
  return '<div class="market-chart" aria-label="Monthly freight tonnage">' + flows.map((row, i) => {
    const name = tradeMonthLabel(year, i + 1);
    const label = name + ' · ' + tradeUnit(row.arrived) + ' received · ' + tradeUnit(row.shipped) + ' dispatched';
    return '<div class="market-chart-month" title="' + esc(label) + '"><div class="market-chart-columns">' +
      '<i style="background:#72b8e8;height:' + (100 * row.arrived / max).toFixed(1) + '%"></i>' +
      '<i style="background:#e8b575;height:' + (100 * row.shipped / max).toFixed(1) + '%"></i>' +
      '</div><span>' + esc(name.slice(0, 3)) + '</span></div>';
  }).join('') + '</div>' + row(swatch('#72b8e8'), esc('Imports received'), swatch('#e8b575'), esc('Exports dispatched'));
}

function marketComparison(market, realm, summary) {
  const baseline = tradeCases()[0];
  if (market === baseline || !baseline.profiles[realm]) return '';
  const ref = marketSummary(baseline, realm);
  const delta = (value, format) => (value > 0 ? '+' : value < 0 ? '−' : '') + format(Math.abs(value));
  const changed = Object.entries(summary.goods).map(([c, g]) => [c, g.shortage - ref.goods[c].shortage])
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 4);
  const tradeChanged = Object.keys({...summary.counterparties, ...ref.counterparties}).map((peer) =>
    [peer, (summary.counterparties[peer]?.inbound || 0) - (ref.counterparties[peer]?.inbound || 0)])
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 3);
  return marketCard('Compared with ' + baseline.scenario,
    statLine('Imports received', delta(summary.annual.imports - ref.annual.imports, tradeUnit)),
    statLine('Exports dispatched', delta(summary.annual.exports - ref.annual.exports, tradeUnit)),
    statLine('Year-end foreign reserves', delta(summary.annual.fx - ref.annual.fx, tradeCash)),
    ...changed.filter(([, v]) => Math.abs(v) > .001).map(([id, v]) => statLine(cargoName(id) + ' shortfall', delta(v, tradeUnit))),
    ...tradeChanged.filter(([, v]) => Math.abs(v) > .001).map(([id, v]) => statLine('Orders from ' + tradeName(id), delta(v, tradeUnit))));
}

function marketOverview(market, realm, summary, month) {
  const p = market.profiles[realm];
  const s = summary.annual;
  const snapshot = summary.records[month - 1];
  const shortfall = market.scenario_config?.balance_rules ? 'final_shortage' : 'shortage';
  return marketGrid(
    marketCard('People and production', statLine('Population', economyNumber.format(p.population)),
      statLine('Estimated urban share', tradePercent(p.urban_share, 1)), statLine('Full-year estimated GDP', tradeCash(s.gdp)),
      statLine('GDP per person', tradeCash(s.gdp / p.population)), statLine('Household wages and rents', tradeCash(s.income))),
    marketCard(tradeMonthLabel(market.year, month) + ' supply', marketMeter('Household food basket filled', householdFood(snapshot.goods)),
      marketMeter('Fuel and refinery feed', marketNeed(snapshot.goods, marketEnergy, 'month')),
      ...marketTop(snapshot.goods, shortfall, 4).map(([c, g]) => statLine(cargoName(c) + ' final shortfall', tradeUnit(g[shortfall])))),
    marketCard('Most valuable domestic output', ...marketTop(summary.goods, 'outputValue').map(([c, g]) =>
      statLine(cargoName(c), tradeCash(g.outputValue))), hint('Gross output valued at local prices.')),
    marketCard('Most valuable exports', ...marketTop(summary.goods, 'exportValue').map(([c, g]) => statLine(cargoName(c), tradeCash(g.exportValue)))),
    marketCard('Largest import bills', ...marketTop(summary.goods, 'delivered').map(([c, g]) => statLine(cargoName(c), tradeCash(g.delivered)))),
    marketCard('Trade partners by cargo value', ...Object.entries(summary.counterparties).sort((a, b) => b[1].paid + b[1].earned - a[1].paid - a[1].earned).slice(0, 6)
      .map(([peer, f]) => statLine(tradeName(peer), tradeCash(f.paid + f.earned)))),
    marketCard('Foreign purchasing power', statLine('Year-end foreign reserves', tradeCash(s.fx)),
      statLine('Credit outstanding', tradeCash(s.debt)), statLine('Trade cargo balance', tradeCash(s.cargoEarned - s.cargoPaid)),
      statLine('External net cash flow', tradeCash(s.externalIn - s.externalOut))),
  ) + marketCard('Monthly freight', marketTradeChart(summary.flows, market.year)) + marketComparison(market, realm, summary);
}

function marketGoodsDashboard(market, realm, summary, month) {
  const names = tradeOrder(Object.keys(summary.goods).map((c) => [c, cargoName(c)]));
  const commodity = marketDashboard.commodity;
  const filter = select('commodity', 'Commodity', [['', 'All goods'], ...names], commodity, 'data-market-report="commodity"');
  if (commodity && summary.goods[commodity]) {
    const data = summary.records[month - 1].goods[commodity];
    const year = summary.goods[commodity];
    return filter + marketGrid(marketCard(tradeMonthLabel(market.year, month),
      statLine('Opening stock', tradeUnit(data.open)), statLine('Domestic production', tradeUnit(data.produced)),
      statLine('Potential production held back', tradeUnit(data.curtailed)), statLine('Imports received', tradeUnit(data.arrived)),
      statLine('Exports dispatched', tradeUnit(data.departed)), statLine('Factory use', tradeUnit(data.input) + ' of ' + tradeUnit(data.input_need)),
      data.available_for_export == null ? '' : statLine('Offered for export this month', tradeUnit(data.available_for_export)),
      data.procurement_used == null ? '' : statLine('Used by recruitment and construction', tradeUnit(data.procurement_used)),
      statLine('Needs filled with substitute food', tradeUnit(data.substituted?.reduce((a, n) => a + n, 0))),
      data.final_shortage == null ? statLine('Shortfall', tradeUnit(data.shortage)) :
        statLine('Household, public and military needs unfilled', tradeUnit(data.final_shortage)),
      data.unused_factory_capacity == null ? '' : statLine('Potential factory inputs unused', tradeUnit(data.unused_factory_capacity)),
      statLine('Closing stock', tradeUnit(data.close)),
      statLine('Price per tonne', tradeCash(data.price))),
    marketCard('Shipments and suppliers · full year', statLine('Imports received', tradeUnit(year.arrived)),
      statLine('Exports dispatched', tradeUnit(year.departed)), ...Object.entries(year.suppliers).sort((a, b) => b[1] - a[1])
        .slice(0, 8).map(([id, qty]) => statLine(tradeName(id), tradeUnit(qty))),
      ...Object.entries(data.unfilled).map(([name, qty]) => statLine(name, tradeUnit(qty))))
    ) + marketOffers(data.competition) + btn('marketShowCommodity', 'route', 'Show this commodity on the map', 'btn', '', commodity);
  }
  const rows = [...names].sort(([a], [b]) => summary.goods[b].shortage - summary.goods[a].shortage).map(([id, name]) => {
    const g = summary.goods[id];
    return '<tr><td>' + esc(name) + '</td>' + [g.produced, g.arrived, g.departed, g.finalNeed, g.unmetFinal,
      Math.max(0, g.inputNeed - g.industry), g.closing].map((n) => '<td>' + esc(tradeUnit(n)) + '</td>').join('') + '</tr>';
  });
  return filter + '<div class="market-table-scroll"><table class="market-table"><thead><tr>' +
    ['Commodity', 'Made', 'Received', 'Dispatched', 'Final need', 'Final need unfilled', 'Potential inputs unused', 'Closing stock'].map((label) => '<th scope="col">' + label + '</th>').join('') +
    '</tr></thead><tbody>' + rows.join('') + '</tbody></table></div>';
}

function marketMoneyDashboard(summary, month) {
  const r = summary.records[month - 1];
  const s = summary.annual;
  return marketGrid(marketCard('Full-year accounts', statLine('Value added and services', tradeCash(s.gdp)),
    statLine('Household wages and rents', tradeCash(s.income)), statLine('Cargo sales', tradeCash(s.cargoEarned)),
    statLine('Cargo purchases', tradeCash(s.cargoPaid)), statLine('Money received from abroad', tradeCash(s.externalIn)),
    statLine('Money paid abroad', tradeCash(s.externalOut))),
  marketCard('Month-end cash', statLine('Households', tradeCash(r.cash.households)), statLine('Estates and firms', tradeCash(r.cash.estates_firms)),
    statLine('Merchants', tradeCash(r.cash.merchants)), statLine('Crown treasury', tradeCash(r.cash.crown)),
    statLine('Foreign reserves', tradeCash(r.foreign_reserves)), statLine('Foreign debt', tradeCash(r.debt))),
  marketCard('Monthly payments', ...Object.entries(r.ledger).filter(([, amount]) => amount).sort((a, b) => b[1] - a[1])
    .map(([name, value]) => statLine(name.replaceAll('_', ' ').replace(/^./, (ch) => ch.toUpperCase()), tradeCash(value)))));
}

function marketIndustryDashboard(market, realm, month) {
  const snapshot = market.months[month - 1];
  const activity = snapshot.industries;
  const plants = world.economy.industries.filter((p) => p.realm_id === realm && activity[p.id]);
  const yards = market.readiness?.[realm]?.yards || [];
  return marketGrid(...plants.sort((a, b) => (b.potential_output_tonnes_year || 0) - (a.potential_output_tonnes_year || 0)).map((p) => {
    const [output, shortages] = activity[p.id];
    const capacity = p.potential_output_tonnes_year / 12 * campaignCapacity(snapshot, p.id, 'factory');
    return marketCard(p.city + ' · ' + cargoName(p.commodity),
      statLine('Output and monthly capacity', tradeUnit(output) + ' of ' + tradeUnit(capacity)),
      marketMeter('Capacity used', [output, capacity]),
      shortages.length ? statLine('Limiting materials', shortages.map(cargoName).join(', ')) : '');
  }), ...yards.map((yard) => marketCard(yard.city + ' · Shipyard', statLine('Facility tier', String(yard.tier)),
    statLine('Yard capacity index', String(yard.index)))));
}

function marketReadiness(market, realm) {
  const m = market.readiness?.[realm];
  if (!m) return hint('This saved run has no capacity estimates.');
  const hull = m.standard_hulls_year.join('–');
  return marketGrid(marketCard('Naval construction', statLine('Existing warships', economyNumber.format(m.existing_fleet)),
    statLine('Estimated standard-hull equivalents per year', hull), statLine('Capital-ship berths', String(m.heavy_slips)),
    statLine('Estimated time per capital-ship program', m.capital_years ? m.capital_years + ' years' :
      m.heavy_slips ? 'Supply or funding below minimum' : 'Heavy yard required'),
    ...m.yards.map((yard) => statLine(yard.city, 'Tier ' + yard.tier + ' · capacity ' + yard.index))),
  marketCard('Army and recruitment', statLine('Existing army', economyNumber.format(m.existing_army)),
    statLine('Current supply equivalent', economyNumber.format(m.army_sustain_equivalent)),
    statLine('Estimated annual personnel intake', economyNumber.format(m.annual_induction)),
    ...Object.entries(m.army_factors).map(([name, value]) => marketMeter(cargoName(name) + ' coverage', [value, 1]))),
  marketCard('Industrial and fiscal constraints', ...Object.entries(m.naval_factors).map(([name, value]) => marketMeter(cargoName(name) + ' coverage', [value, 1])),
    statLine('Annual public revenue', tradeCash(m.public_revenue)), statLine('Estimated naval spending room', tradeCash(m.naval_budget_estimate)),
    statLine('Unused currency and credit', tradeCash(m.fx_headroom)))) +
    hint('Scenario estimates based on filled demand, yard tiers and the modeled budget. A standard-hull equivalent measures yard work. Capital programs compete for that capacity.');
}

function marketProgramDashboard(market, realm, month) {
  const snapshot = market.months[month - 1];
  const program = snapshot.programs?.[realm];
  const treasury = snapshot.realms[realm];
  const profile = market.profiles[realm];
  const config = marketScenarioDraft(market);
  const records = config.procurement_programs?.filter((item) => item.realm === realm) || [];
  const cards = (program?.orders || []).map((order) => {
    const army = order.kind === 'army';
    const complete = order.completed === order.quantity;
    return marketCard(order.name, statLine('Completed / ordered', economyNumber.format(order.completed) + ' / ' + economyNumber.format(order.quantity)),
      complete ? '' : army ? statLine('Recruits in training', economyNumber.format(order.in_training)) :
        statLine('Current hull work', order.work_months + ' of ' + order.required_work_months + ' work months'),
      order.yard ? statLine('Assigned yard', order.yard) : '',
      statLine('Treasury spent this month', tradeCash(order.monthly_spent)),
      statLine('Treasury spent to date', tradeCash(order.spent)),
      statLine('Monthly spending limit', tradeCash(order.monthly_budget)),
      statLine('Status', complete ? 'Complete' : order.limit ? cargoName(order.limit) : 'Funded work underway'));
  });
  return marketGrid(marketCard('Current forces and treasury',
    statLine('Standing troops plus graduates', economyNumber.format(profile.army + (program?.trained_additions || 0))),
    statLine('Starting fleet plus new ships', economyNumber.format(profile.warships + (program?.commissioned_additions || 0))),
    statLine('Month-end crown treasury', tradeCash(treasury.cash.crown)),
    statLine('Standing military payroll', tradeCash(treasury.ledger.standing_force_payroll_paid)),
    statLine('Upkeep paid for new forces', tradeCash(program?.upkeep_paid) + ' of ' + tradeCash(program?.upkeep_due))), ...cards) +
    marketGrid(marketCard('Queue a program',
      select('program-kind', 'Program type', programTypes, 'army'),
      field('program-quantity', 'Troop or hull count', 10000, 'number', 'min="1" step="1"'),
      field('program-month', 'First month', month, 'number', 'min="1" max="12" step="1"'),
      field('program-budget', 'Monthly budget (CU)', 2000000, 'number', 'min="1" step="1"'),
      btn('marketAddProgram', 'plus', 'Add to scenario draft', 'btn'),
      marketDashboard.message ? hint(esc(marketDashboard.message)) : ''),
    marketCard('Programs in the scenario draft',
      ...records.map((order) => row(statLine(order.name, economyNumber.format(order.quantity) + ' · ' + tradeCash(order.monthly_budget) + '/month'),
        btn('marketRemoveProgram', 'x', 'Remove ' + order.name, 'btn', '', order.id))),
      btn('marketDownloadPolicy', 'download', 'Download scenario draft', 'primary'),
      hint('Apply the draft with the Atlas builder to recalculate production, trade, and spending. A yard needs a berth, materials, and available treasury funds for each month of work.')));
}

function marketScenarioDraft(market) {
  if (!marketEdits.has(market)) marketEdits.set(market, structuredClone(market.scenario_config || {name: market.scenario, relations: [], policies: [], zones: [], realms: {}}));
  return marketEdits.get(market);
}

function marketRelationAt(config, a, b, month, last = 12) {
  const fits = (row) => ((row.a === a && row.b === b) || (row.a === b && row.b === a)) &&
    month >= (row.first_month || 1) && month <= (row.last_month || last);
  return config.relations?.findLast(fits);
}

function marketStanceAt(config, a, b, month, last = 12) {
  return marketRelationAt(config, a, b, month, last)?.stance || 'neutral';
}

function marketRelDialog(market, realm, summary, month) {
  const peers = tradeOrder(Object.keys(market.profiles).filter((r) => r !== realm).map((r) => [r, tradeName(r)]));
  const peer = peers.some(([id]) => id === marketDashboard.peer) ? marketDashboard.peer : peers[0][0];
  const config = marketScenarioDraft(market);
  const published = market.rules || {};
  const relation = marketRelationAt(published, realm, peer, month);
  const current = relation?.stance || 'neutral';
  const draft = marketStanceAt(config, realm, peer, month + (market.campaign_offset || 0), (config.campaign_years || 1) * 12);
  const pair = summary.counterparties[peer] || {};
  const activeTerms = (published.policies || []).filter((policy) =>
    ((policy.seller === peer && policy.buyer === realm) || (policy.seller === realm && policy.buyer === peer)) &&
    month >= (policy.first_month || 1) && month <= (policy.last_month || 12));
  const dates = row(field('policy-start', 'From month', month, 'number', 'min="1" max="12"'),
    field('policy-end', 'Through month', 12, 'number', 'min="1" max="12"'));
  const scenarios = [
    marketCard(tradeName(realm) + ' and ' + tradeName(peer),
      select('peer', 'Counterpart', peers, peer, 'data-market-report="peer"'),
      statLine('Relationship in active run', new Map(marketStances).get(current)),
      relation?.basis ? statLine('Basis', relation.basis) : '',
      relation?.public_note ? hint(esc(relation.public_note)) : '',
      ...activeTerms.map((policy) => hint(esc(tradeName(policy.seller) + ' → ' + tradeName(policy.buyer) + ' · ' +
        (policy.name || 'Directed trade terms') + (policy.commodities?.length ? ' · ' + policy.commodities.map(cargoName).join(', ') : '')))),
      statLine('Draft for this month', new Map(marketStances).get(draft)),
      statLine('Cargo ordered this year', tradeUnit(pair.inbound)), statLine('Cargo dispatched this year', tradeUnit(pair.outbound)),
      select('draft-stance', 'Draft bilateral stance', marketStances, draft), field('draft-score','Bilateral score (-10 to +10)',marketRelationAt(config,realm,peer,month+(market.campaign_offset||0),(config.campaign_years||1)*12)?.score||0,'number','min="-10" max="10" step="1"'), dates,
      btn('marketDraftRelation', 'handshake', 'Set relationship', 'btn', '', peer)),
    marketCard('Directed import policy',
      select('draft-good', 'Commodity', [['', 'All commodities'], ...tradeOrder(Object.keys(summary.goods).map((id) => [id, cargoName(id)]))], ''),
      select('draft-policy', 'Policy on purchases from counterpart', [['embargo', 'Embargo'], ['tariff', 'Tariff percentage'], ['preference', 'Preferred supplier'], ['quota', 'Monthly quota']], 'embargo'),
      field('draft-value', 'Tariff percent or quota tonnes', 10, 'number', 'min="0" step="any"'),
      btn('marketDraftPolicy', 'shield', 'Set import policy', 'btn', '', peer)),
    marketCard('Mobilization and shipping',
      field('draft-mobilization', 'Mobilization level, 0–100%', (config.realms?.[realm]?.mobilization || 0) * 100, 'number', 'min="0" max="100"'),
      btn('marketDraftMobilize', 'users', 'Set mobilization', 'btn', '', realm),
      select('draft-passage', 'Passage', market.passages.map((p) => [p.id, p.name]), market.passages[0]?.id),
      btn('marketDraftPassage', 'anchor', 'Close passage for selected months', 'btn'),
      field('draft-zone-name', 'Maritime area name', 'Restricted waters'),
      btn('marketDrawZone', 'scan', 'Mark closed waters on the map', 'btn')),
  ];
  const totals = [statLine('Relationship entries', String(config.relations?.length || 0)), statLine('Directed policies', String(config.policies?.length || 0)),
                  statLine('Disruptions and zones', String((config.disruptions?.length || 0) + (config.zones?.length || 0)))];
  return marketGrid(...scenarios) + marketCard('Scenario draft', ...totals,
    btn('marketDownloadPolicy', 'download', 'Download scenario draft', 'primary'),
    hint('Build with the downloaded scenario to recalculate shipments. The scenario selector above switches between completed runs.'),
    marketDashboard.message ? hint(esc(marketDashboard.message)) : '');
}

function marketMatrix(market, month) {
  const realms = tradeOrder(Object.keys(market.profiles).map((r) => [r, tradeName(r)]));
  const rules = marketScenarioDraft(market);
  const seen = [];
  for (const [a, name] of realms) {
    const cells = realms.map(([b, other]) => {
      if (a === b) return '<td></td>';
      const status = marketStanceAt(rules, a, b, month + (market.campaign_offset || 0), (rules.campaign_years || 1) * 12);
      const score=marketRelationAt(rules,a,b,month+(market.campaign_offset||0),(rules.campaign_years||1)*12)?.score||0;
      const label = name + ' and ' + other + ' ('+score+') ' + ' · ' + new Map(marketStances).get(status);
      return '<td><button type="button" data-act="marketPair" data-val="' + esc(a + '/' + b) + '" style="background:' + (score<0?'#c97868':score>0?'#69bca5':marketPalette[status]) +
        '" title="' + esc(label) + '" aria-label="' + esc(label) + '">'+score+'</button></td>';
    });
    seen.push('<tr><th scope="row">' + esc(name) + '</th>' + cells.join('') + '</tr>');
  }
  return row(...marketStances.map(([id, name]) => '<span class="row">' + swatch(marketPalette[id]) + esc(name) + '</span>')) +
    '<div class="market-table-scroll"><table class="market-matrix"><thead><tr><th scope="col">Realm</th>' +
    realms.map(([id, name]) => '<th scope="col" title="' + esc(name) + '">' + esc(id) + '</th>').join('') +
    '</tr></thead><tbody>' + seen.join('') + '</tbody></table></div>';
}

function openMarketDashboard() {
  const market = activeTradeMarket();
  const available = Object.keys(market.profiles);
  const realm = market.profiles[marketDashboard.realm] ? marketDashboard.realm : market.profiles['06A'] ? '06A' : available[0];
  marketDashboard.realm = realm;
  const month = Number(tradeState.month);
  const summary = marketSummary(market, realm);
  const reports = {overview: () => marketOverview(market, realm, summary, month), goods: () => marketGoodsDashboard(market, realm, summary, month),
                   industry: () => marketIndustryDashboard(market, realm, month), money: () => marketMoneyDashboard(summary, month), readiness: () => marketReadiness(market, realm),
                   programs: () => marketProgramDashboard(market, realm, month), campaign: () => campaignDashboard(market, realm, month), development:()=>developmentDashboard(market,realm,month),
                   relations: () => marketRelDialog(market, realm, summary, month), matrix: () => marketMatrix(market, month)};
  const control = (key, label, values, value) => select(key, label, values, value, 'data-market-report="' + key + '"');
  const heading = marketGrid(
    control('realm', 'Country', tradeOrder(available.map((id) => [id, tradeName(id)])), realm),
    control('month', 'Month', market.months.map((m) => [String(m.month), tradeMonthLabel(market.year, m.month)]), tradeState.month),
    market.campaign_year_list ? campaignYearControl(market) : control('scenario', 'Scenario', tradeCases().map((m, i) => [String(i), m.scenario]), tradeState.scenario));
  const visibleTabs = market.scenario_config?.balance_rules ? [...marketTabs.slice(0, 5), ['programs', 'Programs'], ...marketTabs.slice(5)] : marketTabs;
  if (market.campaign_year_list) visibleTabs.splice(1, 0, ['campaign', 'Economic policy']);
  if(market.scenario_config?.development_enabled)visibleTabs.splice(1,0,['development','Development']);
  if (!visibleTabs.some(([id]) => id === marketDashboard.tab)) marketDashboard.tab = 'overview';
  const tabs = '<div class="market-tabs">' + visibleTabs.map(([id, name]) =>
    btn('marketReportTab', null, name, id === marketDashboard.tab ? 'primary' : 'btn', '', id)).join('') + '</div>';
  dialog(tradeName(realm) + ' · ' + market.year + ' economy', heading + tabs + reports[marketDashboard.tab](), null, 'Close', true);
  $('modal').classList.add('market-report');
}

actions.marketOpen = (tab) => {
  marketDashboard.realm = tradeState.realm;
  marketDashboard.tab = tab || 'overview';
  marketDashboard.message = '';
  openMarketDashboard();
};
actions.marketReportTab = (tab) => { marketDashboard.tab = tab; marketDashboard.message = ''; openMarketDashboard(); };
actions.marketPair = (pair) => {
  [marketDashboard.realm, marketDashboard.peer] = pair.split('/');
  marketDashboard.tab = 'relations';
  openMarketDashboard();
};
actions.marketShowCommodity = (commodity) => {
  Object.assign(tradeState, {realm: marketDashboard.realm, commodity, tab: 'routes', selection: null, direction: '', port: '', passage: ''});
  $('modal').close();
  refreshTrade();
};

function marketInput(name) {
  return $('modal').querySelector('[name="' + name + '"]')?.value;
}

actions.marketAddProgram = () => {
  const realm = marketDashboard.realm;
  const kind = marketInput('program-kind');
  const quantity = Number(marketInput('program-quantity'));
  const start = Number(marketInput('program-month'));
  const monthly_budget = Number(marketInput('program-budget'));
  const max = kind === 'army' ? 2000000 : 100;
  if (!new Map(programTypes).has(kind) || !Number.isInteger(quantity) || quantity < 1 || quantity > max ||
    !Number.isInteger(start) || start < 1 || start > 12 || !Number.isFinite(monthly_budget) || monthly_budget < 1) {
    marketDashboard.message = 'Enter a quantity from 1 through ' + economyNumber.format(max) + ', a month from 1 through 12, and a positive budget.';
  } else {
    const market = activeTradeMarket();
    const first_month = start + (market.campaign_offset || 0);
    const orders = marketScenarioDraft(market).procurement_programs ??= [];
    let serial = orders.length + 1;
    while (orders.some((order) => order.id === realm + '-draft-' + serial)) serial++;
    orders.push({id: realm + '-draft-' + serial, realm, kind, quantity, first_month, monthly_budget,
      name: new Map(programTypes).get(kind) + ' ' + serial});
    marketDashboard.message = 'Program added to the scenario draft.';
  }
  openMarketDashboard();
};

actions.marketRemoveProgram = (id) => {
  const config = marketScenarioDraft(activeTradeMarket());
  config.procurement_programs = config.procurement_programs.filter((order) => order.id !== id);
  marketDashboard.message = 'Program removed from the scenario draft.';
  openMarketDashboard();
};

function addMarketDraft(update) {
  const first = Number(marketInput('policy-start'));
  const last = Number(marketInput('policy-end'));
  const r = marketDashboard.realm;
  if (!Number.isInteger(first) || !Number.isInteger(last) || first < 1 || last > 12 || first > last) {
    marketDashboard.message = 'Choose an ordered month range from 1 through 12.';
  } else {
    const market = activeTradeMarket();
    const offset = market.campaign_offset || 0;
    marketDashboard.message = update(marketScenarioDraft(market), r, first + offset, last + offset) || 'Saved in the scenario draft.';
  }
  openMarketDashboard();
}

actions.marketDraftRelation = (peer) => addMarketDraft((config, r, first, last) => {
  config.relations ??= [];
  const score=Number(marketInput('draft-score'));if(!Number.isInteger(score)||score < -10||score>10)return 'Score must be an integer between -10 and +10.';
  config.relations.push({a: r, b: peer, stance: marketInput('draft-stance'), score, first_month: first, last_month: last});
});
actions.marketDraftPolicy = (peer) => addMarketDraft((config, r, first, last) => {
  const value = Number(marketInput('draft-value'));
  if (!Number.isFinite(value) || value < 0) return 'Enter a valid tariff or quota.';
  const kind = marketInput('draft-policy');
  const c = marketInput('draft-good');
  const row = {seller: peer, buyer: r, first_month: first, last_month: last, name: 'Player import policy'};
  if (c) row.commodities = [c];
  if (kind === 'embargo') row.embargo = true;
  if (kind === 'tariff') row.tariff = value / 100;
  if (kind === 'quota') row.quota = value;
  if (kind === 'preference') row.preference = -.08;
  (config.policies ??= []).push(row);
});
actions.marketDraftMobilize = () => addMarketDraft((config, r, first, last) => {
  const value = Number(marketInput('draft-mobilization'));
  if (!Number.isFinite(value) || value < 0 || value > 100) return 'Enter a mobilization level between 0 and 100.';
  config.realms ??= {};
  config.realms[r] = {...config.realms[r], mobilization: value / 100, mobilization_month: first, mobilization_end: last};
});
actions.marketDraftPassage = () => addMarketDraft((config, r, first, last) => {
  const chosen = marketInput('draft-passage');
  if (!chosen) return 'Select an available passage.';
  (config.disruptions ??= []).push({first_month: first, last_month: last, close_passages: [chosen]});
});
actions.marketDrawZone = () => {
  const first = Number(marketInput('policy-start'));
  const last = Number(marketInput('policy-end'));
  if (!Number.isInteger(first) || !Number.isInteger(last) || first < 1 || last > 12 || first > last) {
    marketDashboard.message = 'Choose an ordered month range from 1 through 12.';
    openMarketDashboard();
    return;
  }
  const market = activeTradeMarket();
  const offset = market.campaign_offset || 0;
  marketZoneDraft = {market, first: null, first_month: first + offset, last_month: last + offset,
                     name: marketInput('draft-zone-name').trim().slice(0, 90) || 'Restricted waters'};
  $('modal').close();
  refreshTrade();
};
actions.marketCancelZone = () => { marketZoneDraft = null; refreshTrade(); };

function captureMarketZone(point, market) {
  if (!marketZoneDraft || marketZoneDraft.market !== market) return false;
  const corner = [Math.max(0, Math.min(market.width - .001, point[0])), Math.max(0, Math.min(market.height, point[1]))];
  if (!marketZoneDraft.first) {
    marketZoneDraft.first = corner;
    refreshTrade();
    return true;
  }
  const [x, y] = marketZoneDraft.first;
  const [xx, yy] = corner;
  if (Math.abs(x - xx) < 5 || Math.abs(y - yy) < 5) return true;
  const config = marketScenarioDraft(market);
  config.zones ??= [];
  let number = config.zones.length + 1;
  while (config.zones.some((zone) => zone.id === 'draft-zone-' + number)) number++;
  config.zones.push({id: 'draft-zone-' + number, name: marketZoneDraft.name, first_month: marketZoneDraft.first_month,
                     last_month: marketZoneDraft.last_month, points: [[x, y], [xx, y], [xx, yy], [x, yy]]});
  marketZoneDraft = null;
  marketDashboard.message = 'Marked the maritime area in the scenario draft.';
  refreshTrade();
  openMarketDashboard();
  return true;
}

actions.marketDownloadPolicy = () => {
  const config = structuredClone(marketScenarioDraft(activeTradeMarket()));
  config.name += ' · player draft';
  download(JSON.stringify(config, null, 2), 'Pacific Command - Market Scenario Draft.json');
  openMarketDashboard();
};

document.addEventListener('change', (event) => {
  const name = event.target.dataset?.marketReport;
  if (!name) return;
  if (name === 'month' || name === 'scenario') {
    tradeState[name] = event.target.value;
    tradeState.selection = null;
    if (name === 'scenario') { tradeState.port = ''; tradeState.passage = ''; marketZoneDraft = null; }
    renderUI();
  } else {
    marketDashboard[name] = event.target.value;
    if (name === 'realm') tradeState.realm = event.target.value;
  }
  openMarketDashboard();
  document.querySelector('[data-market-report="' + name + '"]')?.focus({preventScroll: true});
});
