const campaignImportModes = [['essentials', 'Protect essentials'], ['industry', 'Keep industry supplied'], ['open', 'Open commercial imports']];
const campaignRepaymentModes = [['reserves', 'Rebuild reserves first'], ['steady', 'Steady repayment'], ['accelerated', 'Faster repayment'],
  ['restructured', 'Longer schedule with higher interest']];

function campaignCapacity(month, id, kind) {
  const gain = kind === 'yard' ? .18 : .22;
  const completed = Object.values(month.investments || {}).flat().filter((order) =>
    order.target === id && order.kind === kind && order.completion_month && order.completion_month < month.period).length;
  return 1 + Math.min(.40, completed * gain);
}

function campaignYearControl(market) {
  return select('campaign-year', 'Campaign year', market.campaign_year_list.map((year) => [String(year), String(year)]),
    String(market.year), 'data-campaign-year');
}

document.addEventListener('change', (event) => {
  if (!event.target.matches('[data-campaign-year]')) return;
  const year = Number(event.target.value);
  const market = activeTradeMarket();
  if (market.campaign_year_list.includes(year) && year !== market.year) {
    const realm = $('modal').open && marketDashboard.realm ? marketDashboard.realm : tradeState.realm;
    const location = new URL('../' + year + '/Atlas%20-%20Pacific%20Command%20Markets.html', window.location.href);
    if (realm) location.searchParams.set('realm', realm);
    location.searchParams.set('month', tradeState.month);
    window.location.href = location.href;
  }
});

function campaignSites(market, realm) {
  const ports = market.ports.filter((p) => p.realm === realm).map((p) => ['port|' + p.id, p.name + ' · berth capacity']);
  const works = world.economy.industries.filter((p) => p.realm_id === realm && ['machinery', 'shipyard'].includes(p.commodity))
    .map((p) => [((p.commodity === 'machinery') ? 'factory|' : 'yard|') + p.id,
      p.city + (p.commodity === 'machinery' ? ' · machinery works' : ' · yard productivity')]);
  return tradeOrder([...ports, ...works]);
}

function campaignDashboard(market, realm, month) {
  const snapshot = market.months[month - 1];
  const account = snapshot.realms[realm];
  const rule = snapshot.economic_controls[realm];
  const sites = campaignSites(market, realm);
  const config = marketScenarioDraft(market);
  const drafts = config.investment_programs?.filter((p) => p.realm === realm) || [];
  const imports = new Map(campaignImportModes);
  const repayment = new Map(campaignRepaymentModes);
  const first = (market.campaign_offset || 0) + month;
  const latest = config.economic_policies?.findLast((row) => row.realm === realm && row.first_month <= first && (row.last_month ?? Infinity) >= first);
  const projects = (snapshot.investments[realm] || []).map((order) => marketCard(order.name,
    statLine('Funded work', order.work_months + ' of ' + order.required_work_months + ' months'),
    statLine('Treasury spent to date', tradeCash(order.spent)),
    statLine('Status', order.limit ? cargoName(order.limit) : 'Funded work underway')));
  return marketGrid(marketCard('Foreign purchasing power',
    statLine('Foreign reserves', tradeCash(account.foreign_reserves)),
    statLine('Trade credit used', tradeCash(account.debt) + ' of ' + tradeCash(market.profiles[realm].credit_limit)),
    statLine('Reserved for essentials', tradeCash(rule.protected_fx)),
    statLine('Principal repaid this month', tradeCash(rule.principal))),
  marketCard('Import payments this month', statLine('Essentials', tradeCash(rule.essential_spending)),
    statLine('Industrial inputs', tradeCash(rule.industrial_spending)),
    statLine('Discretionary goods', tradeCash(rule.discretionary_spending)),
    statLine('Active import policy', imports.get(rule.imports)), statLine('Active repayment policy', repayment.get(rule.repayment))),
  marketCard('Change policy from ' + tradeMonthLabel(market.year, month) + ' ' + market.year,
    select('campaign-imports', 'Import priority', campaignImportModes, latest?.imports || rule.imports),
    select('campaign-repayment', 'Debt repayment', campaignRepaymentModes, latest?.repayment || rule.repayment),
    btn('campaignSavePolicy', 'landmark', 'Save economic policy', 'btn')),
  ...projects) + marketGrid(marketCard('Invest from ' + tradeMonthLabel(market.year, month) + ' ' + market.year,
    sites.length ? select('campaign-site', 'Site to improve', sites, sites[0][0]) : hint('This realm has no eligible mapped investment sites.'),
    sites.length ? field('campaign-budget', 'Monthly treasury budget (CU)', 1000000, 'number', 'min="1" step="1"') : '',
    sites.length ? btn('campaignAddInvestment', 'plus', 'Queue investment', 'btn') : '',
    statLine('Month-end crown treasury', tradeCash(account.cash.crown))),
  marketCard('Campaign draft', ...drafts.map((item) => row(statLine(item.name, tradeCash(item.monthly_budget) + '/month'),
    btn('campaignRemoveInvestment', 'x', 'Remove ' + item.name, 'btn', '', item.id))),
    btn('marketDownloadPolicy', 'download', 'Download scenario draft', 'primary'),
    '<p><a href="../Campaign%20Overview.html">See the ten-year overview</a></p>',
    marketDashboard.message ? hint(esc(marketDashboard.message)) : '',
    hint('The draft applies when the campaign is rebuilt. Download it before changing years.')));
}

