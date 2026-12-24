"""Verify campaign year boundaries, project spending and offline controls."""

import argparse
from collections import Counter
from datetime import date
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from build_campaign_atlas import ARCHIVE, SUMMARY
from build_trade_atlas import ATLAS_NAME, read_json
from rebalance_world import CAMPAIGN_OUTPUT, SCENARIO
from trade_economy import fits


def verify(output, years=None):
    summary = read_json(output / SUMMARY)
    config = read_json(output / SCENARIO) if years is None else {}
    reports = summary["years"]
    assert len(reports) == (years or config["campaign_years"])
    assert len(summary["realms"]) == 38
    prior = None
    in_transit = {}
    work = {}
    program_work = {}
    program_spent = {}
    all_departures = 0
    for index, report in enumerate(reports):
        year = report["year"]
        assert year == summary["year"] + index
        with gzip.open(output / str(year) / ARCHIVE, "rt", encoding="utf-8") as archive:
            m = json.load(archive)
        rows = m["shipments"]
        assert m["campaign_offset"] == index * 12 and len(m["months"]) == 12
        assert {row["campaign_id"]: row["tonnes"] for row in rows if row["departure_month"] <= 0} == in_transit
        in_transit = {rows[i]["campaign_id"]: rows[i]["tonnes"] for i in m["in_transit_year_end"]}
        assert len(in_transit) == report["carry"]
        dep, arr = Counter(), Counter()
        for i, row in enumerate(rows):
            assert i == row["id"]
            for key, dt_key, totals, who in (("departure_month", "depart", dep, "from"), ("arrival_month", "eta", arr, "to")):
                when = date.fromisoformat(row[dt_key])
                assert row[key] == (when.year - year) * 12 + when.month
                totals[row[key], row[who], row["commodity"]] += row["tonnes"]
        departures = 0
        for mt in m["months"]:
            n = mt["month"]
            departures += len(mt["departures"])
            assert all(rows[i]["departure_month"] == n for i in mt["departures"])
            assert all(rows[i]["arrival_month"] == n for i in mt["arrivals"])
            amount = mt["bank_reserves"] + sum(s["foreign_reserves"] + sum(s["cash"].values()) for s in mt["realms"].values())
            assert fits(amount, m["opening_money"])
            for r, controls in mt["economic_controls"].items():
                finance = mt["realms"][r]
                paid = finance["ledger"].get("credit_repayment_paid", 0)
                credit = finance["ledger"].get("credit_draw_received", 0)
                assert fits(controls["opening_credit"] + credit - paid, finance["debt"])
                assert fits(controls["principal"], paid)
                assert controls["closing_fx"] == finance["foreign_reserves"]
                assert 0 <= finance["debt"] <= m["profiles"][r]["credit_limit"] + .011
                if prior:
                    assert controls["opening_fx"] == prior["realms"][r]["foreign_reserves"]
                    assert controls["opening_credit"] == prior["realms"][r]["debt"]
                projects = mt["investments"].get(r, [])
                programs = mt.get("programs", {}).get(r, {}).get("orders", [])
                assert fits(sum(x["monthly_spent"] for x in projects), finance["ledger"].get("infrastructure_investment_paid", 0))
                assert fits(sum(x["monthly_spent"] for x in programs), finance["ledger"].get("program_procurement_paid", 0))
                for x in projects:
                    previous = work.get(x["id"], 0)
                    assert x["work_months"] - previous == bool(x["monthly_spent"])
                    assert x["monthly_spent"] <= x["monthly_budget"]
                    work[x["id"]] = x["work_months"]
                for x in programs:
                    previous = program_spent.get(x["id"], 0)
                    assert fits(x["spent"], previous + x["monthly_spent"])
                    progress = x["work_months"] + x["completed"] * x["required_work_months"]
                    assert progress >= program_work.get(x["id"], 0) and x["completed"] <= x["quantity"]
                    program_work[x["id"]] = progress
                    program_spent[x["id"]] = x["spent"]
                for c, goods in mt["goods"][r].items():
                    if prior:
                        assert fits(goods["open"], prior["goods"][r][c]["close"])
                    assert fits(goods["arrived"], arr[n, r, c]) and fits(goods["departed"], dep[n, r, c])
                    result = (goods["open"] + goods["produced"] + goods["arrived"] - sum(goods["use"]) - goods["substitute_out"]
                              - goods["input"] - goods.get("investment_used", 0) - goods.get("procurement_used", 0)
                              - goods["departed"] - goods["storage_loss"])
                    assert fits(result, goods["close"]) and goods["close"] >= 0
            prior = mt
        assert departures == report["departures"]
        all_departures += departures
        print(f"Verified {year} stock, treasury, borrowing, procurement, and {departures:,} departures", flush=True)
    print(f"Verified {len(reports) * 12} continuing months across 38 realms and {all_departures:,} total departures")


def browser(output, chrome):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=str(chrome) if chrome.is_file() else None, headless=True)
        page = b.new_page(offline=True, accept_downloads=True, viewport={"width": 1440, "height": 1040})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((output / "Campaign Overview.html").resolve().as_uri(), timeout=45_000)
        page.locator('#realm').select_option('12B')
        page.locator('#metric').select_option('oil_exports')
        page.get_by_role('heading', name='Crude exported', exact=True).wait_for()
        assert page.locator('#years tr').count() == 10
        page.get_by_role('link', name='Open 1951 Atlas', exact=True).first.click()
        page.locator('body[data-ready="yes"]').wait_for(timeout=45_000)
        page.locator('[data-act="section"][data-val="economy"]').click()
        page.get_by_role('button', name='Open economy dashboard').click()
        page.get_by_role('button', name='Economic policy', exact=True).click()
        page.locator('[name="campaign-imports"]').select_option('essentials')
        page.locator('[name="campaign-repayment"]').select_option('restructured')
        page.get_by_role('button', name='Save economic policy', exact=True).click()
        page.get_by_text('Economic policy saved in the scenario draft.', exact=True).wait_for()
        page.get_by_role('button', name='Queue investment', exact=True).click()
        page.get_by_text('Investment added to the scenario draft.', exact=True).wait_for()
        with page.expect_download() as draft:
            page.get_by_role('button', name='Download scenario draft', exact=True).click()
        cfg = read_json(draft.value.path())
        assert cfg['economic_policies'][-1] == {'realm': '12B', 'first_month': 109, 'imports': 'essentials', 'repayment': 'restructured'}
        assert cfg['investment_programs'][-1]['first_month'] == 109 and cfg['investment_programs'][-1]['realm'] == '12B'
        page.locator('[data-campaign-year]').last.select_option('1942')
        page.wait_for_url('**/1942/*', timeout=45_000)
        page.locator('body[data-ready="yes"]').wait_for(timeout=45_000)
        assert not errors, errors
        b.close()
    print('Verified the offline overview, annual navigation, policy draft, and investment draft.')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=CAMPAIGN_OUTPUT)
    parser.add_argument('--years', type=int)
    parser.add_argument('--check-browser', action='store_true')
    parser.add_argument('--chrome', type=Path, default=Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe'))
    args = parser.parse_args()
    verify(args.output, args.years)
    if args.check_browser:
        browser(args.output, args.chrome)
