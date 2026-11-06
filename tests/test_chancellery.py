"""Foreign policy: what the sector thinks of you, and what it will sign.

Two halves, matching the two modules. `diplomacy.py` keeps the
standing between governments and moves it on conduct — a war
declared, a settlement taken, a hull sunk, a peace made — and lets it
cool as the campaign goes on. `chancellery.py` prices deals in each
country's own terms and decides what to propose and what to accept.

The rule the whole evaluator has to satisfy is the one these tests
spend most of their time on: **a deal only happens when both
governments are better off signing it.** Everything else — the
asking price that rises with ill-will, the loss aversion that stops
two staffs trading the same harbour back and forth, the floor under
what is worth signing at all — exists to keep that true when the
terms get complicated.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from simulation import World
from diplomacy import WAR, PEACE, TRADE
from chancellery import Clause, Deal, temper_of, MUTUAL


def quiet(seed=77, player=13, enemy=15):
    """A sector with the clocks stopped, so a test moves one thing."""
    w = World(seed, player, enemy)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    w._chancellery_at = 1e9
    return w


def holdings(w, side):
    return [i for i in w.islands if i.side == side]


class OpinionTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.a, self.b = 'Blue', 'Malay'

    def test_strangers_start_at_nothing(self):
        self.assertEqual(self.w.regard('Malay', 'Tayabas'), 0.0)

    def test_a_country_is_on_the_best_possible_terms_with_itself(self):
        self.assertEqual(self.w.regard('Malay', 'Malay'),
                         self.w.OPINION_CEILING)

    def test_opinion_is_one_number_for_the_pair(self):
        """Not two, one each way. The docstring says why."""
        self.w.adjust_opinion(self.a, self.b, -10.0)
        self.assertEqual(self.w.regard(self.a, self.b),
                         self.w.regard(self.b, self.a))

    def test_it_is_held_between_the_bounds(self):
        self.w.adjust_opinion(self.a, self.b, -1e6)
        self.assertEqual(self.w.regard(self.a, self.b), self.w.OPINION_FLOOR)
        self.w.adjust_opinion(self.a, self.b, 1e6)
        self.assertEqual(self.w.regard(self.a, self.b), self.w.OPINION_CEILING)

    def test_declaring_war_costs_the_standing(self):
        self.w.set_stance(self.a, self.b, WAR, 'test')
        self.assertEqual(self.w.regard(self.a, self.b),
                         self.w.CONDUCT['war_declared'])

    def test_making_peace_recovers_a_little_of_it(self):
        self.w.set_stance(self.a, self.b, WAR, 'test')
        bad = self.w.regard(self.a, self.b)
        self.w.set_stance(self.a, self.b, PEACE, 'test')
        self.assertGreater(self.w.regard(self.a, self.b), bad)

    def test_taking_a_settlement_costs_more_than_sinking_a_ship(self):
        self.assertLess(self.w.CONDUCT['settlement_taken'],
                        self.w.CONDUCT['ship_sunk'])

    def test_the_victims_neighbours_take_it_personally(self):
        """An act of war is noticed by more governments than one.

        This is most of what keeps a conquering power from also being
        a popular one: taking the ground spends one relationship, and
        being seen to take it spends several more.
        """
        victim = 'Tayabas'
        watchers = [o for o, _s in self.w.neighbours_of(victim)
                    if o != 'Blue']
        self.assertTrue(watchers, 'the fixture needs a victim with neighbours')
        self.w.provoke('Blue', victim, 'test')
        for other in watchers:
            self.assertLess(self.w.regard('Blue', other), 0.0,
                            f'{other} did not notice')

    def test_a_neighbour_minds_less_than_the_victim(self):
        victim = 'Tayabas'
        watcher = next(o for o, _s in self.w.neighbours_of(victim)
                       if o != 'Blue')
        self.w.provoke('Blue', victim, 'test')
        self.assertLess(self.w.regard('Blue', victim),
                        self.w.regard('Blue', watcher))

    def test_neighbours_are_the_ones_on_your_own_island(self):
        for side in self.w.powers:
            mine = self.w.powers[side].home_land
            for other, share in self.w.neighbours_of(side):
                if self.w.powers[other].home_land == mine and mine >= 0:
                    self.assertEqual(share, self.w.ISLAND_SHARE)

    def test_sinking_a_ship_does_not_spread(self):
        """A hull going down at sea is between the two navies.

        Landing on somebody's beach is a matter for the sector; a
        convoy sunk a hundred miles out is not, and having every
        neighbour mind would make a raiding campaign cost more
        standing than a conquest. Which acts are public is a property
        of the act, so this holds wherever it is called from.
        """
        self.assertNotIn('ship_sunk', self.w.PUBLIC)
        self.w.conduct('Blue', 'Tayabas', 'ship_sunk')
        for other, _share in self.w.neighbours_of('Tayabas'):
            self.assertEqual(self.w.regard('Blue', other), 0.0)

    def test_nothing_is_owed_to_unclaimed_ground(self):
        self.assertEqual(self.w.conduct('Blue', 'Neutral',
                                        'settlement_taken'), 0.0)


class CoolingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_a_grievance_fades(self):
        self.w.adjust_opinion('Blue', 'Malay', -30.0)
        self.w.cool_opinions(2.0)
        self.assertAlmostEqual(self.w.regard('Blue', 'Malay'),
                               -30.0+2*self.w.OPINION_COOLING)

    def test_goodwill_fades_too(self):
        self.w.adjust_opinion('Blue', 'Malay', 30.0)
        self.w.cool_opinions(2.0)
        self.assertAlmostEqual(self.w.regard('Blue', 'Malay'),
                               30.0-2*self.w.OPINION_COOLING)

    def test_it_never_overshoots_into_the_opposite(self):
        self.w.adjust_opinion('Blue', 'Malay', -4.0)
        self.w.cool_opinions(10.0)
        self.assertEqual(self.w.regard('Blue', 'Malay'), 0.0)

    def test_a_war_in_progress_does_not_cool(self):
        """Nothing is forgotten while it is still happening."""
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        bad = self.w.regard('Blue', 'Malay')
        self.w.cool_opinions(30.0)
        self.assertEqual(self.w.regard('Blue', 'Malay'), bad)


class TemperTests(unittest.TestCase):
    def test_every_power_gets_a_character(self):
        w = quiet()
        for side, power in w.powers.items():
            self.assertTrue(power.temper, side)
            for dial in ('aggression', 'greed', 'loyalty', 'price'):
                self.assertIn(dial, power.temper)

    def test_it_is_the_same_in_every_campaign(self):
        """Derived from the key, never from `hash`, which is salted."""
        self.assertEqual(temper_of('Malay', 'Great'),
                         temper_of('Malay', 'Great'))

    def test_a_city_state_holds_what_it_has_more_dearly(self):
        self.assertGreater(temper_of('Abra', 'City state')['price'],
                           temper_of('Malay', 'Great')['price'])

    def test_two_great_powers_do_not_haggle_identically(self):
        w = quiet()
        greats = [p for p in w.powers.values() if p.tier == 'Great']
        self.assertGreater(len(greats), 1)
        self.assertGreater(len({p.temper['greed'] for p in greats}), 1)


class WorthTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_a_better_harbour_is_worth_more(self):
        side = 'Malay'
        places = sorted(holdings(self.w, side), key=lambda i: i.level)
        self.assertGreater(self.w.seat_worth(side, places[-1]),
                           self.w.seat_worth(side, places[0]))

    def test_your_seat_of_government_is_worth_far_more_than_a_village(self):
        side = 'Malay'
        seat = self.w.entity(self.w.powers[side].capital)
        other = next(i for i in holdings(self.w, side) if not i.capital)
        self.assertGreater(self.w.seat_worth(side, seat),
                           3*self.w.seat_worth(side, other))

    def test_a_capital_is_worth_less_to_the_country_that_does_not_hold_it(self):
        seat = self.w.entity(self.w.powers['Malay'].capital)
        self.assertLess(self.w.seat_worth('Blue', seat),
                        self.w.seat_worth('Malay', seat))

    def test_nobody_pays_to_end_a_war_he_is_not_in(self):
        self.assertEqual(self.w.peace_worth('Blue', 'Malay'), 0.0)

    def test_an_even_war_is_not_worth_paying_to_stop(self):
        """Measured: the knee used to be low enough that it was.

        Every war in the sector drew a peace offer within hours of
        starting, including the one the campaign opens with.

        Not worth *paying* for, which is what this pins — the figure
        is at or below nothing. It is no longer exactly zero, because
        the curve runs on through zero into what a winner gives up by
        stopping, and a side matched hull for hull is a shade ahead of
        the knee rather than on it.
        """
        a, b = 'Blue', 'Malay'
        self.w.set_stance(a, b, WAR, 'test')
        for u in self.w.infantry:
            u.regiments = []
        self.w.ships = [s for s in self.w.ships if s.side in (a, b)]
        keep = min(sum(1 for s in self.w.ships if s.side == a),
                   sum(1 for s in self.w.ships if s.side == b))
        matched, count = [], {a: 0, b: 0}
        for s in self.w.ships:
            if count[s.side] < keep:
                count[s.side] += 1
                matched.append(s)
        self.w.ships = matched
        self.assertLessEqual(self.w.peace_worth(a, b), 0.0)

    def test_the_side_being_taken_apart_will_pay(self):
        a, b = 'Blue', 'Malay'
        self.w.set_stance(a, b, WAR, 'test')
        self.w.ships = [s for s in self.w.ships if s.side != a]
        for u in self.w.infantry:
            if u.side == a:
                u.regiments = []
        self.assertGreater(self.w.peace_worth(a, b), 0.0)
        self.assertGreater(self.w.peace_worth(a, b), self.w.peace_worth(b, a))

    def test_a_neighbours_own_country_is_not_ground_overrun(self):
        """The bug that stopped the sector fighting at all.

        `plight_of` adds a penalty for ground of ours the enemy is
        standing on. It read "any settlement they hold on our home
        island", which is a different thing — and wrong for exactly
        the four realms the map was drawn to make interesting, because
        Natuna carries Malay and Marudu and Siargao carries Tayabas
        and Benguet. Each pair counted its neighbour's ordinary
        territory, held since the founding, as territory overrun:
        both sides read a plight near 1.0 the moment war was declared,
        both valued peace in the thousands, and every war in the
        sector was settled before a shot was fired. Measured over ten
        days: **not one settlement changed hands**.
        """
        a, b = 'Malay', 'Marudu'
        self.assertEqual(self.w.powers[a].home_land,
                         self.w.powers[b].home_land,
                         'the fixture wants two realms sharing an island')
        self.w.set_stance(a, b, WAR, 'test')
        for side, other in ((a, b), (b, a)):
            with self.subTest(side):
                self.assertLess(self.w.plight_of(side, other), .9)

    def test_ground_actually_being_taken_does_count(self):
        a, b = 'Malay', 'Marudu'
        self.w.set_stance(a, b, WAR, 'test')
        before = self.w.plight_of(b, a)
        for i in holdings(self.w, b)[:2]:
            i.capture, i.capture_side = 40.0, a
        self.assertGreater(self.w.plight_of(b, a), before)

    def test_a_war_between_neighbours_is_not_settled_at_once(self):
        a, b = 'Malay', 'Marudu'
        self.w.set_stance(a, b, WAR, 'test')
        self.w._chancellery_at = 0.0
        self.w.run_chancellery()
        self.assertTrue(self.w.at_war(a, b))

    def test_the_winner_is_not_paid_in_nothing_to_stop(self):
        """Peace cost a winning power exactly zero, so any bribe at
        all cleared the bar — Marudu bought out of the Malay war for
        six hundred and thirty-one credits on the first morning."""
        a, b = 'Malay', 'Marudu'
        self.w.set_stance(a, b, WAR, 'test')
        self.w.ships = [s for s in self.w.ships if s.side != b]
        self.assertLess(self.w.peace_worth(a, b), 0.0)
        self.assertGreater(self.w.peace_worth(b, a), 0.0)

    def test_a_winner_refuses_a_bare_peace(self):
        a, b = 'Malay', 'Marudu'
        self.w.set_stance(a, b, WAR, 'test')
        self.w.ships = [s for s in self.w.ships if s.side != b]
        deal = Deal(proposer=b, other=a, give=[Clause('peace')])
        self.assertFalse(self.w.acceptable(a, deal)[0])

    def test_a_pact_is_priced_off_the_partners_harbours(self):
        big = self.w.pact_worth('Abra', 'Malay', .5)
        small = self.w.pact_worth('Malay', 'Abra', .5)
        self.assertGreater(big, small)

    def test_a_bigger_share_is_worth_more(self):
        self.assertGreater(self.w.pact_worth('Abra', 'Malay', .8),
                           self.w.pact_worth('Abra', 'Malay', .2))


class ValuationTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def credits_deal(self, amount):
        return Deal(proposer='Blue', other='Malay',
                    give=[Clause('credits', amount)])

    def test_money_given_is_a_cost_to_the_giver_and_a_gain_to_the_other(self):
        deal = self.credits_deal(500)
        self.assertLess(self.w.value_to('Blue', deal), 0)
        self.assertEqual(self.w.value_to('Malay', deal), 500)

    def test_the_giver_feels_it_more_than_the_taker(self):
        """Loss aversion, and it is what stops a swap of equals.

        Without it two staffs would trade the same harbour back and
        forth forever, each valuing it identically in both directions
        and each finding the exchange exactly break-even.
        """
        deal = self.credits_deal(500)
        self.assertLess(self.w.value_to('Blue', deal),
                        -self.w.value_to('Malay', deal))

    def test_a_swap_of_the_very_same_thing_is_refused_by_both(self):
        """Which is why two staffs cannot trade one harbour forever.

        Priced without the aversion, handing a place over and taking
        it back is exactly break-even for each of them, so both sign,
        and the pair spend the campaign passing it between them.
        """
        place = next(i for i in holdings(self.w, 'Malay') if not i.capital)
        deal = Deal(proposer='Blue', other='Malay',
                    give=[Clause('cede', base=place.id)],
                    take=[Clause('cede', base=place.id)])
        self.assertLess(self.w.value_to('Blue', deal), 0)
        self.assertLess(self.w.value_to('Malay', deal), 0)

    def test_a_mutual_clause_is_counted_on_both_sides_books(self):
        """Which is how one clause can be worth signing to each of them.

        A clause one government performs is a cost to him and a gain
        to the other; a mutual clause sits in the same column for
        both. Peace used to be the example here and no longer is —
        the curve runs on through zero, so peace is a *cost* to
        whichever of them is winning, which is the whole reason a war
        is no longer bought out on the morning it starts.
        """
        deal = Deal(proposer='Blue', other='Malay',
                    give=[Clause('trade_pact', .5)])
        self.assertGreater(self.w.value_to('Blue', deal), 0)
        self.assertGreater(self.w.value_to('Malay', deal), 0)

    def test_a_mutual_clause_means_the_same_in_either_column(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        give = Deal(proposer='Blue', other='Malay', give=[Clause('peace')])
        take = Deal(proposer='Blue', other='Malay', take=[Clause('peace')])
        self.assertEqual(self.w.value_to('Blue', give),
                         self.w.value_to('Blue', take))

    def test_a_pact_pays_the_other_end_its_own_remainder(self):
        deal = Deal(proposer='Blue', other='Malay',
                    give=[Clause('trade_pact', .8)])
        self.assertAlmostEqual(
            self.w.value_to('Malay', deal),
            self.w.pact_worth('Malay', 'Blue', .2))

    def test_every_clause_kind_is_priced(self):
        """A clause nobody prices is a clause that signs itself."""
        place = next(i for i in holdings(self.w, 'Malay'))
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        for kind in ('credits', 'cede', 'peace', 'non_aggression',
                     'alliance', 'trade_pact'):
            clause = Clause(kind, amount=1440.0 if kind != 'trade_pact' else .5,
                            base=place.id)
            self.assertIsInstance(
                self.w.clause_worth('Blue', clause, 'Malay'), float, kind)


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def handsome(self):
        return Deal(proposer='Blue', other='Malay',
                    give=[Clause('credits', 4000)])

    def test_a_handsome_offer_is_accepted(self):
        verdict, _why = self.w.acceptable('Malay', self.handsome())
        self.assertTrue(verdict)

    def test_an_empty_offer_is_not(self):
        deal = Deal(proposer='Blue', other='Malay')
        verdict, why = self.w.acceptable('Malay', deal)
        self.assertFalse(verdict)
        self.assertIn('nothing in it', why)

    def test_a_trifle_is_not_worth_signing(self):
        deal = Deal(proposer='Blue', other='Malay',
                    give=[Clause('credits', 4)])
        self.assertFalse(self.w.acceptable('Malay', deal)[0])

    def test_ill_will_raises_the_price(self):
        self.w.adjust_opinion('Blue', 'Malay', -30.0)
        cheap = Deal(proposer='Blue', other='Malay',
                     give=[Clause('credits', 200)])
        self.assertFalse(self.w.acceptable('Malay', cheap)[0])
        self.assertTrue(self.w.acceptable('Malay', self.handsome())[0])

    def test_below_the_cold_mark_nothing_is_signed_at_any_price(self):
        self.w.adjust_opinion('Blue', 'Malay', self.w.COLD-10)
        rich = Deal(proposer='Blue', other='Malay',
                    give=[Clause('credits', 1_000_000)])
        verdict, why = self.w.acceptable('Malay', rich)
        self.assertFalse(verdict)
        self.assertIn('will not sit down', why)

    def test_a_struck_off_country_cannot_be_treated_with(self):
        self.w.powers['Malay'].extinct = True
        self.assertFalse(self.w.acceptable('Malay', self.handsome())[0])


class EnactmentTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_credits_change_hands(self):
        before = self.w.money['Blue'], self.w.money['Malay']
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('credits', 300)]))
        self.assertAlmostEqual(self.w.money['Blue'], before[0]-300)
        self.assertAlmostEqual(self.w.money['Malay'], before[1]+300)

    def test_nobody_pays_more_than_he_has(self):
        self.w.money['Blue'] = 50.0
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('credits', 9000)]))
        self.assertAlmostEqual(self.w.money['Blue'], 0.0)

    def test_a_ceded_settlement_changes_hands(self):
        place = next(i for i in holdings(self.w, 'Malay') if not i.capital)
        self.w.enact(Deal(proposer='Malay', other='Blue',
                          give=[Clause('cede', base=place.id)]))
        self.assertEqual(place.side, 'Blue')

    def test_ground_handed_over_is_not_ground_taken(self):
        """A cession is bookkept like a capture and resented like neither.

        `take_settlement` stays the only writer of `island.side`,
        because a second one would be a second set of books to keep in
        step — but nothing was done to anybody, so the standing holds.
        """
        place = next(i for i in holdings(self.w, 'Malay') if not i.capital)
        self.w.enact(Deal(proposer='Malay', other='Blue',
                          give=[Clause('cede', base=place.id)]))
        self.assertGreater(self.w.regard('Malay', 'Blue'), 0.0)

    def test_a_captured_settlement_still_is(self):
        place = next(i for i in holdings(self.w, 'Malay') if not i.capital)
        self.w.take_settlement(place, 'Blue', None)
        self.assertLess(self.w.regard('Malay', 'Blue'), 0.0)

    def test_ceding_reweighs_both_countries(self):
        place = next(i for i in holdings(self.w, 'Malay') if not i.capital)
        before = self.w.powers['Malay'].scale, self.w.powers['Blue'].scale
        self.w.enact(Deal(proposer='Malay', other='Blue',
                          give=[Clause('cede', base=place.id)]))
        self.assertLess(self.w.powers['Malay'].scale, before[0])
        self.assertGreater(self.w.powers['Blue'].scale, before[1])

    def test_a_peace_clause_ends_the_war_and_leaves_a_truce(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('peace')]))
        self.assertFalse(self.w.at_war('Blue', 'Malay'))
        self.assertTrue(self.w.truce('Blue', 'Malay'))

    def test_a_truce_cannot_be_broken_by_the_first_shot(self):
        """The whole point of one. `provoke` has to respect it."""
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('non_aggression', 3*1440.0)]))
        self.assertFalse(self.w.provoke('Blue', 'Malay', 'test'))
        self.assertFalse(self.w.at_war('Blue', 'Malay'))

    def test_a_trade_pact_opens_the_lanes_and_records_the_split(self):
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('trade_pact', .6)]))
        self.assertEqual(self.w.stance('Blue', 'Malay'), TRADE)
        self.assertAlmostEqual(
            self.w.relation('Blue', 'Malay').pact['split'], .6)

    def test_signing_anything_is_worth_a_little_to_the_standing(self):
        before = self.w.regard('Blue', 'Malay')
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('credits', 100)]))
        self.assertGreater(self.w.regard('Blue', 'Malay'), before)

    def test_it_is_written_into_the_chronicle(self):
        self.w.enact(Deal(proposer='Blue', other='Malay',
                          give=[Clause('credits', 100)], reason='test'))
        self.assertTrue(any(e[1] == 'agreement'
                            for e in self.w.chronicle.events))


class DraftingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_a_country_that_is_winning_proposes_no_peace(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.ships = [s for s in self.w.ships if s.side != 'Malay']
        for u in self.w.infantry:
            if u.side == 'Malay':
                u.regiments = []
        self.assertIsNone(self.w.draft_peace('Blue'))

    def test_a_country_being_taken_apart_proposes_one(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.money['Blue'] = 40_000.0
        self.w.ships = [s for s in self.w.ships if s.side != 'Blue']
        for u in self.w.infantry:
            if u.side == 'Blue':
                u.regiments = []
        deal = self.w.draft_peace('Blue')
        self.assertIsNotNone(deal)
        self.assertIn('peace', [c.kind for c in deal.give])

    def test_money_comes_before_ground(self):
        """A government that can buy its way out of a war should."""
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.money['Blue'] = 80_000.0
        self.w.ships = [s for s in self.w.ships if s.side != 'Blue']
        deal = self.w.draft_peace('Blue')
        self.assertIsNotNone(deal)
        self.assertNotIn('cede', [c.kind for c in deal.clauses()])

    def test_a_broke_country_offers_ground_instead(self):
        """Measured: without this, no war in the sector ever ended at
        a table — a country losing badly is also a country that is
        broke, so the only offer it could make was one it could not
        afford."""
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.money['Blue'] = 0.0
        self.w.ships = [s for s in self.w.ships if s.side != 'Blue']
        for u in self.w.infantry:
            if u.side == 'Blue':
                u.regiments = []
        deal = self.w.draft_peace('Blue')
        self.assertIsNotNone(deal)
        self.assertIn('cede', [c.kind for c in deal.clauses()])

    def test_it_never_offers_the_seat_of_government(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.money['Blue'] = 0.0
        self.w.ships = [s for s in self.w.ships if s.side != 'Blue']
        deal = self.w.draft_peace('Blue')
        seat = self.w.powers['Blue'].capital
        if deal is not None:
            for clause in deal.clauses():
                self.assertNotEqual(clause.base, seat)

    def test_nobody_offers_credits_he_cannot_pay(self):
        self.w.set_stance('Blue', 'Malay', WAR, 'test')
        self.w.ships = [s for s in self.w.ships if s.side != 'Blue']
        self.w.money['Blue'] = 0.0
        deal = self.w.draft_peace('Blue')
        if deal is not None:
            for clause in deal.clauses():
                self.assertNotEqual(clause.kind, 'credits')

    def test_a_country_at_peace_seeks_no_allies(self):
        self.assertIsNone(self.w.draft_alliance('Malay'))

    def test_an_ally_has_to_be_fighting_the_same_enemy(self):
        self.w.set_stance('Malay', 'Tayabas', WAR, 'test')
        deal = self.w.draft_alliance('Malay')
        if deal is not None:
            self.assertTrue(set(self.w.enemy_order('Malay'))
                            & set(self.w.enemy_order(deal.other)))

    def test_a_shared_enemy_makes_an_alliance_worth_proposing(self):
        self.w.set_stance('Malay', 'Tayabas', WAR, 'test')
        self.w.set_stance('Red', 'Tayabas', WAR, 'test')
        deal = self.w.draft_alliance('Malay')
        self.assertIsNotNone(deal)
        self.assertEqual([c.kind for c in deal.give], ['alliance'])

    def test_a_country_at_war_does_not_shop_for_a_non_aggression_pact(self):
        self.w.set_stance('Abra', 'Malay', WAR, 'test')
        self.assertIsNone(self.w.draft_security('Abra'))

    def test_a_pact_is_only_proposed_to_somebody_not_at_odds_with_you(self):
        for other in self.w.powers:
            if other != 'Abra':
                self.w.adjust_opinion('Abra', other, -5.0)
        self.assertIsNone(self.w.draft_pact('Abra'))

    def test_a_country_keeps_only_so_many_pacts(self):
        side = 'Abra'
        want = self.w.pacts_wanted(side)
        self.assertGreaterEqual(want, 1)
        signed = 0
        for other in self.w.powers:
            if other == side or signed >= want:
                continue
            self.w.set_stance(side, other, TRADE, 'test')
            signed += 1
        self.assertIsNone(self.w.draft_pact(side))

    def test_a_bigger_country_can_keep_more_of_them(self):
        self.assertGreater(self.w.pacts_wanted('Malay'),
                           self.w.pacts_wanted('Abra'))

    def test_the_partner_is_chosen_for_the_lane_and_not_the_register(self):
        """Measured: ranked on the standing alone, every power in the
        sector proposed to the same country on the first morning,
        because opinion opens at zero and the tie fell to whoever was
        first in the register — which is the player."""
        deal = self.w.draft_pact('Malay')
        self.assertIsNotNone(deal)
        rest = [o for o in self.w.powers
                if o not in (deal.other, 'Malay')
                and self.w.regard('Malay', o) >= 0]
        for other in rest:
            self.assertGreaterEqual(
                self.w.pact_worth('Malay', deal.other, .5),
                self.w.pact_worth('Malay', other, .5))


class DespatchTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.deal = Deal(proposer='Malay', other=self.w.me, opened=self.w.time,
                         give=[Clause('credits', 400)])

    def test_an_offer_to_the_player_waits_on_his_desk(self):
        self.assertFalse(self.w.offer_deal(self.deal))
        self.assertEqual(len(self.w.despatches), 1)

    def test_accepting_it_enacts_it(self):
        before = self.w.money[self.w.me]
        self.w.send_despatch(self.deal)
        self.assertTrue(self.w.answer_despatch(self.deal.despatch, True))
        self.assertAlmostEqual(self.w.money[self.w.me], before+400)
        self.assertFalse(self.w.despatches)

    def test_refusing_it_does_not(self):
        before = self.w.money[self.w.me]
        self.w.send_despatch(self.deal)
        self.assertFalse(self.w.answer_despatch(self.deal.despatch, False))
        self.assertAlmostEqual(self.w.money[self.w.me], before)
        self.assertFalse(self.w.despatches)

    def test_an_offer_nobody_answered_is_withdrawn(self):
        self.w.send_despatch(self.deal)
        self.w.time += self.w.DESPATCH_STANDS+1
        self.w.lapse_despatches()
        self.assertFalse(self.w.despatches)

    def test_the_desk_does_not_fill_up(self):
        """Measured: seven countries proposed a pact on the first
        morning and went on re-proposing for the whole campaign."""
        for _n in range(self.w.DESK_LIMIT+4):
            self.w.send_despatch(Deal(proposer='Malay', other=self.w.me,
                                      opened=self.w.time))
        self.assertEqual(len(self.w.despatches), self.w.DESK_LIMIT)

    def test_an_offer_between_two_staffs_is_settled_at_once(self):
        deal = Deal(proposer='Malay', other='Tayabas', opened=self.w.time,
                    give=[Clause('credits', 4000)])
        self.assertTrue(self.w.offer_deal(deal))
        self.assertFalse(self.w.despatches)

    def test_answering_something_that_is_not_there_does_nothing(self):
        self.assertIsNone(self.w.answer_despatch(999, True))


class ConferenceTests(unittest.TestCase):
    def test_the_same_question_is_not_put_twice_in_a_day(self):
        """Measured: Red put the identical peace offer to the player
        eight times in three days, once every conference."""
        w = quiet()
        w.time = 100.0
        self.assertTrue(w.may_ask('Blue', 'Malay'))
        w._asked[w.pair('Blue', 'Malay')] = w.time
        self.assertFalse(w.may_ask('Blue', 'Malay'))
        w.time += w.ASK_AGAIN
        self.assertTrue(w.may_ask('Blue', 'Malay'))

    def test_a_conference_runs_on_its_own_clock(self):
        w = quiet()
        w._chancellery_at = w.time+10.0
        self.assertEqual(w.run_chancellery(), 0)
        w.time += 20.0
        w.run_chancellery()
        self.assertGreater(w._chancellery_at, w.time)

    def test_the_player_proposes_nothing_by_himself(self):
        w = quiet()
        w._chancellery_at = 0.0
        w.run_chancellery()
        self.assertFalse(any(d.proposer == w.me for d in w.despatches))

    def test_sitting_down_cools_the_sector(self):
        w = quiet()
        w.adjust_opinion('Malay', 'Tayabas', -40.0)
        w._chancellery_at = 0.0
        w.time = 5*1440.0
        w.run_chancellery()
        self.assertGreater(w.regard('Malay', 'Tayabas'), -40.0)


class OrderOfBattleTests(unittest.TestCase):
    """What a realm opens with, and the fact that nothing caps it.

    This replaces the laying-up tests. **There is no establishment
    any more.** It existed so a staff had a number to build up to and
    pay off down to, and it meant every campaign dealt the same
    thirteen fleets and then held them there — a realm that rolled
    high would have discharged the difference by the end of day one.
    A realm now opens on a roll and grows for as long as its trade
    will carry it.
    """

    def setUp(self):
        self.w = quiet()
        self.side = 'Malay'

    def test_every_realm_puts_one_battleship_to_sea(self):
        """A capital ship decides an action against anything without
        one, so a realm that has none is not weaker — it is out of
        the fight entirely."""
        for side in self.w.powers:
            with self.subTest(side):
                self.assertEqual(
                    sum(1 for s in self.w.ships
                        if s.side == side and s.kind == 'BB'), 1)

    def test_every_realm_puts_three_transports_to_sea(self):
        """Lift is what turns a navy into something that can take
        ground. Measured when it was one for the small realms: eight
        of the thirteen could reach no objective in the sector."""
        for side in self.w.powers:
            with self.subTest(side):
                self.assertEqual(
                    sum(1 for s in self.w.ships
                        if s.side == side and s.kind == 'AP'),
                    self.w.TRANSPORTS)

    def test_the_rolled_fleet_stays_inside_its_band(self):
        for side in self.w.powers:
            band = self.w.naval_band(side)
            for kind, (lo, hi) in band.items():
                with self.subTest(side=side, kind=kind):
                    have = sum(1 for s in self.w.ships
                               if s.side == side and s.kind == kind)
                    self.assertGreaterEqual(have, lo)
                    self.assertLessEqual(have, hi)

    def test_the_rolled_army_stays_inside_its_band(self):
        for side in self.w.powers:
            band = self.w.army_band(side)
            for arm, (lo, hi) in band.items():
                with self.subTest(side=side, arm=arm):
                    have = sum(1 for u in self.w.infantry
                               if u.side == side and u.kind == arm and u.alive)
                    self.assertGreaterEqual(have, lo)
                    self.assertLessEqual(have, hi)

    def test_two_campaigns_deal_different_sectors(self):
        """The whole point of rolling. The chart is the same sector
        every time — the thirteen countries on it are not."""
        other = quiet(seed=4)
        mine = {s: sum(1 for x in self.w.ships if x.side == s and not x.convoy)
                for s in self.w.powers}
        theirs = {s: sum(1 for x in other.ships if x.side == s and not x.convoy)
                  for s in other.powers}
        self.assertNotEqual(mine, theirs)

    def test_the_same_seed_deals_the_same_sector(self):
        again = quiet()
        for side in self.w.powers:
            with self.subTest(side):
                self.assertEqual(
                    sum(1 for s in self.w.ships if s.side == side),
                    sum(1 for s in again.ships if s.side == side))

    def test_every_realm_has_a_character(self):
        for side, power in self.w.powers.items():
            with self.subTest(side):
                self.assertIn(power.navy, self.w.NAVAL_CHARACTER)
                self.assertIn(power.army, self.w.ARMY_CHARACTER)

    def test_the_bands_overlap_so_a_small_realm_can_match_a_great_one(self):
        """`Malay` on eight settlements at the bottom of its band and
        a city-state at the top of its is the fight the whole scheme
        exists for."""
        big = self.w.naval_band('Malay')
        small = self.w.naval_band('Abra')
        self.assertLessEqual(sum(lo for lo, _hi in big.values()),
                             sum(hi for _lo, hi in small.values())
                             + self.w.TRANSPORTS)

    def test_a_character_leans_the_roll_it_is_given(self):
        """A flotilla draws from the upper half of its destroyer band
        and the lower half of its battleship band."""
        self.assertGreater(
            self.w.NAVAL_CHARACTER['Flotilla']['DD'],
            self.w.NAVAL_CHARACTER['Battle fleet']['DD'])
        self.assertGreater(
            self.w.NAVAL_CHARACTER['Battle fleet']['BB'],
            self.w.NAVAL_CHARACTER['Flotilla']['BB'])

    def test_the_yards_have_nothing_to_build_up_to(self):
        """There is no ceiling: a realm wants a bigger fleet for as
        long as it can pay for one."""
        self.assertFalse(hasattr(self.w, 'fleet_establishment'))
        self.assertFalse(hasattr(self.w, 'lay_up_fleet'))
        self.assertFalse(hasattr(self.w, 'army_wanted'))
        self.assertFalse(hasattr(self.w, 'army_stand_down'))

    def test_it_buys_toward_the_shape_its_character_wants(self):
        shape = self.w.fleet_shape(self.side)
        self.assertAlmostEqual(sum(shape.values()), 1.0)
        # With nothing afloat it reaches for the heaviest thing it
        # has a taste for, which is how a staff saves for a capital
        # ship instead of filling the yard with escorts.
        want = self.w.next_hull(self.side, {k: 0 for k in shape})
        self.assertEqual(want, max(shape, key=shape.get))

    def test_a_class_it_has_none_of_is_the_one_it_reaches_for(self):
        """The shares are of the fleet, not absolute counts, so a
        glut has to be measured against the shape rather than against
        a number: forty of everything is not a surplus when the
        target is a proportion of a hundred and sixty."""
        shape = self.w.fleet_shape(self.side)
        for missing in shape:
            even = {k: max(1, round(shape[k]*20)) for k in shape}
            even[missing] = 0
            with self.subTest(missing):
                self.assertEqual(self.w.next_hull(self.side, even), missing)


class PersistenceTests(unittest.TestCase):
    def test_a_despatch_survives_a_save(self):
        import json
        import tempfile
        w = quiet()
        w.send_despatch(Deal(proposer='Malay', other=w.me, opened=w.time,
                             give=[Clause('credits', 250)],
                             reason='test'))
        path = os.path.join(tempfile.mkdtemp(), 'save.json')
        w.save(path)
        back = World.load(path)
        self.assertEqual(len(back.despatches), 1)
        self.assertEqual(back.despatches[0].give[0].amount, 250)
        self.assertEqual(back.despatches[0].reason, 'test')
        with open(path, encoding='utf8') as f:
            self.assertIn('chancellery', json.load(f))

    def test_opinion_survives_a_save(self):
        import tempfile
        w = quiet()
        w.adjust_opinion('Malay', 'Tayabas', -22.0)
        path = os.path.join(tempfile.mkdtemp(), 'save.json')
        w.save(path)
        self.assertAlmostEqual(World.load(path).regard('Malay', 'Tayabas'),
                               -22.0)

    def test_a_save_without_a_chancellery_still_loads(self):
        w = quiet()
        w.load_chancellery(None)
        self.assertEqual(w.despatches, [])
        self.assertTrue(w.powers['Malay'].temper)


class TradePactTests(unittest.TestCase):
    """Phase 5: what a pact is actually for.

    Eight of them were signed in a ten-day campaign and every one was
    worth nothing to either signatory, because two side-equality
    guards shut the lane: a cargo that crossed a border was recalled
    on the tick it crossed. This is the half of the economy the
    project opened with — convoys between two realms, paying both on
    terms they agreed.
    """

    def setUp(self):
        self.w = quiet()
        self.a, self.b = self.w.me, 'Malay'
        self.w.enact(Deal(proposer=self.a, other=self.b,
                          give=[Clause('trade_pact', .5)]))

    def test_the_terms_say_whose_share_is_whose(self):
        """A relation stores its pair sorted, so a bare number could
        not say which end of the pact 40% belonged to."""
        self.w.enact(Deal(proposer=self.b, other='Tayabas',
                          give=[Clause('trade_pact', .3)]))
        self.assertAlmostEqual(self.w.pact_share(self.b, 'Tayabas'), .3)
        self.assertAlmostEqual(self.w.pact_share('Tayabas', self.b), .7)

    def test_there_is_no_share_without_a_pact(self):
        self.assertIsNone(self.w.pact_share(self.a, 'Abra'))

    def test_a_pact_that_has_lapsed_pays_nothing(self):
        self.w.time += self.w.PACT_TERM+1
        self.assertIsNone(self.w.pact_share(self.a, self.b))

    def test_a_cargo_may_cross_a_border_now(self):
        theirs = next(i for i in holdings(self.w, self.b) if i.naval)
        self.assertTrue(self.w.trades_with(self.a, theirs.side))

    def test_a_cargo_is_recalled_when_the_pact_is_not_there(self):
        theirs = next(i for i in holdings(self.w, 'Abra') if i.naval)
        self.assertFalse(self.w.trades_with(self.a, theirs.side))

    def sail_one(self, trade=0, material='', amount=0.0, split=.5):
        home = self.w.home_port(self.a)
        theirs = next(i for i in holdings(self.w, self.b) if i.naval)
        hull = self.w.sail_convoy(self.a, home, theirs, cargo=0, trade=trade,
                                  goods='Copra', material=material,
                                  amount=amount, consignee=self.b, split=split)
        self.assertIsNotNone(hull, 'no bottom on the register')
        return hull, theirs

    def test_credits_are_split_on_arrival(self):
        hull, _place = self.sail_one(trade=100)
        before = self.w.money[self.a], self.w.money[self.b]
        self.w.resolve_convoy(hull, True)
        paid = 100*self.w.tuning['trade_credits']
        self.assertAlmostEqual(self.w.money[self.a], before[0]+paid*.5)
        self.assertAlmostEqual(self.w.money[self.b], before[1]+paid*.5)

    def test_tonnage_is_split_on_arrival(self):
        hull, _place = self.sail_one(material='Iron', amount=60.0)
        before = (self.w.stock[self.a]['Iron'], self.w.stock[self.b]['Iron'])
        self.w.resolve_convoy(hull, True)
        self.assertAlmostEqual(self.w.stock[self.a]['Iron'], before[0]+30)
        self.assertAlmostEqual(self.w.stock[self.b]['Iron'], before[1]+30)

    def test_the_terms_are_honoured_and_not_assumed(self):
        hull, _place = self.sail_one(trade=100, split=.8)
        before = self.w.money[self.a], self.w.money[self.b]
        self.w.resolve_convoy(hull, True)
        paid = 100*self.w.tuning['trade_credits']
        self.assertAlmostEqual(self.w.money[self.a], before[0]+paid*.8)
        self.assertAlmostEqual(self.w.money[self.b], before[1]+paid*.2)

    def test_a_domestic_sailing_still_keeps_all_of_it(self):
        home = self.w.home_port(self.a)
        mine = next(i for i in holdings(self.w, self.a)
                    if i.naval and i is not home)
        hull = self.w.sail_convoy(self.a, home, mine, cargo=0, trade=100,
                                  goods='Copra')
        before = self.w.money[self.a]
        self.w.resolve_convoy(hull, True)
        self.assertAlmostEqual(self.w.money[self.a],
                               before+100*self.w.tuning['trade_credits'])

    def test_a_cargo_sunk_abroad_pays_nobody(self):
        hull, _place = self.sail_one(trade=100)
        before = self.w.money[self.b]
        self.w.resolve_convoy(hull, False)
        self.assertAlmostEqual(self.w.money[self.b], before)


class MaterialClauseTests(unittest.TestCase):
    """Buying a cargo of iron, which the design says you cannot do.

    The reconciliation is that there is still no market: you negotiate
    a *shipment* out of ground somebody else holds, it costs you a
    relationship as well as credits, and it has to cross water. Bought
    iron can be sunk.
    """

    def setUp(self):
        self.w = quiet()
        self.buyer, self.seller = self.w.me, 'Malay'

    def clause(self, tons=80.0, kind='Iron'):
        return Clause('material', tons, item=kind)

    def test_it_is_worth_more_to_a_government_that_is_short(self):
        self.w.stock[self.buyer]['Iron'] = 0.0
        hungry = self.w.material_worth(self.buyer, 'Iron', 80)
        self.w.stock[self.buyer]['Iron'] = 400.0
        full = self.w.material_worth(self.buyer, 'Iron', 80)
        self.assertGreater(hungry, full)

    def test_performing_it_puts_a_hull_to_sea(self):
        self.w.stock[self.seller]['Iron'] = 500.0
        before = len([s for s in self.w.ships if s.convoy])
        hull = self.w.perform(self.clause(), self.seller, self.buyer)
        self.assertIsNotNone(hull)
        self.assertEqual(hull.side, self.buyer)
        self.assertEqual(hull.material, 'Iron')
        self.assertGreater(len([s for s in self.w.ships if s.convoy]), before)

    def test_the_seller_parts_with_it_at_once(self):
        self.w.stock[self.seller]['Iron'] = 500.0
        self.w.perform(self.clause(), self.seller, self.buyer)
        self.assertAlmostEqual(self.w.stock[self.seller]['Iron'], 420.0)

    def test_the_buyer_is_paid_only_on_arrival(self):
        self.w.stock[self.seller]['Iron'] = 500.0
        before = self.w.stock[self.buyer]['Iron']
        hull = self.w.perform(self.clause(), self.seller, self.buyer)
        self.assertAlmostEqual(self.w.stock[self.buyer]['Iron'], before)
        self.w.resolve_convoy(hull, True)
        self.assertAlmostEqual(self.w.stock[self.buyer]['Iron'], before+80)

    def test_bought_iron_can_be_sunk(self):
        self.w.stock[self.seller]['Iron'] = 500.0
        before = self.w.stock[self.buyer]['Iron']
        hull = self.w.perform(self.clause(), self.seller, self.buyer)
        self.w.resolve_convoy(hull, False)
        self.assertAlmostEqual(self.w.stock[self.buyer]['Iron'], before)

    def test_nobody_ships_what_he_does_not_have(self):
        self.w.stock[self.seller]['Iron'] = 0.0
        self.assertIsNone(self.w.perform(self.clause(), self.seller, self.buyer))

    def test_a_shortage_makes_somebody_go_shopping(self):
        self.w.stock[self.buyer]['Iron'] = 0.0
        self.w.stock[self.seller]['Iron'] = 900.0
        self.w.money[self.buyer] = 40_000.0
        deal = self.w.draft_purchase(self.buyer)
        self.assertIsNotNone(deal)
        self.assertEqual([c.kind for c in deal.take], ['material'])
        self.assertEqual(deal.take[0].item, 'Iron')

    def test_nobody_sells_down_into_his_own_shortage(self):
        for side in self.w.powers:
            self.w.stock[side]['Iron'] = 10.0
        self.w.money[self.buyer] = 40_000.0
        deal = self.w.draft_purchase(self.buyer)
        if deal is not None:
            self.assertNotEqual(deal.take[0].item, 'Iron')


class ReadingTests(unittest.TestCase):
    """What the player is told, without drawing anything.

    The project keeps no rendering tests, so these exercise the two
    pieces of the interface that are judgement rather than drawing:
    which standing a number reads as, and which offer is on top.
    """

    class Desk:
        """Only what the two methods under test touch."""

        from panels import CommandPanels
        STANDINGS = CommandPanels.STANDINGS
        standing_word = CommandPanels.standing_word
        from command_ui import OperationsUI
        current_despatch = OperationsUI.current_despatch

        def __init__(self, world):
            self.world = world

    def setUp(self):
        self.w = quiet()
        self.desk = self.Desk(self.w)

    def test_the_standing_reads_as_a_word(self):
        self.assertEqual(self.desk.standing_word('Malay'), 'correct')
        self.w.adjust_opinion(self.w.me, 'Malay', -50.0)
        self.assertEqual(self.desk.standing_word('Malay'), 'hostile')
        self.w.adjust_opinion(self.w.me, 'Malay', 100.0)
        self.assertEqual(self.desk.standing_word('Malay'), 'friendly')

    def test_the_worst_possible_standing_still_has_a_word(self):
        self.w.adjust_opinion(self.w.me, 'Malay', -1000.0)
        self.assertEqual(self.desk.standing_word('Malay'), 'hostile')

    def test_the_card_shows_the_offer_at_the_top_of_the_pile(self):
        first = Deal(proposer='Malay', other=self.w.me, opened=self.w.time)
        second = Deal(proposer='Abra', other=self.w.me, opened=self.w.time)
        self.w.send_despatch(first)
        self.w.send_despatch(second)
        self.assertIs(self.desk.current_despatch(), first)

    def test_it_shows_nothing_when_the_desk_is_empty(self):
        self.assertIsNone(self.desk.current_despatch())

    def test_a_clause_says_what_it_is(self):
        self.assertIn('credits', str(Clause('credits', 250)))
        self.assertIn('7', str(Clause('non_aggression', 7*1440.0)))
        self.assertIn('50%', str(Clause('trade_pact', .5)))
        self.assertEqual(str(Clause('peace')), 'peace')


class ScopeTests(unittest.TestCase):
    """What the plan named and this phase deliberately does not do."""

    def test_the_clauses_that_nothing_would_read_are_not_offered(self):
        from chancellery import CLAUSES
        # `material` was out in Phase 4 for want of a way to deliver
        # it; Phase 5 gave it one and it is in. These two stay out
        # because nothing in the simulation would read either: there
        # is no rule against sailing through somebody's water, and an
        # embargo has nothing to forbid that a pact does not already
        # govern.
        for absent in ('passage', 'embargo'):
            self.assertNotIn(absent, CLAUSES)
        self.assertIn('material', CLAUSES)

    def test_every_mutual_clause_is_a_clause(self):
        from chancellery import CLAUSES
        for kind in MUTUAL:
            self.assertIn(kind, CLAUSES)

    def test_every_clause_kind_can_be_performed(self):
        w = quiet()
        place = next(i for i in holdings(w, 'Malay'))
        for kind in CLAUSES_UNDER_TEST:
            clause = Clause(kind, amount=.5 if kind == 'trade_pact' else 100.0,
                            base=place.id)
            self.assertIsNotNone(w.perform(clause, 'Malay', 'Blue'), kind)


CLAUSES_UNDER_TEST = ('credits', 'cede', 'peace', 'non_aggression',
                      'alliance', 'trade_pact')


if __name__ == '__main__':
    unittest.main()
