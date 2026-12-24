import unittest
from collections import Counter, defaultdict
from types import SimpleNamespace

import free_market as fm
from trade_economy import Month


def market(good="steel", **config):
    """One seller, a friend and a rival who both want its steel. Cash and ships are plentiful."""
    m = SimpleNamespace(config={"warfighting_features": ("prices", "sellers"), "military_industrial_stage": 8, **config}, floating=False, commodities=[good],
                        realms={r: {} for r in ("seller", "friend", "rival")}, anchor={good: 100.}, plants=defaultdict(list), stocks=Counter(), expected=Counter(),
                        prior_exports=Counter(), demand={}, recent_inputs=Counter(), global_pressure=Counter(), cash=Counter(), shipped=[])
    m.prices = {(r, good): 100. for r in m.realms}
    m.profiles = {r: {} for r in m.realms}
    m.working_inputs = lambda key: 0
    bias = {"friend": -.05, "rival": .20}
    m.diplomacy = SimpleNamespace(terms=lambda seller, buyer, *_: {"blocked": False, "bias": bias[buyer], "risk": 0, "tariff": 0})
    def quotations(seller, buyer, c, number, terms, *_):
        price = m.prices[seller, c]
        yield (price * (1 + terms["bias"]), "route", seller, {}, None, None, price, 0., 0., 0., 0., 5, terms)
    m._quotations = quotations
    m._capacity = lambda *_: (1e9, "Ships", None)
    m.campaign = SimpleNamespace(fund_order=lambda *_, **__: None, trade_credit_available=lambda *_: 0, cap=lambda *_: (1e9, "Money"), pay_import=lambda *_: None)
    def dispatch(month, buyer, c, number, quantity, option, *_):
        m.shipped.append((buyer, quantity, option[6]))
        return quantity * option[6]
    m._dispatch = dispatch
    fm.open_market(m)
    return m


def sell(m, supply, *orders):
    month, offer = Month(), Counter({("seller", "steel"): supply})
    fm.sell(m, month, 1, [(2, -urgency, i, buyer, "steel", ask) for i, (buyer, ask, urgency) in enumerate(orders)], offer, (), (), 30)
    return month


class SellerTests(unittest.TestCase):
    def test_the_best_offer_is_served_first(self):
        m = market()
        m.prices["rival", "steel"] = 200.  # the rival is desperate enough to outbid the friend
        sell(m, 10, ("friend", 10, 0), ("rival", 10, 0))
        self.assertEqual([(b, q) for b, q, _ in m.shipped], [("rival", 10)])

    def test_a_friend_wins_when_bids_are_equal(self):
        m = market()
        month = sell(m, 10, ("rival", 10, 0), ("friend", 10, 0))
        self.assertEqual([(b, q) for b, q, _ in m.shipped], [("friend", 10)])
        self.assertEqual(sum(month.reasons["rival", "steel"].values()), 10)

    def test_a_rival_can_buy_but_pays_more(self):
        m = market()
        sell(m, 100, ("friend", 10, 0), ("rival", 10, 0))
        paid = {b: p for b, _, p in m.shipped}
        self.assertEqual(paid["friend"], 100)
        self.assertAlmostEqual(paid["rival"], 110)

    def test_scarce_goods_sell_above_the_asking_price_and_plentiful_ones_do_not(self):
        paid = []
        for supply in (5, 1000):
            m = market()
            m.prices["friend", "steel"] = 180.
            sell(m, supply, ("friend", 20, 0))
            paid.append(m.shipped[0][2])
        self.assertGreater(paid[0], 120)
        self.assertEqual(paid[1], 100)

    def test_more_is_never_sold_than_the_seller_offers(self):
        m = market()
        sell(m, 15, ("friend", 10, 0), ("rival", 10, 1))
        self.assertEqual(sum(q for _, q, _ in m.shipped), 15)


    def test_basic_fuel_goes_to_the_empty_nation_before_the_rich_one_can_outbid_it(self):
        m = market("coal")
        m.prices["rival", "coal"] = 300.
        month, offer = Month(), Counter({("seller", "coal"): 100})
        for r in ("friend", "rival"):
            month.goods[r, "coal"] = {"needs": (80, 0, 0)}
        fm.sell(m, month, 1, [(0, -.9, 0, "friend", "coal", 100), (0, 0, 1, "rival", "coal", 100)], offer, (), (), 30)
        got = Counter()
        for buyer, q, _ in m.shipped:
            got[buyer] += q
        self.assertEqual(got, {"friend": 60, "rival": 40})


