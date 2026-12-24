import unittest
from types import SimpleNamespace
from collections import Counter
from warfighting_reform import fund,reserve,settle
import warfighting_reform as reform

class MockMarket:
    def __init__(self,stage=1):
        self.config={'warfighting_reform_stage':stage}
        self.profiles={'r':{'services_value_month':1000,'army':10,'warships':0,'tax_rate':.2}}
        self.procurement=SimpleNamespace(recruited=Counter(),commissioned=Counter())
        self.development=SimpleNamespace(deposits=Counter({'r':400}),public_loans=Counter({'r':750}))
        self.current_month=1;self.commodities=['goods'];self.prices={('r','goods'):2}
        self.cash=Counter({('r','bank'):500,('r','crown'):5,('r','households'):100,('r','estates_firms'):100,('r','merchants'):100})
    def needs(self,r,c,n):return (0,0,100)
    def transfer(self,month,category,src,dst,amount):
        amount=max(0,min(self.cash[src],amount));self.cash[src]-=amount;self.cash[dst]+=amount
        return amount

class ReformTests(unittest.TestCase):
    def test_funded_reserve_and_debt_ceiling(self):
        m=MockMarket();mo=SimpleNamespace(military_finance={});before=sum(m.cash.values())
        self.assertEqual(reserve(m,'r'),259)
        fund(m,mo,'r',1)
        self.assertEqual(m.development.public_loans['r'],800)
        self.assertEqual(mo.military_finance['r']['working_bond_draw'],50)
        self.assertEqual(sum(m.cash.values()),before)
        self.assertGreaterEqual(m.cash['r','bank'],140)
    def test_disabled_reserve(self):
        self.assertEqual(reserve(MockMarket(0),'r'),35)
    def test_priority_and_tax_cash_conservation(self):
        m=MockMarket();m.cash['r','crown']=80
        mo=SimpleNamespace(military_finance={})
        crown=('r','crown');hh=('r','households');firm=('r','estates_firms');mer=('r','merchants')
        specs=[('public_services',crown,mer,100),('commercial_wages',mer,hh,20),('household_services',hh,mer,100),('production_wages',firm,hh,20),('estate_and_private_income',firm,hh,0),('standing_force_payroll',crown,hh,40),('forces_procurement',crown,firm,50)]
        obligations=[[k,a,b,d,d] for k,a,b,d in specs]
        before=sum(m.cash.values());settle(m,mo,'r',100,100,obligations);v=mo.military_finance['r']
        self.assertEqual(v['standing_force_payroll_paid'],40)
        self.assertGreaterEqual(v['forces_procurement_paid'],40)
        self.assertLessEqual(v['forces_procurement_paid'],50)
        self.assertGreater(v['commercial_business_tax'],0)
        self.assertAlmostEqual(sum(m.cash.values()),before)
        self.assertTrue(all(q>=0 for q in m.cash.values()))

class Month(SimpleNamespace):
    def __init__(self):
        super().__init__(military_finance={},finance=Counter(),procurement_orders=Counter(),procurement_used=Counter(),arsenal_release=Counter(),goods={('r','goods'):{'use':(0,0,100)}},substitution_source=Counter())

def market(*features,policy='naval'):
    """One nation, one yard town and a small steel, machinery and machine-tool industry."""
    m=MockMarket();m.config.update(warfighting_features=features,industrial_policy={'r':policy})
    m.realms={'r':{}};m.arsenal=Counter();m.new_program=0;m.periods=120
    m.stocks=Counter();m.demand=Counter();m.anchor={'military':10,'refined':1,'steel':1};m.prices.update({('r',c):v for c,v in m.anchor.items()})
    m.procurement.yards={'r':[(5,'Port','y1'),(2,'Cove','y2')]};m.procurement.orders={'r':[]}
    m.economy={'industries':[dict(id='y1',realm_id='r',commodity='shipyard',capacity_index=24),dict(id='y2',realm_id='r',commodity='shipyard',capacity_index=3)]}
    m.plants={'r':[dict(commodity='machinery',potential_output_tonnes_year=100000)]}
    m.development.revenue=Counter({'r':1000});m.development.projects={'r':[]}
    m.development.opening_fx_credit={'r':10}
    return m

