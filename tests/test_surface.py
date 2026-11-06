import json
import tempfile
import unittest
from pathlib import Path
from simulation import World, SPECS, CATALOG

class SurfaceTests(unittest.TestCase):
    def setUp(self):
        self.w=World(77)
        self.w.ai_purchase_at=99999

    def load(self,ap,regiments=2):
        """Put men in a transport's hold.

        A transport commissioned at the founding sails empty — the
        sector's opening army stands in its towns, and the staff has to
        embark it before anything can be landed. These tests are about
        what happens on the beach once it has, so they load the hull
        themselves rather than wait a week for a staff that is switched
        off in the fixture.
        """
        for _ in range(regiments):
            self.w.add_infantry(ap.side,ap.x,ap.y,regiments=1,aboard=ap)
        return ap

    def test_surface_only_roster_and_catalog(self):
        w=self.w
        self.assertEqual(w.planes,[])
        self.assertEqual(set(SPECS),{'BB','CA','CL','DD','AP','AK'})
        self.assertTrue(all(f.kind=='Task force' for f in w.formations))
        self.assertFalse(any(v[2]=='Aircraft' for v in CATALOG.values()))

    def _assault_force(self, target, kinds=('BB','CA','CA','CL')):
        """Put some ships in the harbour mouth with orders to engage it.

        The sea is cleared of enemy warships first. These tests are about
        whether guns laid on a base ashore can see it, and a harbour with
        the enemy's fleet still lying in it is a fleet action: a ship now
        answers a cruiser two miles off rather than going on shelling the
        beach, which is right, and would make this prove nothing.
        """
        import math
        w=self.w;ax,ay=target.anchor;force=[]
        for e in w.ships:
            if e.side!='Blue' and e.alive and math.dist([e.x,e.y],[ax,ay])<90:
                e.x,e.y=e.x+600,e.y+600
        pool=[s for s in w.ships if s.side=='Blue' and s.alive]
        for n,kind in enumerate(kinds):
            ship=next((s for s in pool if s.kind==kind and s not in force),None)
            if ship is None:continue
            a=math.tau*n/len(kinds)
            ship.x,ship.y=w.board.berth_point([ax+math.cos(a)*7,ay+math.sin(a)*7])
            w.detach(ship.id)
            ship.order,ship.target,ship.destination,ship.route='Engage',target.id,None,[]
            force.append(ship)
        w.detect()
        return force

    def test_naval_gunfire_silences_a_coastal_battery(self):
        """The bug that mattered: guns laid on the base ashore never had a
        sight line, so a fleet could shell a harbour all day and do nothing."""
        w=self.w
        for target in (next(i for i in w.islands if i.side not in ('Blue','Red') and i.battery>10),
                       next(i for i in w.islands if i.side=='Red' and not i.main)):
            target.battery=60.0
            self._assault_force(target)
            for _ in range(120):
                w.tick(1.0)
                if target.battery<=0:break
            self.assertLessEqual(target.battery,0,
                                 f'{target.name} battery survived a close bombardment')

    def test_a_silenced_battery_stops_firing(self):
        w=self.w
        target=next(i for i in w.islands if i.side=='Red' and not i.main)
        target.battery=0.0;target.cooldown=0
        before=[s.hp for s in self._assault_force(target,('CL',))]
        for _ in range(60):w.tick(1.0)
        shore=[e for e in w.effects if e[5]=='shore']
        self.assertEqual(shore,[],'a battery at zero should not be shooting')

    def test_a_beachhead_collapses_when_the_troops_are_gone(self):
        """Ground is held by the men standing on it, not by the ship.

        This used to be about the transport: steam her away and the
        beachhead fell in, because she *was* the landing force. She no
        longer is — she puts regiments ashore and they hold what they
        take, so sailing off leaves them there and the siege goes on.
        What still collapses a beachhead is having nobody left on it.

        The island is cleared first, the way the gunnery tests zero a
        battery: two regiments put on a town that keeps a garrison are
        two regiments killed — measured, both were gone inside half an
        hour and the meter never moved off zero — and what that would
        prove is that a landing needs a landing force, which is a
        different test. An ordinary town, not a seat of government,
        for the same reason.
        """
        import math
        w=self.w
        target=next(i for i in w.islands if i.side not in ('Blue','Red')
                    and i.naval and not i.landlocked and not i.capital)
        target.battery=0.0
        lf=w.board.landform;land=lf.island_at(int(target.x),int(target.y))
        for u in [u for u in w.infantry if not u.embarked and u.side!='Blue'
                  and lf.island_at(int(u.x),int(u.y))==land]:
            w.infantry.remove(u)
        ap=self.load(next(s for s in w.ships
                          if s.side=='Blue' and s.kind=='AP'))
        w.detach(ap.id)
        ap.x,ap.y=w.board.sea_point([target.anchor[0],target.anchor[1]])
        ap.order,ap.target,ap.destination,ap.route='Land marines',target.id,None,[]
        for _ in range(900):
            w.tick(1.0)
            if target.capture>20:break
        self.assertGreater(target.capture,20,'the landing never got going')
        # The ship leaving changes nothing: the men are ashore.
        ap.order,ap.target='Hold',None
        ap.x,ap.y=w.board.sea_point([ap.x+120,ap.y])
        for _ in range(120):w.tick(1.0)
        self.assertGreater(target.capture,0,
                           'the troops ashore should still be holding the ground')
        # Take the men away and it falls in.
        for u in [u for u in w.infantry if u.target==target.id]:
            w.record_loss(u,'withdrawn for the test')
        w.infantry=[u for u in w.infantry if u.alive]
        for _ in range(260):w.tick(1.0)
        self.assertEqual(target.capture,0,'ground won should be lost once the beach is given up')
        self.assertEqual(target.capture_side,'')

    def test_an_invader_does_not_inherit_the_other_side_s_progress(self):
        w=self.w
        target=next(i for i in w.islands if i.side not in ('Blue','Red')
                    and i.naval and not i.landlocked)
        target.capture,target.capture_side,target.capture_at=60.0,'Blue',w.time
        red=self.load(next(s for s in w.ships
                           if s.side=='Red' and s.kind=='AP'))
        red.x,red.y=target.anchor
        # Called directly: a full tick would let the opponent's staff re-task
        # a loose transport, which is its own correct behaviour.
        w.landing(red,target,1.0)
        self.assertEqual(target.capture_side,'Red')
        self.assertLess(target.capture,5,'Red started from where Blue left off')

    def test_group_orders_and_repairs_never_eject_members(self):
        w=self.w;f=next(f for f in w.formations if f.side=='Blue')
        ids=f.members.copy();f.auto=True
        for ship in w.members(f):ship.hp=ship.spec[2]*.3
        w.operational_ai()
        self.assertEqual(f.members,ids)
        self.assertTrue(all(s.order=='Repair' for s in w.members(f)))
        w.order_ships(ids,'Hold')
        self.assertEqual(f.members,ids)
        w.order_ships(ids,'Move',[850,180])
        self.assertEqual(f.members,ids)

    def test_delete_force_leaves_living_independent_ships(self):
        w=self.w;f=w.formations[0];ships=w.members(f)
        orders=[s.order for s in ships]
        self.assertTrue(w.delete_formation(f))
        self.assertNotIn(f,w.formations)
        self.assertTrue(all(s.alive and w.formation_for(s.id) is None for s in ships))
        self.assertEqual([s.order for s in ships],orders)

    def test_ai_runs_campaigns_and_tells_forces_off_to_them(self):
        # The old brain refused to let two forces want the same objective,
        # which pushed them apart on purpose. The new one opens campaigns
        # that last weeks and concentrates on them.
        w=self.w
        for _ in range(4):w.operational_ai();w.time+=120
        live=[c for c in w.campaigns if c.side=='Red' and c.state not in ('Won','Abandoned')]
        self.assertTrue(live,'the staff opened no campaigns at all')
        self.assertTrue(any(c.forces for c in live),'no force was told off to anything')
        for c in live:
            self.assertIn(c.kind,('Seize','Raid','Hunt','Escort','Rebuild'))
            self.assertTrue(c.name.startswith('Operation '))
        # And a force serves one campaign at a time, not several.
        served=[f.campaign for f in w.formations if f.campaign is not None]
        self.assertEqual(len(served),len(set(f.id for f in w.formations
                                             if f.campaign is not None)))

    def test_a_ship_sent_to_the_yard_is_not_ordered_straight_back(self):
        # send_to_dock and the campaign steps run on the same cycle, so the
        # staff used to countermand its own withdrawal and nothing damaged
        # ever reached a dock.
        w=self.w
        f=next(f for f in w.formations if f.side=='Red' and w.members(f))
        hurt=w.members(f)[0]
        hurt.hp=hurt.spec[2]*.15
        w.operational_ai()
        self.assertEqual(hurt.order,'Repair')
        w.operational_ai()
        self.assertEqual(hurt.order,'Repair')
        # The player may still countermand it.
        w.order_ships([hurt.id],'Hold')
        self.assertEqual(hurt.order,'Hold')

    def test_convoy_loss_applies_once_and_survives_save(self):
        w=self.w;w.time=max(w.convoy_at.values());w.tick_convoys()
        convoys=[s for s in w.ships if s.convoy]
        # Every power in the sector runs its own coastal traffic, not
        # only the two fighting over it — which is what makes the sea
        # lanes worth raiding once a war with one of them begins.
        self.assertTrue({'Blue','Red'} <= {s.side for s in convoys})
        self.assertTrue(all(s.side in w.powers for s in convoys))
        ship=convoys[0];base=w.entity(ship.convoy_destination)
        money=w.money[ship.side];port=base.port
        battery=base.battery;supplies=base.supplies
        w.damage(ship,999);w.damage(ship,999)
        # The charter, and the cargo if she was carrying trade.
        self.assertEqual(w.money[ship.side],money-180-ship.trade_value)
        # A harbour is rated by level now, so a lost convoy leaves it short of
        # stores and disrupts its battery; it does not demolish the wharves.
        self.assertEqual(base.port,port)
        self.assertEqual(base.supplies,max(0,supplies-40))
        self.assertEqual(base.battery,max(0,battery-4))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'surface.json';w.save(path);loaded=World.load(path)
            self.assertEqual(loaded.convoy_at,w.convoy_at)
            self.assertTrue(loaded.entity(ship.id).convoy_resolved)
            loaded.tick_convoys()
            self.assertEqual(loaded.money,w.money)

    def test_convoy_arrives_without_loss_and_cannot_join_force(self):
        w=self.w;w.time=max(w.convoy_at.values());w.tick_convoys()
        ship=next(s for s in w.ships if s.convoy and s.side=='Blue')
        self.assertFalse(w.assign_member(w.formations[0],ship.id))
        base=w.entity(ship.convoy_destination);supply=base.supplies
        cargo=ship.cargo
        ship.x,ship.y=base.anchor
        w.tick_convoys()
        self.assertNotIn(ship,w.ships)
        # A hull delivers what it was loaded with, not a flat figure.
        self.assertEqual(base.supplies,supply+max(60,cargo))
        self.assertNotIn(ship.id,w.recorded_losses)

    def test_legacy_aviation_migrates_without_loss_of_ship_ids(self):
        w=self.w
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'old.json';w.save(path)
            data=json.loads(path.read_text());data['version']=3
            ids=[s['id'] for s in data['ships'][:3]]
            for ship,kind in zip(data['ships'],['CV','AV','PT']):ship['kind']=kind
            data['build_queue']=[{'id':9000,'side':'Blue','base':w.islands[0].id,'item':'Fighter','cost':80,'start':0,'finish':999}]
            path.write_text(json.dumps(data));loaded=World.load(path)
            self.assertEqual([loaded.entity(i).kind for i in ids],['BB','CL','DD'])
            self.assertEqual(loaded.money['Blue'],w.money['Blue']+80)
            self.assertEqual(loaded.planes,[])
            self.assertEqual(loaded.build_queue,[])

    def test_all_new_ports_and_initial_ships_are_navigable(self):
        w=self.w
        self.assertTrue(all(w.board.water([u.x,u.y]) for u in w.ships))
        # Bases stand ashore; their anchorages are the navigable part.
        self.assertTrue(all(not w.board.water([i.x,i.y]) for i in w.islands))
        # Inland towns have no anchorage at all — that is the point of them —
        # so only the harbours have to be reachable from the sea.
        harbours=[i for i in w.islands if i.naval]
        self.assertTrue(harbours)
        self.assertTrue(all(w.board.water(i.anchor) for i in harbours))
        hq=next(i for i in w.islands if i.main and i.side=='Blue')
        for base in harbours:
            self.assertTrue(w.board.route(hq.anchor,base.anchor),base.name)
        for town in (i for i in w.islands if i.landlocked):
            self.assertFalse(w.board.water(town.anchor),town.name)

if __name__=='__main__':unittest.main()
