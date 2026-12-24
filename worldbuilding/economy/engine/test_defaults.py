import unittest
from types import SimpleNamespace

import banks
import currency
import defaults
from test_banks import market, month

KEY = "bank:s", "poor", "bond"


def ready(owed=40e6, **more):
    """The poor nation is six months late on a large loan from Suravena's banks."""
    m = market(warfighting_features=("currency", "lenders", "defaults"), **more)
    m.loans[KEY], m.loan_rate[KEY], m.late["poor"] = owed, .10, defaults.AFTER
    m.deposits["rich", "s"] = owed * .25
    return m


class DefaultTests(unittest.TestCase):
    def test_six_months_late_is_a_default_and_payments_stop(self):
        m = ready()
        m.late["poor"] = defaults.AFTER - 1
        defaults.start_month(m, month(), 1)
        self.assertFalse(defaults.in_default(m, "poor"))
        m.late["poor"] += 1
        defaults.start_month(m, month(), 2)
        self.assertTrue(defaults.in_default(m, "poor"))
        m.cash["poor", "fx"] = 9e6
        mo = month()
        banks.serve_loans(m, mo, 3)
        self.assertEqual(mo.finance["poor", "loan_interest_paid"], 0)
        self.assertEqual(banks.strain(m, "poor"), 1)
        self.assertNotIn("poor", banks.wishes(m, 3))

    def deal(self, m, wait=defaults.TALKS):
        defaults.start_month(m, month(), 1)
        defaults.start_month(m, month(), 1 + wait)
        return m

    def test_a_deal_waits_for_the_talks(self):
        self.assertTrue(defaults.in_default(self.deal(ready(), defaults.TALKS - 1), "poor"))
        self.assertFalse(defaults.in_default(self.deal(ready()), "poor"))

    def test_no_deal_during_a_war(self):
        self.assertTrue(defaults.in_default(self.deal(ready(stances=[(("poor", "foe"), "war")])), "poor"))

    def test_the_cut_is_capped_and_interest_falls(self):
        m = self.deal(ready())
        event = m.debt_events[-1]
        self.assertAlmostEqual(event["cut"], defaults.MOST_CUT)
        self.assertAlmostEqual(event["lost"], 24e6, 0)
        self.assertLess(m.loan_rate[KEY], .10)
        self.assertEqual(m.late["poor"], 0)

    def test_a_small_debt_is_stretched_and_not_cut(self):
        m = self.deal(ready(owed=5e6))
        self.assertEqual(m.debt_events[-1]["lost"], 0)
        self.assertGreaterEqual(m.loans[KEY], 5e6)

    def test_trade_credit_bonds_and_missed_interest_become_one_bond(self):
        m = ready(owed=2e6)
        m.loans["bank:s", "poor", "credit"], m.loan_rate["bank:s", "poor", "credit"] = 1e6, .08
        m.arrears[KEY] = 5e5
        m.config["modern_settings"] = {"defaults_RESTART": 0}
        self.deal(m)
        self.assertAlmostEqual(m.loans[KEY], 3.5e6, 0)
        self.assertEqual([k for k in m.loans if k[1] == "poor" and m.loans[k]], [KEY])
        self.assertEqual(m.arrears[KEY], 0)

    def test_the_restart_loan_brings_foreign_money_and_makes_none(self):
        m = ready()
        before, total = m.cash["poor", "fx"], currency.foreign_total(m)
        self.deal(m)
        self.assertGreater(m.cash["poor", "fx"], before)
        self.assertAlmostEqual(currency.foreign_total(m), total, 0)
        self.assertAlmostEqual(m.debt_events[-1]["restart"], m.cash["poor", "fx"] - before, 0)

    def test_afterwards_only_trade_credit_until_the_years_are_over(self):
        m = self.deal(ready(owed=5e6, scores=[(("rich", "poor"), 6)]))
        n = 1 + defaults.TALKS
        m.loans.clear()
        self.assertTrue(defaults.shut_out(m, "poor", n + defaults.SHUT - 1))
        self.assertFalse(defaults.shut_out(m, "poor", n + defaults.SHUT))
        banks.lend(m, month(), n + 1, {"poor": 5e6}, {"rich": 1e6})
        self.assertEqual({k for _, r, k in m.loans if r == "poor" and m.loans[_, r, k]}, {"credit"})

    def test_the_scar_fades(self):
        m = self.deal(ready())
        n = 1 + defaults.TALKS
        self.assertGreater(defaults.scar(m, "poor", n), defaults.scar(m, "poor", n + 60))
        self.assertEqual(defaults.scar(m, "poor", n + defaults.SCAR_LIFE), 0)
        self.assertEqual(defaults.scar(m, "rich", n), 0)

    def test_big_losses_break_a_bank_and_its_savers_lose(self):
        m = ready()
        m.deposits["rich", "s"] = 40e6
        self.deal(m)
        self.assertIn("s", m.bank_failed)
        self.assertLess(m.deposits["rich", "s"], 40e6)
        self.assertTrue(banks.balanced(m))
        self.assertGreater(m.bank_year["s", "rescued"], 0)
        n = m.bank_failed["s"]
        self.assertLess(defaults.trust(m, "s", n), .2)
        self.assertEqual(defaults.trust(m, "s", n + defaults.DISTRUST), 1)

    def test_small_losses_do_not_break_a_bank(self):
        m = ready()
        m.deposits["rich", "s"] = 10e6
        self.deal(m)
        self.assertFalse(m.bank_failed)
        self.assertEqual(m.deposits["rich", "s"], 10e6)

    def test_a_small_loss_to_savers_is_not_a_failed_bank(self):
        m = ready()
        m.deposits["rich", "s"] = 1e6 + defaults.capital(m, "s")[0] + 10e6
        m.cash["s", "crown"] = 0
        defaults.fail(m, month(), 5, "s")
        self.assertTrue(banks.balanced(m))
        self.assertEqual("s" in m.bank_failed, 1e6 / 42e6 >= defaults.FAILURE)

    def test_each_further_restart_loan_is_half(self):
        given = []
        for before in (0, 1):
            m = ready(owed=5e6)
            m.cash[banks.vault("s")] = 90e6
            m.deals = {"poor": before}
            given.append(defaults.restart(m, month(), 5, "poor"))
        self.assertAlmostEqual(given[1], given[0] / 2, 0)

    def test_after_a_deal_lenders_are_paid_before_imports(self):
        m = self.deal(ready(owed=5e6))
        n = 2 + defaults.TALKS
        m.cash["poor", "fx"] = 1e5
        mo = month()
        banks.serve_loans(m, mo, n)
        self.assertGreater(mo.finance["poor", "loan_interest_paid"], 0)
        del m.deal_month["poor"]
        m.cash["poor", "fx"] = 1e5
        mo = month()
        banks.serve_loans(m, mo, n)
        self.assertEqual(mo.finance["poor", "loan_interest_paid"], 0)

    def test_a_weak_bank_keeps_part_of_its_interest(self):
        paid = []
        for deposits in (10e6, 38e6):
            m = ready()
            m.late["poor"] = 0
            m.deposits["rich", "s"] = deposits
            mo = month()
            banks.pay_savers(m, mo, {"bank:s": 4e5, "bank:o": 0, "bank:w": 0})
            paid.append(mo.finance["rich", "saver_interest_received"] / deposits * 12)
        self.assertGreater(paid[0], defaults.THIN_RATE)
        self.assertLessEqual(paid[1], defaults.THIN_RATE + 1e-4)

    def test_the_switch_is_off_by_default_and_needs_lenders(self):
        m = market()
        m.late["poor"] = 99
        defaults.start_month(m, month(), 1)
        self.assertFalse(defaults.in_default(m, "poor"))
        with self.assertRaises(ValueError):
            defaults.open_defaults(SimpleNamespace(config={"warfighting_features": ("defaults",)}))


if __name__ == "__main__":
    unittest.main()
