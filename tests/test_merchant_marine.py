"""The merchant register, what a landed cargo is worth, and the overdraft."""
import copy
import unittest

from operations import (MERCHANT_BASE, MERCHANT_MAX, MERCHANT_PER_PORT,
                        MERCHANT_REPLACEMENT_COST, OVERDRAFT_LIMIT)
from simulation import World, Ship


class MerchantMarineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = World(77, 11, 6)

    def setUp(self):
        self.w = copy.deepcopy(self.template)
        self.w.ai_timer = self.w.ai_purchase_at = 1e9

    def cargo(self, side='Blue', **kw):
        base = self.w.home_port(side)
        return Ship(90001, 'Test cargo', 'AK', side, 'Civilian convoy',
                    *base.anchor, 80, convoy=True, convoy_destination=base.id, **kw)

    # -- the register ----------------------------------------------------

    def test_the_register_is_what_the_economy_supports(self):
        w = self.w
        for side in ('Blue', 'Red'):
            ports = sum(1 for i in w.islands if i.side == side and i.naval and i.level >= 1)
            self.assertEqual(w.merchant_cap(side),
                             int(min(MERCHANT_MAX, MERCHANT_BASE+ports*MERCHANT_PER_PORT)))
            # Each side opens with a full one.
            self.assertEqual(w.merchant_pool[side], w.merchant_cap(side))

    def test_taking_ground_puts_more_bottoms_on_the_register(self):
        w = self.w
        before = w.merchant_cap('Blue')
        for island in [i for i in w.islands if i.side not in ('Blue', 'Red') and i.naval and i.level >= 1][:4]:
            island.side = 'Blue'
        self.assertGreater(w.merchant_cap('Blue'), before)

    def test_a_sunk_cargo_comes_off_the_register(self):
        w = self.w
        before = w.merchant_pool['Blue']
        w.resolve_convoy(self.cargo(trade_value=62, goods='Spices'), False)
        self.assertEqual(w.merchant_pool['Blue'], before-1)

    def test_an_arrival_leaves_the_register_alone(self):
        w = self.w
        before = w.merchant_pool['Blue']
        w.resolve_convoy(self.cargo(trade_value=62, goods='Spices'), True)
        self.assertEqual(w.merchant_pool['Blue'], before)

    def test_nothing_sails_without_a_bottom_to_put_it_in(self):
        w = self.w
        w.merchant_pool['Blue'] = 1
        home = w.home_port('Blue')
        other = next(i for i in w.islands if i.side == 'Blue' and i is not home)
        self.assertIsNotNone(w.sail_convoy('Blue', home, other, cargo=90))
        self.assertIsNone(w.sail_convoy('Blue', home, other, cargo=90))

    def test_the_yard_makes_good_a_loss_for_a_price(self):
        w = self.w
        w.merchant_pool['Blue'] -= 3
        w.money['Blue'] = 5000
        cap = w.merchant_cap('Blue')
        for _ in range(4000):
            w.time += 10
            w.tick_merchants()
            if w.merchant_pool['Blue'] >= cap:
                break
        self.assertEqual(w.merchant_pool['Blue'], cap)
        self.assertEqual(w.money['Blue'], 5000-3*MERCHANT_REPLACEMENT_COST)

    def test_a_harbour_that_has_lost_a_cargo_rests_before_the_next(self):
        w = self.w
        base = w.home_port('Blue')
        w.resolve_convoy(self.cargo(trade_value=62, goods='Spices'), False)
        self.assertGreater(base.convoy_wait, w.time)

    # -- what a cargo is worth -------------------------------------------

    def test_a_cargo_is_worth_the_same_to_whoever_landed_it(self):
        """No country in the sector is paid at a rate of its own.

        Yours used to keep .95 of a cargo's nominal worth against the
        opponent's 1.0, and .82 of the tonnage against his 1.0 before
        that — a deliberate handicap, and a fair one while he was the
        only opponent. With thirteen powers trading there is no honest
        answer to which of the two rates a confederacy's cargo is paid
        at, so there is one rate.
        """
        w = self.w
        island = next(i for i in w.islands if i.naval and i.level >= 2)
        for side in ('Blue', 'Red', 'Malay', 'Abra'):
            with self.subTest(side):
                before = w.money[side]
                w.resolve_convoy(self.cargo(side, trade_value=100,
                                            goods='Spices'), True)
                self.assertAlmostEqual(w.money[side]-before, 100)
                self.assertAlmostEqual(w.material_yield(side, island),
                                       w.material_yield('Blue', island))

    # -- the overdraft ----------------------------------------------------

    def test_your_treasury_can_be_overdrawn(self):
        w = self.w
        w.money['Blue'] = 40
        w.resolve_convoy(self.cargo('Blue', trade_value=62, goods='Spices'), False)
        self.assertLess(w.money['Blue'], 0)

    def test_the_overdraft_has_a_bottom(self):
        # A debt nothing could ever repay is only a dead game.
        w = self.w
        w.money['Blue'] = 0
        for n in range(60):
            w.resolve_convoy(self.cargo('Blue', trade_value=175, goods='Spices'), False)
        self.assertEqual(w.money['Blue'], -OVERDRAFT_LIMIT)

    def test_an_overdrawn_treasury_buys_nothing(self):
        w = self.w
        w.money['Blue'] = -50
        base = w.home_port('Blue')
        base.port = 5
        ok, why = w.purchase('Blue', base.id, 'DD')
        self.assertFalse(ok)
        self.assertEqual(why, 'Insufficient credits.')

    def test_a_lost_cargo_is_charged_to_whoever_owned_it(self):
        """And every exchequer may be overdrawn, not only yours.

        The loss used to fall on the literal 'Red' for anybody who was
        not the player, on the reasoning that anyone else *was* the
        opponent. Measured over ten days with thirteen powers on the
        board, that charged Red for thirteen other countries' sunk
        cargoes and took its treasury down 1,103 credits while it was
        winning the war. Flooring everybody but the player at zero was
        the other half of the same mistake: it made running the balance
        down to nothing the correct play for twelve of the thirteen.
        """
        w = self.w
        for side in ('Red', 'Malay', 'Abra'):
            with self.subTest(side):
                others = {k: v for k, v in w.money.items() if k != side}
                w.money[side] = 40
                w.resolve_convoy(self.cargo(side, trade_value=62,
                                            goods='Spices'), False)
                self.assertLess(w.money[side], 0)
                self.assertEqual({k: v for k, v in w.money.items()
                                  if k != side}, others)

    def test_a_staff_waits_for_a_replacement_it_cannot_pay_for(self):
        # Only the commander is billed whatever the balance; everybody
        # else goes without until the money is in hand.
        w = self.w
        for side in ('Red', 'Kelabit'):
            with self.subTest(side):
                w.merchant_pool[side] = w.merchant_cap(side)-1
                w.merchant_yard[side] = 0.0
                w.money[side] = 0
                for _ in range(1000):
                    w.time += 10
                    w.tick_merchants()
                self.assertEqual(w.money[side], 0)
                self.assertEqual(w.merchant_pool[side], w.merchant_cap(side)-1)

    def test_the_register_survives_a_save(self):
        import json
        import tempfile
        from pathlib import Path
        w = self.w
        w.merchant_pool['Blue'] -= 4
        w.merchant_yard['Red'] = w.time+900
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        self.assertEqual(back.merchant_pool, w.merchant_pool)
        self.assertEqual(back.merchant_yard, w.merchant_yard)

    def test_an_older_save_opens_with_a_full_register(self):
        import json
        import tempfile
        from pathlib import Path
        w = self.w
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            data = json.loads(path.read_text())
            data.pop('merchants')
            path.write_text(json.dumps(data))
            back = World.load(path)
        for side in ('Blue', 'Red'):
            self.assertEqual(back.merchant_pool[side], back.merchant_cap(side))


if __name__ == '__main__':
    unittest.main()
