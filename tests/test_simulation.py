import json
import math
from pathlib import Path
import tempfile
import unittest
from simulation import World, Torpedo, WIDTH, HEIGHT


class SimulationTests(unittest.TestCase):
    def world(self):
        w=World(12)
        w.ai_timer=99999
        return w

    def test_contact_retains_last_position_then_expires(self):
        w=self.world();blue=w.ships[0];red=next(s for s in w.ships if s.side=='Red')
        red.x,red.y=blue.x+3,blue.y
        w.detect();old=w.contacts['Blue'][red.id][:2]
        red.x,red.y=160,0
        w.detect()
        self.assertNotIn(red.id,w.visible['Blue'])
        self.assertEqual(old,w.contacts['Blue'][red.id][:2])
        w.time+=91;w.detect()
        self.assertNotIn(red.id,w.contacts['Blue'])

    def test_manual_order_takes_control(self):
        w=self.world();s=w.ships[0];s.auto=True
        w.order_ships([s.id],'Move',[40,60])
        self.assertFalse(s.auto)
        before=(s.x,s.y)
        w.step(10)
        self.assertNotEqual((s.x,s.y),(35,64))
        self.assertNotEqual((s.x,s.y),before)

    def test_neutral_island_capture(self):
        """A landing puts regiments ashore and they take the place.

        The transport's part is now only getting them there: she carries
        actual units rather than a quantity of marines, and the fighting
        ashore is done on foot by the men she lands.
        """
        w=self.world();s=next(s for s in w.ships if s.side=='Blue' and s.kind=='AP')
        i=next(i for i in w.islands if i.side not in ('Blue','Red') and i.naval and not i.landlocked)
        # Two things changed under this test. Transports dealt at the
        # opening sail empty, because the sector's armies are written
        # out and stand ashore; and every settlement opens with a
        # division garrisoning it. This is about the landing machinery,
        # so she is loaded here and the defenders are drawn off —
        # whether one division beats another is tested elsewhere.
        for u in [u for u in w.infantry if u.alive and not u.embarked
                  and math.dist([u.x,u.y],[i.x,i.y])<=6.0]:
            u.regiments=[]
        w.infantry=[u for u in w.infantry if u.alive]
        s.x,s.y=w.board.sea_point([i.anchor[0],i.anchor[1]])
        s.hold=[]
        landed=[w.add_infantry('Blue',s.x,s.y,aboard=s,regiments=1) for _ in range(2)]
        carried=[u.strength for u in landed]
        self.assertTrue(carried,'the transport sailed with an empty hold')
        w.order_ships([s.id],'Land marines',target=i.id)
        for _ in range(60):
            w.step(120)
            if i.side=='Blue':break
        self.assertEqual(i.side,'Blue')
        ashore=[u for u in landed if u.alive and not u.embarked]
        self.assertTrue(ashore,'nobody was put on the beach')
        self.assertFalse(s.hold,'the transport is still holding her troops')
        # Taking a defended place costs men.
        self.assertLess(min(u.strength for u in ashore),max(carried))

    def test_taking_a_capital_ends_that_realm_s_war_and_nothing_else(self):
        """There is no victory condition, on purpose.

        This used to assert that capturing one harbour out of
        forty-six ended everybody's campaign — a duel's ending left
        standing in a sector of thirteen countries, and the last thing
        that made two of them special. What taking a seat of
        government does now is break that realm: it sues for peace and
        moves its government. The only ending left is losing your own
        last acre, and that is in `strike_off`.
        """
        w=self.world()
        i=next(i for i in w.islands if i.capital and i.side=='Red')
        i.battery=i.garrison=0;i.capture=99;i.capture_side='Blue'
        u=w.add_infantry('Blue',i.x,i.y)
        u.order='Besiege';u.target=i.id
        w.press_siege(u,15)
        self.assertEqual(i.side,'Blue')
        self.assertIsNone(w.winner)
        self.assertFalse(w.at_war('Blue','Red'))




    def test_torpedo_hits_enemy_not_friendly(self):
        w=self.world();s=w.ships[0]
        w.torpedoes=[Torpedo('Red',s.x-.175,s.y,1,0)]
        hp=s.hp;w.update_torpedoes(.25)
        self.assertLess(s.hp,hp)
        self.assertFalse(w.torpedoes)

    def test_save_preserves_future_random_outcomes(self):
        w=World(44);w.step(20)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'save.json';w.save(p);loaded=World.load(p)
            w.step(30);loaded.step(30)
            a=Path(tmp)/'a.json';b=Path(tmp)/'b.json'
            w.save(a);loaded.save(b)
            self.assertEqual(json.loads(a.read_text()),json.loads(b.read_text()))

    def test_long_campaign_has_finite_bounded_state(self):
        import math
        w=World()
        for s in w.ships:
            if s.side=='Blue':s.auto=True
        w.step(900)
        for s in w.ships:
            self.assertTrue(math.isfinite(s.hp))
            self.assertGreaterEqual(s.hp,0)
            self.assertTrue(0<=s.x<=WIDTH and 0<=s.y<=HEIGHT)
        for i in w.islands:self.assertGreaterEqual(i.supplies,0)


if __name__=='__main__':unittest.main()
