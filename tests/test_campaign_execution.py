import copy
import math
import tempfile
import unittest
from pathlib import Path
from simulation import World,Ship,Torpedo,Division
from operations import Formation,Campaign,Battle
from officers import Officer
from geography import Board


class CampaignExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.template=World(77,11,6)

    def setUp(self):
        self.w=copy.deepcopy(self.template)
        self.w.ai_purchase_at=1e9

    def landing_force(self):
        w=self.w;w.board=Board(data={'seed':0,'land':[],'regions':[],'features':[]})
        target=next(i for i in w.islands if i.side not in ('Blue','Red') and i.naval)
        home=w.home_port('Red');home.ax,home.ay=500,300;target.ax,target.ay=550,300
        target.battery=50;target.garrison=10
        w.islands=[home,target]
        # A transport carries regiments now, not a quantity of marines, so
        # the force has to be given troops to put ashore.
        transport=Ship(10003,'Transport','AP','Red','Test',500,301,85)
        w.ships=[Ship(10001,'Heavy','CA','Red','Test',500,300,115),
                 Ship(10002,'Screen','DD','Red','Test',501,300,55),
                 transport]
        def regiment(ident,label):
            return Division(ident,label,'Infantry','Red',500,301,
                            regiments=[{'name':label,'men':1000.,'max':1000.}],
                            aboard=transport.id)
        w.infantry=[regiment(10101,'1st Regiment'),regiment(10102,'2nd Regiment')]
        transport.hold=[u.id for u in w.infantry]
        f=Formation(11000,'Landing group','Red','Task force',members=[s.id for s in w.ships],campaign=12000)
        c=Campaign(12000,'Red','Seize','Test landing',target=target.id,forces=[f.id],opened=w.time)
        w.formations=[f];w.campaigns=[c]
        w.contacts={side:{} for side in w.powers};w._entity_count=-1
        return f,c,target

    def test_departure_is_latched_through_bombardment_separation(self):
        f,c,target=self.landing_force();w=self.w
        w.run_campaigns('Red');self.assertIsNotNone(c.departed)
        self.assertEqual(c.phase,'Transit')
        w.ships[0].x=w.ships[1].x=545;w.ships[2].x=500
        self.assertFalse(w.landing_ready(f))
        w.time+=5;w.run_campaigns('Red')
        self.assertEqual(c.phase,'Bombardment');self.assertNotEqual(f.mission,'Assemble')
        target.battery=0;w.time+=5;w.run_campaigns('Red')
        self.assertEqual(c.phase,'Landing');self.assertEqual(w.ships[2].order,'Land marines')
        target.side='Red';w.run_campaigns('Red');self.assertEqual(c.state,'Won')

    def test_understrength_operation_actually_stages(self):
        f,c,target=self.landing_force();w=self.w
        w.ships[1].hp=0;w.run_campaigns('Red')
        self.assertIsNone(c.departed);self.assertEqual(c.state,'Forming')
        self.assertEqual(w.ships[2].order,'Move')
        self.assertNotEqual(w.ships[0].target,target.id)

    def test_support_can_come_from_another_formation(self):
        f,c,_=self.landing_force();w=self.w
        f.members.remove(10002)
        other=Formation(11001,'Support','Red','Task force',members=[10002],campaign=c.id)
        w.formations.append(other);c.forces.append(other.id)
        w.run_campaigns('Red');self.assertIsNotNone(c.departed)

    def test_stalled_landing_records_reason_and_regroups(self):
        f,c,target=self.landing_force();w=self.w
        w.run_campaigns('Red');w.time+=1441;w.run_campaigns('Red')
        self.assertIsNone(c.departed);self.assertEqual(c.metrics['regroups'],1)
        self.assertTrue(any(k=='campaign_stalled' for _,k,_ in w.chronicle.events))

    def test_two_orphans_reconstitute_without_touching_manual_force(self):
        f,c,target=self.landing_force();w=self.w
        w.campaigns=[];w.ships=w.ships[:2]
        f.members=[10001];f.campaign=None
        other=Formation(11001,'Other','Red','Task force',members=[10002])
        w.formations.append(other)
        w.reconstitute_forces('Red');w.ai_organise('Red')
        self.assertIs(w.formation_for(10001),w.formation_for(10002))
        manual=Formation(11002,'Manual','Blue','Task force',members=[10001],auto=False)
        w.ships[0].side='Blue';w.formations=[manual]
        w.reconstitute_forces('Blue');self.assertIn(10001,manual.members)

    def test_torpedo_credits_dead_launcher_and_original_officer(self):
        f,c,_=self.landing_force();w=self.w
        launcher=w.ships[1];launcher.hp=0
        officer=Officer(13000,'Test','Captain','Captain','Red',status='Killed')
        w.officers=[officer]
        victim=Ship(10004,'Enemy','CA','Blue','',510,300,10)
        w.ships.append(victim);w._entity_count=-1
        w.torpedoes=[Torpedo('Red',509.825,300,1,0,owner=launcher.name,
                           owner_id=launcher.id,owner_kind='DD',officer_ids=[officer.id])]
        w.update_torpedoes(.25)
        self.assertEqual(officer.damage,10);self.assertEqual(officer.kills,1)
        self.assertEqual(w.chronicle.dossiers[launcher.id]['damage_dealt'],10)
        duel=next(v for v in w.chronicle.duels.values() if v['weapon']=='torpedo')
        self.assertEqual(duel['attacker_side'],'Red')

    def test_arrived_merchant_is_not_reported_sunk_after_removal(self):
        w=self.w;base=w.home_port('Blue')
        ship=Ship(10001,'Arriver','AK','Blue','',*base.anchor,70,convoy=True,convoy_destination=base.id)
        w.ships.append(ship);w._entity_count=-1
        b=Battle(11000,'Battle test',*base.anchor,w.time,w.time,participants=[ship.id],
                 forces={str(ship.id):{'name':ship.name,'type':'Cargo transport','side':'Blue','health':80}})
        w.battles=[b];w.resolve_convoy(ship,True);w.ships.remove(ship);w.finish_battle(b)
        self.assertEqual(b.final_states[str(ship.id)]['status'],'Delivered / escaped')
        self.assertEqual(b.final_states[str(ship.id)]['health'],70)

    def test_loss_has_one_canonical_battle(self):
        f,c,_=self.landing_force();w=self.w;s=w.ships[0]
        w.battles=[Battle(i,'Battle',500,300,w.time,w.time+i,participants=[s.id]) for i in (12001,12002)]
        w.record_loss(s,'combat damage')
        self.assertEqual(sum(len(b.losses) for b in w.battles),1)
        self.assertEqual(w.losses[-1]['event_id'],f'loss:{s.id}')

    def test_repair_does_not_erase_recorded_battle_damage(self):
        f,c,_=self.landing_force();w=self.w;a,v=w.ships[:2];v.side='Blue'
        w.commit(a,v);w.damage(v,20,a.name,'gunfire',a);v.hp=v.max_hp
        b=w.battles[-1];w.finish_battle(b)
        self.assertEqual(b.damage['Blue'],20)
        self.assertEqual(b.result,'Red tactical advantage')

    def test_escort_success_requires_delivery(self):
        w=self.w;c=Campaign(12000,'Blue','Escort','Test',opened=w.time-1000)
        w.campaigns=[c];w.review_campaign(c,{'exposed':[]})
        self.assertNotEqual(c.state,'Won')
        c.metrics['deliveries']=1;w.review_campaign(c,{'exposed':[]})
        self.assertEqual(c.state,'Won')

    def test_recent_headquarters_threat_assigns_local_reserve(self):
        f,c,_=self.landing_force();w=self.w
        f.members=f.members[:2];w.campaigns=[];f.campaign=None
        base=w.home_port('Red');w.contacts['Red'][99000]=[520,300,w.time,'CA',115]
        w.defend_threatened_ports('Red')
        defence=next(c for c in w.campaigns if c.kind=='Defend')
        self.assertEqual(defence.target,base.id);self.assertIn(f.id,defence.forces)

    def test_plan_prioritizes_iron_exports(self):
        w=self.w;side='Red';home=w.home_port(side)
        port=next(i for i in w.islands if i.side==side and i.naval and i is not home)
        for i in w.islands:i.trade_at=1e9
        port.trade_at=0;port.convoy_wait=0;port.exports=[{'resource':'Rice'},{'resource':'Iron'}]
        port.export_turn=0;port.resource='Rice';w.stock[side]['Iron']=0
        w.procurement_plan[side]={'item':'CA','until':w.time+1000}
        calls=[];w.sail_convoy=lambda *a,**k:calls.append(k) or True
        w.tick_trade();self.assertEqual(calls[0]['material'],'Iron')

    def test_new_operation_state_round_trips(self):
        w=self.w;c=Campaign(12000,'Red','Seize','Test',phase='Bombardment',departed=w.time,
                           progress=[10,30,0],progress_at=w.time,metrics={'deliveries':1})
        w.campaigns=[c];w.procurement_plan={'Red':{'item':'CA','until':w.time+100}}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'save.json';w.save(p);loaded=World.load(p)
        self.assertEqual(loaded.campaigns[0].phase,'Bombardment')
        self.assertEqual(loaded.procurement_plan,w.procurement_plan)

    def limited_iron_navy(self):
        w=self.w;chosen=[]
        # Three transports, not one. Lift is a floor in `buy_hulls` —
        # a navy under `TRANSPORTS` orders a troopship before it
        # considers anything else — so a fixture left short of lift
        # never reaches the iron reservation this is about.
        for kind,count in [('CL',2),('DD',2),('AP',3)]:
            chosen.extend([s for s in w.ships if s.side=='Red' and s.kind==kind][:count])
        w.ships=chosen;w.build_queue=[];w._entity_count=-1
        for s in chosen:s.hp=s.max_hp;s.ammo=100;s.order='Hold'
        w.money['Red']=100000;w.stock['Red']={k:100000 for k in w.stock['Red']}
        w.stock['Red']['Iron']=w.material_bill('Red','CA')['Iron']-1
        base=w.home_port('Red');base.exports=[{'resource':'Iron'}]
        return w

    # One staff's programme is the subject here, so it is run on its own.
    # `ai_purchase` now walks all thirteen, and `limited_iron_navy` has
    # emptied the sector of every hull but Red's five — so every other
    # country reads as a navy that has lost everything and queues a
    # cruiser, which is correct of it and nothing to do with this test.
    def test_iron_reservation_produces_cruiser_instead_of_endless_destroyers(self):
        w=self.limited_iron_navy();before=w.stock['Red']['Iron']
        w.buy_hulls('Red')
        self.assertEqual(w.procurement_plan['Red']['item'],'CA')
        self.assertEqual(w.stock['Red']['Iron'],before)
        self.assertFalse(w.build_queue)
        w.stock['Red']['Iron']+=1;w.buy_hulls('Red')
        self.assertIn('CA',[q['item'] for q in w.build_queue])

    def test_reservation_expires_instead_of_paralyzing_construction(self):
        w=self.limited_iron_navy();w.buy_hulls('Red')
        w.time=w.procurement_plan['Red']['until']+1;w.buy_hulls('Red')
        self.assertTrue(w.build_queue)
        self.assertGreater(w.procurement_plan['Red'].get('retry_at',0),w.time)

    def test_unseen_port_estimate_does_not_read_hidden_damage(self):
        w=self.w;port=w.home_port('Blue');w.port_intel['Red'].pop(port.id,None)
        first=w.estimated_port_defence('Red',port)
        port.battery=0;port.garrison=0
        self.assertEqual(w.estimated_port_defence('Red',port),first)
        w.port_intel['Red'][port.id]={'time':w.time,'battery':0,'garrison':0}
        self.assertEqual(w.estimated_port_defence('Red',port),0)

    def test_transport_waits_while_detached_guns_are_fighting(self):
        f,c,target=self.landing_force();w=self.w
        w.start_operation(c,[f]);f.members=[10003]
        w.step_seize(c,[f])
        self.assertEqual(w.ships[2].order,'Move')
        self.assertNotEqual(w.ships[2].order,'Land marines')

    def test_removed_launcher_keeps_identity_on_torpedo_hit(self):
        f,c,_=self.landing_force();w=self.w
        victim=w.ships[0];victim.side='Blue';victim.hp=1
        w.torpedoes=[Torpedo('Red',victim.x-.175,victim.y,1,0,owner='Gone',
                           owner_id=99001,owner_kind='DD',officer_ids=[])]
        w.update_torpedoes(.25)
        self.assertGreater(w.chronicle.dossiers[99001]['damage_dealt'],0)
        self.assertEqual(w.chronicle.dossiers[99001]['side'],'Red')
        self.assertEqual(w.chronicle.dossiers[99001]['kills'][0]['victim'],victim.name)

    def test_adequate_landing_package_leaves_a_reserve(self):
        f,c,_=self.landing_force();w=self.w
        reserve_ships=[Ship(10004,'Reserve 1','CA','Red','Test',500,305,115),
                       Ship(10005,'Reserve 2','DD','Red','Test',501,305,55)]
        w.ships.extend(reserve_ships);w._entity_count=-1
        reserve=Formation(11001,'Reserve','Red','Task force',members=[s.id for s in reserve_ships])
        w.formations.append(reserve);w.allocate('Red')
        self.assertEqual(c.forces,[f.id]);self.assertIsNone(reserve.campaign)

    def test_split_committed_package_is_not_dismantled(self):
        f,c,_=self.landing_force();w=self.w
        f.members.remove(10002)
        other=Formation(11001,'Support','Red','Task force',members=[10002],campaign=c.id)
        w.formations.append(other);c.forces.append(other.id)
        w.start_operation(c,[f,other]);w.reconstitute_forces('Red')
        self.assertEqual(other.members,[10002]);self.assertIn(10003,f.members)

    def test_actual_simulation_completes_an_unopposed_landing(self):
        f,c,target=self.landing_force();w=self.w
        w.islands.append(copy.deepcopy(self.template.home_port('Blue')))
        blue=copy.deepcopy(next(s for s in self.template.ships if s.side=='Blue'))
        blue.x,blue.y=100,100;blue.order='Hold';blue.formation=None
        w.ships.append(blue);w._entity_count=-1
        target.battery=0
        w.step(2400)
        self.assertEqual(target.side,'Red',str((w.time,target.capture,c.phase,c.note,
                         [(s.name,s.order,round(s.x),round(s.y)) for s in w.ships])))
        self.assertEqual(c.state,'Won')


if __name__=='__main__':unittest.main()