class FeatureTests(unittest.TestCase):
    def test_public_order_keeps_surplus_on_sale(self):
        m=market('exports');mo=Month();mo.procurement_orders['r','steel']=30
        self.assertEqual(reform.net_position(m,mo,('r','steel'),30,500,5),(0,470))
        self.assertEqual(reform.net_position(m,mo,('r','steel'),30,20,5),(30,0))
    def test_strategic_cargo_only_with_switch(self):
        self.assertGreater(reform.cargo_urgency(market('exports'),'steel'),0)
        self.assertEqual(reform.cargo_urgency(market('exports'),'cement'),0)
        self.assertEqual(reform.cargo_urgency(market(),'steel'),0)
    def test_berths_follow_yard_size_with_one_capital_berth(self):
        self.assertEqual(len(reform.berths(market(),'r')),2)
        rows=reform.berths(market('yards'),'r')
        self.assertEqual(len(rows),6);self.assertEqual(sum(y[0]==5 for y in rows),1)
    def test_yard_projects_need_affordable_minimum(self):
        m=market('yards');m.development.completed={'r':[]};m.development.new_id=0
        reform.plan_yards(m,4);self.assertEqual(m.development.projects['r'],[])
        m.development.revenue['r']=50e6;reform.plan_yards(m,4)
        self.assertEqual([(o['kind'],o['budget']) for o in m.development.projects['r']],[('heavy_slip',20e6)])
        reform.plan_yards(m,16);self.assertEqual(len(m.development.projects['r']),1)
    def test_heavy_slips_are_limited_by_strategy(self):
        m=market('yards',policy='agriculture');m.development.completed={'r':[]}
        self.assertTrue(reform.slip_wanted(m,'r'))
        m.development.completed['r']=[{'kind':'heavy_slip'}];self.assertFalse(reform.slip_wanted(m,'r'))
        m.config['industrial_policy']['r']='naval';self.assertTrue(reform.slip_wanted(m,'r'))
    def test_factory_growth_never_exceeds_payment(self):
        m=market('industry')
        self.assertEqual(reform.factory_growth(m,'r','machine_tools',1000,5000),600)
        self.assertEqual(reform.factory_growth(m,'r','machine_tools',1000,50),50)
        self.assertEqual(reform.factory_growth(m,'r','cement',1000,5000),120)
        self.assertEqual(reform.factory_growth(market(),'r','machine_tools',1000,5000),120)
    def test_investment_follows_full_lines(self):
        m=market('industry');m.global_pressure=Counter({'refined':.2});m.development.last={'r':{'use':{'refined':1.0,'machine_tools':.2}}}
        self.assertGreater(reform.investment_case(m,'r','refined',.5),.5)
        self.assertAlmostEqual(reform.investment_case(m,'r','machine_tools',.5),.1)
        self.assertEqual(reform.investment_case(m,'r','cement',.5),.5)
        m.config['warfighting_features']=();self.assertEqual(reform.investment_case(m,'r','machine_tools',.5),.5)
    def test_foreign_bonds_conserve_cash_and_avoid_rivals(self):
        m=market('foreign_bonds')
        for r in ('rich','rival'):
            m.profiles[r]=dict(m.profiles['r']);m.realms[r]={}
        m.cash['r','households']=0;m.cash['rich','households']=m.cash['rival','households']=1e5
        m.development.foreign_bonds=Counter()
        m.diplomacy=SimpleNamespace(stance=lambda a,b,n:'rival' if 'rival' in (a,b) else 'neutral',score=lambda a,b,n:-5 if 'rival' in (a,b) else 0)
        before=sum(m.cash.values());mo=Month()
        for n in range(1,60):reform.foreign_bonds(m,mo,n)
        self.assertAlmostEqual(sum(m.cash.values()),before,3)
        self.assertGreater(m.development.foreign_bonds['rich','r'],0);self.assertEqual(m.development.foreign_bonds['rival','r'],0)
        self.assertLessEqual(m.development.foreign_bonds['rich','r'],7000.001)
    def test_arsenal_purchase_and_wartime_release_conserve_goods(self):
        m=market('contracts');m.cash['r','crown']=5000;m.demand['r','military']=10;m.stocks['r','military']=50
        cash,goods=sum(m.cash.values()),50;mo=Month();reform.buy_arsenal(m,mo,1)
        held=m.arsenal['r','military'];self.assertGreater(held,0)
        self.assertAlmostEqual(held+m.stocks['r','military'],goods);self.assertAlmostEqual(sum(m.cash.values()),cash)
        self.assertAlmostEqual(mo.procurement_used['r','military'],held)
        m.stocks['r','military']=0;m.profiles['r']['mobilization']=0;reform.release_arsenal(m,mo,2)
        self.assertEqual(m.stocks['r','military'],0)
        m.profiles['r']['mobilization']=1;reform.release_arsenal(m,mo,2)
        self.assertAlmostEqual(m.stocks['r','military']+m.arsenal['r','military'],held);self.assertGreater(m.stocks['r','military'],0)
    def test_circulation_spreads_profit_without_new_cash(self):
        crown=('r','crown');hh=('r','households');firm=('r','estates_firms');mer=('r','merchants');taxes=[]
        for features in ((),('circulation',)):
            m=market(*features);m.cash.update({mer:2000,hh:2000,crown:1000});mo=Month();before=sum(m.cash.values())
            rows=[('household_services',hh,mer,620),('public_services',crown,mer,290),('commercial_wages',mer,hh,470),('production_wages',firm,hh,20),('estate_and_private_income',firm,hh,5),('standing_force_payroll',crown,hh,24),('forces_procurement',crown,firm,50)]
            _,_,levy=settle(m,mo,'r',100,1000,[[k,a,b,d,d] for k,a,b,d in rows])
            self.assertAlmostEqual(sum(m.cash.values()),before);self.assertTrue(all(q>=0 for q in m.cash.values()));taxes.append(levy)
        self.assertGreater(taxes[1],taxes[0])
    def test_programs_start_only_when_affordable(self):
        spec={'escort':{'months':7,'tier':2,'monthly_cost':950000,'monthly_goods':{'steel':260,'machinery':36}},'capital':{'months':39,'tier':5,'monthly_cost':3300000,'monthly_goods':{'steel':1450,'machinery':130}}}
        m=market('contracts','yards')
        for c in ('machinery','marine_engines','fabricated_steel'):m.prices['r',c]=1
        reform.plan_programs(m,4,spec);self.assertEqual(m.procurement.orders['r'],[])
        m.development.revenue['r']=60e6;reform.plan_programs(m,4,spec);kinds=Counter(o['kind'] for o in m.procurement.orders['r'])
        self.assertEqual(kinds['capital'],1);self.assertGreater(kinds['escort'],1);self.assertLessEqual(kinds['capital']+kinds['escort'],6)
if __name__=='__main__':unittest.main()
