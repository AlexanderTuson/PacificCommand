import json
import tempfile
import unittest
from pathlib import Path
from simulation import World, CATALOG, INCOME
from nations import NATIONS, CLASS_ROOTS, class_names, nation


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.w=World(101,20)
        self.w.ai_timer=99999
        self.w.ai_purchase_at=99999
        self.base=self.w.home_port('Blue')

    def test_the_opening_establishment(self):
        """What the two belligerents sail with, which is the same thing."""
        from collections import Counter
        w=self.w
        counts={}
        for side in ('Blue','Red'):
            counts[side]=Counter(s.kind for s in w.ships
                                 if s.side==side and not s.convoy)
        self.assertNotIn('AK',[q for q in CATALOG if CATALOG[q][2]=='Ships'])
        self.assertEqual(counts['Blue']['AK'],0)
        self.assertEqual(w.naval_band('Blue'),w.naval_band('Red'))
        self.assertEqual(w.naval_band('Blue'),w.naval_band('Marudu'))
        for side in w.powers:
            with self.subTest(side):
                mine=Counter(s.kind for s in w.ships
                             if s.side==side and not s.convoy)
                self.assertEqual(mine['BB'],1,'every realm gets one capital ship')
                self.assertEqual(mine['AP'],w.TRANSPORTS,'every realm gets lift')
                self.assertEqual(mine['AK'],0)
                for kind,(lo,hi) in w.naval_band(side).items():
                    self.assertGreaterEqual(mine[kind],lo)
                    self.assertLessEqual(mine[kind],hi)
        # And no task force is left empty by the dealing.
        for f in w.formations:
            if f.kind=='Task force':
                self.assertTrue(w.members(f),f.name)
        # And the trade still sails: those hulls are chartered, not built.
        w.step(2*1440)
        self.assertTrue([s for s in w.ships if s.convoy and s.kind=='AK'])

    def test_the_belligerents_open_on_equal_terms(self):
        w=self.w
        self.assertEqual(sum(i.side=='Blue' and i.naval for i in w.islands),w.HOME_PORTS)
        self.assertEqual(sum(i.side=='Red' and i.naval for i in w.islands),w.HOME_PORTS)
        self.assertGreater(sum(i.side not in ('Blue','Red') for i in w.islands),6)
        lands={l['id']:l for l in w.board.land}
        self.assertTrue(all(lands[i.geo_id]['name']=='Belitung Island'
                            for i in w.islands if i.side=='Blue'))
        self.assertTrue(all(lands[i.geo_id]['name']=='Negros Island'
                            for i in w.islands if i.side=='Red'))
        self.assertEqual(w.naval_band('Blue'),w.naval_band('Red'))
        self.assertEqual(w.army_band('Blue'),w.army_band('Red'))
        self.assertEqual(w.planes,[])
        self.assertEqual(w.powers['Blue'].scale,w.powers['Red'].scale)
        w.step(60)
        rate=INCOME*60*w.powers['Blue'].scale
        self.assertAlmostEqual(w.money['Blue'],1200+rate)
        self.assertAlmostEqual(w.money['Red'],1200+rate)
        small=min(w.powers.values(),key=lambda p:p.scale)
        self.assertAlmostEqual(w.money[small.key],
                               round(1200.0*small.scale)+INCOME*60*small.scale)

    def test_both_sides_open_with_the_same_harbours(self):
        from simulation import PORT_MIN_BUILD
        for seed in (0, 7, 23):
            w=World(seed,seed+3,seed+5)
            levels={side:sorted((i.level for i in w.islands
                                 if i.side==side and not i.landlocked),
                                reverse=True)
                    for side in ('Blue','Red')}
            self.assertEqual(levels['Blue'],levels['Red'],
                             f'seed {seed} deals the sides different harbours')
            self.assertEqual(levels['Blue'],sorted(w.HOME_PORT_LADDER,reverse=True))
            for side in ('Blue','Red'):
                hq=w.home_port(side)
                self.assertIsNotNone(hq,f'{side} has no port to build at')
                self.assertGreaterEqual(hq.level,PORT_MIN_BUILD,
                                        f'{side} cannot build a warship anywhere')

    def test_a_bought_harbour_improvement_sits_above_the_opening_rating(self):
        w=self.w
        hq=next(i for i in w.islands if i.side=='Blue' and i.main)
        was=hq.level
        hq.port+=1
        w.grade_ports()
        self.assertEqual(hq.level,was+1)
        w.grade_ports()
        self.assertEqual(hq.level,was+1,'the improvement was lost on a regrade')

    def test_forty_nations_and_distinct_random_opponent(self):
        self.assertEqual(len(NATIONS),40)
        opponents=set()
        for n in range(40):
            w=World(n,n)
            self.assertNotEqual(w.nations['Red'],n)
            first=w.ships[0]
            self.assertEqual(first.kind,'BB')
            self.assertIn(first.name,class_names(n,'BB'))
            self.assertIn(first.name,CLASS_ROOTS[n]['BB'].split(','))
            self.assertEqual(next(i.name for i in w.islands if i.main and i.side=='Blue'),nation(n)['port'])
            opponents.add(w.nations['Red'])
        self.assertGreater(len(opponents),10)

    def test_production_deducts_money_and_delivers_to_selected_base(self):
        w=self.w
        ok,_=w.purchase('Blue',self.base.id,'DD');self.assertTrue(ok)
        self.assertEqual(w.money['Blue'],800)
        w.convoy_at={side:10**9 for side in w.powers}
        fighting=lambda:[s for s in w.ships if not s.convoy]
        before=fighting()
        w.step(CATALOG['DD'][1]-.25)
        self.assertEqual(len(fighting()),len(before))
        w.step(.25)
        after=fighting()
        self.assertEqual(len(after),len(before)+1)
        delivered=next(s for s in after if s not in before)
        self.assertEqual(delivered.kind,'DD')
        # Delivered alongside the base; the exact berth is whatever water is free.
        import math
        self.assertLess(math.dist([delivered.x,delivered.y],self.base.anchor),12)


    def test_production_validation_and_cancel_refund(self):
        w=self.w
        enemy=next(i for i in w.islands if i.side=='Red')
        self.assertFalse(w.purchase('Blue',enemy.id,'DD')[0])
        self.assertFalse(w.purchase('Blue',self.base.id,'CV')[0])
        self.assertEqual(w.money['Blue'],1200)
        w.purchase('Blue',self.base.id,'DD')
        q=w.build_queue[-1]
        self.assertFalse(w.cancel_build(q['id'],'Red'))
        self.assertTrue(w.cancel_build(q['id'],'Blue'))
        self.assertEqual(w.money['Blue'],1200)
        self.assertFalse(w.build_queue)


    def test_repair_order_restores_ship_at_specified_port(self):
        w=self.w;s=w.ships[0]
        s.x,s.y=self.base.anchor
        s.hp-=20;s.engine=.8;s.fire=5;s.flooding=3
        # The whole fleet draws on the same stock, so stock the yard for the test.
        self.base.supplies=5000
        w.order_ships([s.id],'Repair',target=self.base.id)
        # Dockyard work now runs in days rather than minutes.
        w.step(4*1440)
        self.assertAlmostEqual(s.hp,s.max_hp)
        self.assertEqual(s.engine,1)
        self.assertEqual(s.fire,0)
        self.assertEqual(s.flooding,0)
        self.assertEqual(s.order,'Hold')

    def test_losses_count_once_and_have_time_and_types(self):
        w=self.w;s=next(s for s in w.ships if s.side=='Red' and s.kind=='DD')
        w.damage(s,999);w.damage(s,999);w.record_loss(s,'duplicate')
        self.assertEqual(w.loss_counts('Red')['Destroyer'],1)
        entry=next(e for e in w.losses if e['id']==s.id)
        self.assertEqual(entry['time'],w.time)

    def test_every_staff_pays_the_price_you_pay(self):
        """List price, for all thirteen."""
        w=self.w;w.ai_purchase_at=w.time
        for side in list(w.powers)[:5]:
            victim=next((s for s in w.ships
                         if s.side==side and s.alive and not s.convoy),None)
            if victim is not None:w.record_loss(victim,'test')
        w.economy(0)
        self.assertTrue(w.build_queue,'no staff in the sector ordered anything')
        for q in w.build_queue:
            with self.subTest(side=q['side'],item=q['item']):
                self.assertEqual(q['cost'],round(CATALOG[q['item']][0]))
        self.assertFalse(w.difficulty,'the handicap is gone, not merely unused')
        self.assertEqual(w.money['Red'],1200-sum(q['cost'] for q in w.build_queue if q['side']=='Red'))

    def test_extended_save_round_trip_and_legacy_import(self):
        w=self.w;w.purchase('Blue',self.base.id,'CL')
        w.record_loss(w.ships[-1],'combat damage')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json';w.save(path)
            loaded=World.load(path)
            self.assertEqual(loaded.money,w.money)
            self.assertEqual(loaded.build_queue,w.build_queue)
            self.assertEqual(loaded.losses,w.losses)
            self.assertEqual(loaded.nations,w.nations)
            data=json.loads(path.read_text());data['version']=1
            for k in ('money','build_queue','losses','nations','ai_purchase_at'):data.pop(k)
            for p in data['planes']:
                p.pop('hp');p.pop('heading')
            path.write_text(json.dumps(data))
            legacy=World.load(path)
            self.assertEqual(len(legacy.ships),len(w.ships))
            self.assertEqual(legacy.money['Blue'],1200)


if __name__=='__main__':unittest.main()