actions.campaignSavePolicy = () => {
  const market = activeTradeMarket();
  const config = marketScenarioDraft(market);
  const first_month = market.campaign_offset + Number(tradeState.month);
  const imports = marketInput('campaign-imports');
  const repayment = marketInput('campaign-repayment');
  if (!new Map(campaignImportModes).has(imports) || !new Map(campaignRepaymentModes).has(repayment)) return;
  (config.economic_policies ??= []).push({realm: marketDashboard.realm, first_month, imports, repayment});
  marketDashboard.message = 'Economic policy saved in the scenario draft.';
  openMarketDashboard();
};

actions.campaignAddInvestment = () => {
  const market = activeTradeMarket();
  const realm = marketDashboard.realm;
  const target = marketInput('campaign-site');
  const label = new Map(campaignSites(market, realm)).get(target);
  const monthly_budget = Number(marketInput('campaign-budget'));
  if (!label || !Number.isFinite(monthly_budget) || monthly_budget < 1) {
    marketDashboard.message = 'Choose a site and enter a positive budget.';
  } else {
    const programs = marketScenarioDraft(market).investment_programs ??= [];
    const [kind, site] = target.split('|');
    let serial = programs.length + 1;
    while (programs.some((row) => row.id === realm + '-investment-' + serial)) serial++;
    const first_month = market.campaign_offset + Number(tradeState.month);
    programs.push({id: realm + '-investment-' + serial, realm, kind, site, first_month, monthly_budget, name: label});
    marketDashboard.message = 'Investment added to the scenario draft.';
  }
  openMarketDashboard();
};

actions.campaignRemoveInvestment = (id) => {
  const draft = marketScenarioDraft(activeTradeMarket());
  draft.investment_programs = draft.investment_programs.filter((row) => row.id !== id);
  marketDashboard.message = 'Investment removed from the scenario draft.';
  openMarketDashboard();
};
const developmentKinds=[['factory','Factory / industrial line'],['port','Port expansion'],['merchant','Merchant fleet'],['yard','Shipyard equipment'],['rail','Rail and internal freight'],['power','Electricity'],['storage','Strategic storage'],['farm','Agricultural development'],['housing','Housing'],['education','Schools and training'],['health','Healthcare'],['sanitation','Sanitation'],['research','Research'],['service_cap','Commercial services']];
function developmentDashboard(market,realm,month){
 const f=market.months[month-1].realms[realm],d=f.development||{},bank=f.bank||{},p=market.profiles[realm],draft=marketScenarioDraft(market);const pc=Number(d.population)||p.population;
 const real=market.months.reduce((a,x)=>a+(x.realms[realm].real_gdp||0),0);const projects=(f.growth_projects||[]).map(o=>marketCard((o.kind+(o.commodity?' · '+cargoName(o.commodity):'')).replaceAll('_',' '),statLine('Location',o.site||'National program'),statLine('State',o.state),statLine('Funded work',`${o.months-o.remaining}/${o.months}`),statLine('Spent',tradeCash(o.spent))));
 return marketGrid(marketCard('Production and people',statLine('Annual real GDP',tradeCash(real)),statLine('Real GDP per capita',tradeCash(real/pc)),statLine('Population',Math.round(pc).toLocaleString()),statLine('Urban residents',Math.round(pc*d.urban).toLocaleString()),statLine('Births during campaign',Math.round(d.births||0).toLocaleString()),statLine('Deaths during campaign',Math.round(d.deaths||0).toLocaleString()),statLine('Net migration',Math.round(d.migration||0).toLocaleString())),marketCard('Development indices',...['education','health','sanitation','research','power','rail','housing'].map(k=>statLine(k,Math.round(100*(d[k]||0))+'%')),statLine('Productivity / opening',Number(d.productivity||1).toFixed(3)),statLine('Cumulative investment',tradeCash(d.investment))),marketCard('Commercial banking',statLine('Cash reserves',tradeCash(bank.cash)),statLine('Deposits',tradeCash(bank.deposits)),statLine('Private loans',tradeCash(bank.loans)),statLine('Public bond debt',tradeCash(d.public_debt)),statLine('Foreign project debt',tradeCash(bank.foreign_project_debt))),marketCard('Monthly services',...Object.entries(f.service_sectors||{}).map(([k,v])=>statLine(k.replaceAll('_',' '),tradeCash(v)))),...projects,marketCard('New development program',select('growth-kind','Project type',developmentKinds,'factory'),select('growth-good','Factory product',tradeOrder(Object.keys(world.economy.catalog).filter(k=>world.economy.catalog[k].category==='Manufactured'&&k!=='shipyard').map(k=>[k,cargoName(k)])),'machinery'),field('growth-budget','Total appropriation (CU)',1000000,'number','min="1"'),field('growth-months','Funded work months',6,'number','min="1" max="36"'),select('growth-finance','Public finance',[['cash','Treasury cash'],['bond','Allow domestic bond borrowing']],'cash'),btn('growthAdd','plus','Queue development project','btn'),btn('marketDownloadPolicy','download','Download scenario draft','primary'),hint('Changes take effect when the scenario is rebuilt.')),...(draft.development_orders||[]).filter(x=>x.realm===realm).map(o=>marketCard('Draft: '+o.kind,statLine('Budget',tradeCash(o.budget)),statLine('Starts','Campaign month '+o.first_month))));
}
actions.growthAdd=()=>{const m=activeTradeMarket(),d=marketScenarioDraft(m),kind=marketInput('growth-kind'),budget=Number(marketInput('growth-budget')),months=Number(marketInput('growth-months'));if(!Number.isFinite(budget)||budget<=0||!Number.isInteger(months)||months<1||months>36)return;(d.development_orders??=[]).push({realm:marketDashboard.realm,kind,commodity:kind==='factory'?marketInput('growth-good'):null,budget,months,first_month:(m.campaign_offset||0)+Number(tradeState.month),bond_finance:marketInput('growth-finance')==='bond'});openMarketDashboard();};