class PriceTests(unittest.TestCase):
    def settle(self, stock, gap, months=40):
        m, month = market(), Month()
        m.stocks["friend", "steel"] = stock
        for _ in range(months):
            m.prices["friend", "steel"] = fm.new_price(m, month, "friend", "steel", (100, 0, 0), gap, 100)
        return m.prices["friend", "steel"]

    def test_shortage_raises_prices_and_a_glut_lowers_them(self):
        self.assertAlmostEqual(self.settle(100, 0), 100, 0)
        self.assertGreater(self.settle(0, 50), 200)
        self.assertLess(self.settle(1000, 0), 60)

    def test_prices_stay_between_the_limits(self):
        m, month = market(), Month()
        m.landed["friend", "steel"], m.global_pressure["steel"] = 6, 1
        for _ in range(60):
            m.prices["friend", "steel"] = fm.new_price(m, month, "friend", "steel", (100, 0, 0), 100, 100)
        self.assertLessEqual(m.prices["friend", "steel"], 400)
        self.assertGreaterEqual(self.settle(1e9, 0), 30)

    def test_an_exporter_learns_what_the_world_pays(self):
        m, month = market(), Month()
        m.prior_exports["seller", "steel"], m.stocks["seller", "steel"], m.world_price["steel"] = 100, 200, 200
        self.assertGreater(fm.new_price(m, month, "seller", "steel", (0, 0, 0), 0, 0), 110)

    def test_dearer_materials_raise_the_price_of_factory_goods(self):
        m = market()
        m.plants["friend"] = [{"commodity": "steel", "potential_inputs_tonnes_year": {"iron": 2}}]
        m.anchor["iron"], m.prices["friend", "iron"] = 10., 20.
        self.assertAlmostEqual(fm.cost(m, "friend", "steel"), 1.5)


class PostedPriceTests(unittest.TestCase):
    def market(self, *features):
        m = market("oil", warfighting_features=("prices", "sellers", "currency", *features))
        m.floating, m.rate = True, {"seller": 2.5, "friend": 1., "rival": 1.}
        m.prior_exports.update({("seller", "oil"): 10, ("friend", "oil"): 45, ("rival", "oil"): 45})
        fm.post(m)
        return m

    def test_a_strong_currency_no_longer_prices_a_sellers_oil_out(self):
        m = self.market("posted")
        self.assertGreater(fm.own_ask(m, "seller", "oil"), 1.3 * m.posted["oil"])
        self.assertAlmostEqual(fm.ask(m, "seller", "oil"), (1 + fm.PREMIUM) * m.posted["oil"])
        self.assertGreaterEqual(fm.ask(m, "friend", "oil"), (1 - fm.DISCOUNT) * m.posted["oil"])

    def test_the_world_price_follows_all_sellers_slowly(self):
        m = self.market("posted")
        before = m.posted["oil"]
        for r in m.realms:
            m.prices[r, "oil"] *= 2
        fm.post(m)
        self.assertAlmostEqual(m.posted["oil"], before * (1 + fm.POST_PACE))

    def test_without_the_switch_everybody_asks_their_own_price(self):
        m = self.market()
        self.assertEqual(fm.ask(m, "seller", "oil"), fm.own_ask(m, "seller", "oil"))


if __name__ == "__main__":
    unittest.main()
