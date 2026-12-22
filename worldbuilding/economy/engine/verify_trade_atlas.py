"""Audit a generated trade edition against its source save and exercise the offline UI."""

import argparse
from collections import Counter
from datetime import date, timedelta
from math import ceil, floor, hypot
from pathlib import Path

import shapely as geo
from playwright.sync_api import sync_playwright
from shapely.affinity import translate

from build_economic_atlas import embedded_json
from build_trade_atlas import ATLAS_NAME, HERE, PROJECT_NAME, SOURCE, read_json
from trade_economy import FOOD, fits
from trade_network import land_geometry
from trade_policy import Diplomacy


def verify(project, source, case=0):
    world = next(f["world"] for f in project["frames"] if f["id"] == project["active"])
    base = next(f["world"] for f in source["frames"] if f["id"] == source["active"])
    market = ([world["economy"]["market"]] + world["economy"].get("market_cases", []))[case]
    assert {k: v for k, v in world.items() if k != "economy"} == {k: v for k, v in base.items() if k != "economy"}
    assert {k: v for k, v in world["economy"].items() if k not in {"market", "market_cases"}} == base["economy"]
    assert len(market["profiles"]) == len(base["nations"]) == 38
    for profile in market["profiles"].values():
        assert profile["population"] == profile["rural_population"] + sum(profile["settlements"].values())
    assert len(market["months"]) == 12
    land = land_geometry(world["pieces"])
    width = market["width"]
    shore_free = geo.union_all([translate(land, xoff=width*j) for j in (-1, 0, 1)]).buffer(-.006)
    interior = land.buffer(.006)
    geo.prepare(shore_free)
    geo.prepare(interior)
    routes = {r["id"]: r for r in market["routes"]}
    ports = {r["id"]: r for r in market["ports"]}
    passages = {r["id"]: r for r in market["passages"]}
    wrapped = set()
    for route in routes.values():
        path = route["path"]
        assert all(0 <= p[1] <= market["height"] for p in path)
        assert all(abs(a[0]-b[0]) < width/2 for a, b in zip(path, path[1:]))
        if route["mode"] != "land":
            assert not shore_free.intersects(geo.LineString(path)), route["id"]
            assert route["mode"] in ports[route["from_port"]]["capacity"]
            assert route["mode"] in ports[route["to_port"]]["capacity"]
            assert abs(sum(hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(path, path[1:])) * project["km"] - route["km"]) < .1
        else:
            assert interior.covers(geo.LineString(path)), route["id"]
        if route["wrap"]:
            wrapped.add(route["id"])
            assert any(p[0] < 0 or p[0] > width for p in path)
    shipped, delivered, pending, handled, straits = (Counter() for _ in range(5))
    departures, arrivals = {}, {}
    past_year = []
    pilot = []
    diplomacy = Diplomacy(market["profiles"], world["economy"]["catalog"], market["scenario_config"])
    zones = {z["id"]: z for z in market["rules"]["zones"]}
    for index, row in enumerate(market["shipments"]):
        assert index == row["id"] and row["from"] != row["to"] and row["tonnes"] > 0
        depart, arrives = map(date.fromisoformat, (row["depart"], row["eta"]))
        assert depart < arrives
        a, b, c, n, m, qty = (row[k] for k in ("from", "to", "commodity", "departure_month", "arrival_month", "tonnes"))
        assert n == depart.month and m == (arrives.year - market["year"]) * 12 + arrives.month
        assert not diplomacy.terms(a, b, c, n, market["profiles"])["blocked"], row
        shipped[n, a, c] += qty
        delivered[m, b, c] += qty
        departures.setdefault(n, set()).add(index)
        arrivals.setdefault(m, set()).add(index)
        for month in range(n, m):
            pending[month, b, c] += qty
        if m > 12:
            past_year.append(index)
        route = routes[row["route"]]
        if route["mode"] != "land":
            for month, port in ((n, route["from_port"]), (m, route["to_port"])):
                for mode in ("total", route["mode"]):
                    handled[month, port, mode] += qty
            for gate, month in row["crossings"].items():
                assert n <= month <= m and gate in route["passages"]
                straits[month, gate] += qty
                assert not any(gate in event.get("close_passages", []) and event.get("first_month", 1) <= month <= event.get("last_month", 12)
                               for event in market["rules"]["disruptions"])
            for zone, (start, finish) in route.get("zones", {}).items():
                rule = zones[zone]
                days = (arrives - depart).days
                start_day = depart + timedelta(days=floor(start * days))
                finish_day = depart + timedelta(days=ceil(finish * days))
                first_month = (start_day.year - market["year"]) * 12 + start_day.month
                last_month = (finish_day.year - market["year"]) * 12 + finish_day.month
                assert last_month < rule.get("first_month", 1) or first_month > rule.get("last_month", 12), row
        if b == "06A" and c == "oil":
            pilot.append(row)
    assert market["in_transit_year_end"] == past_year
    assert wrapped and any(s["route"] in wrapped for s in market["shipments"])
    assert pilot and any(s.get("destination") and "Kampong Rovel" in market["feeders"][s["destination"]]["place"] for s in pilot)
    assert market["shipments"] and any(straits.values())
    previous = {}
    program_history = {}
    balanced = market["scenario_config"].get("balance_rules")
    for month in market["months"]:
        n = month["month"]
        assert set(month["departures"]) == departures.get(n, set())
        assert set(month["arrivals"]) == arrivals.get(n, set())
        for realm, goods in month["goods"].items():
            for c, item in goods.items():
                assert fits(item["open"], previous.get((realm, c), item["open"]))
                assert fits(item["departed"], shipped[n, realm, c])
                assert fits(item["arrived"], delivered[n, realm, c])
                assert fits(item["in_transit"], pending[n, realm, c])
                total = item["open"] + item["produced"] + item["arrived"] - item["storage_loss"]
                assert fits(total - sum(item["use"]) - item["substitute_out"] - item["input"] - item["departed"]
                            - item.get("procurement_used", 0), item["close"])
                if "available_for_export" in item:
                    assert item["departed"] <= item["available_for_export"] + .0001
                assert item["close"] >= 0
                previous[realm, c] = item["close"]
            if balanced:
                fulfilled = sum(sum(goods[c]["substituted"]) for c in FOOD)
                used = sum(goods[c]["substitute_out"] for c in FOOD)
                assert .76 * used <= fulfilled + .0002 and fulfilled <= used + .0002
            else:
                assert fits(sum(goods["rice"]["substituted"]), goods["wheat"]["substitute_out"])
                assert fits(sum(goods["wheat"]["substituted"]), goods["rice"]["substitute_out"])
        for p, data in ports.items():
            for mode, capacity in {"total": data["monthly_tonnes"], **data["capacity"]}.items():
                actual = month["ports"].get(p, {}).get(mode, 0)
                assert fits(actual, handled[n, p, mode]) and actual <= capacity
        for p, data in passages.items():
            assert fits(month["passages"].get(p, 0), straits[n, p]) and straits[n, p] <= data["monthly_tonnes"] + .0001
        money = month["bank_reserves"] + sum(r["foreign_reserves"] + sum(r["cash"].values()) for r in month["realms"].values())
        assert fits(money, market["opening_money"])
        for realm, programs in month.get("programs", {}).items():
            orders = programs["orders"]
            ledger = month["realms"][realm]["ledger"]
            assert fits(sum(row["monthly_spent"] for row in orders), ledger.get("program_procurement_paid", 0))
            assert fits(programs["upkeep_paid"], ledger.get("expanded_force_payroll_paid", 0))
            assert programs["upkeep_paid"] <= programs["upkeep_due"]
            assert programs["trained_additions"] == sum(row["completed"] for row in orders if row["kind"] == "army")
            assert programs["commissioned_additions"] == sum(row["completed"] for row in orders if row["kind"] != "army")
            for row in orders:
                last = program_history.get(row["id"], {})
                assert last.get("completed", 0) <= row["completed"] <= row["quantity"]
                assert fits(row["spent"], last.get("spent", 0) + row["monthly_spent"])
                assert row["monthly_spent"] <= row["monthly_budget"]
                assert row["first_month"] <= n or not row["monthly_spent"]
                if row["kind"] == "army":
                    assert row["funded"] == row["completed"] + row["in_training"] <= row["quantity"]
                else:
                    actual = row["completed"] * row["required_work_months"] + row["work_months"]
                    old = last.get("completed", 0) * row["required_work_months"] + last.get("work_months", 0)
                    assert actual - old == bool(row["monthly_spent"])
                program_history[row["id"]] = row
    sample = Diplomacy(market["profiles"], world["economy"]["catalog"], {"relations": [
        {"a": "06A", "b": "05B", "stance": "war", "first_month": 4}, {"a": "06A", "b": "04B", "stance": "rival"}]})
    assert sample.terms("05B", "06A", "oil", 4, market["profiles"])["blocked"]
    assert not sample.terms("05B", "06A", "refined", 3, market["profiles"])["blocked"]
    assert sample.terms("06A", "04B", "military", 1, market["profiles"])["blocked"]
    assert not sample.terms("06A", "04B", "rice", 1, market["profiles"])["blocked"]
    assert any(0 < row["tonnes"] < 1 and row["commodity"] in {"gold", "gems", "pearls", "uranium"} for row in market["shipments"])
    assert market["readiness"]["06A"]["heavy_slips"] > 0
    print(f"Audited {market['scenario']}: {len(routes):,} lanes ({len(wrapped):,} seam crossings), 12 months, and {len(market['shipments']):,} shipments.")
    print(f"Varmeya ordered {sum(s['tonnes'] for s in pilot):,.0f} t of crude, from {len({s['from'] for s in pilot})} realms.")
    for row in program_history.values():
        print(f"{row['name']}: {row['completed']:,} completed of {row['quantity']:,}, {row['spent']:,.2f} CU spent.")


def verify_browser(atlas, project, chrome):
    embedded, _ = embedded_json(atlas.read_text(encoding="utf-8"), "campaign")
    assert embedded == project
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(chrome) if chrome.is_file() else None, headless=True)
        try:
            page = browser.new_page(offline=True, accept_downloads=True, viewport={"width": 1440, "height": 1000})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(atlas.as_uri(), timeout=40_000)
            page.locator('body[data-ready="yes"]').wait_for(timeout=35_000)
            page.locator('[data-act="section"][data-val="economy"]').click()
            page.get_by_role("heading", name="Trade routes", exact=True).wait_for()
            page.get_by_role("button", name="Open economy dashboard").click()
            page.get_by_role("heading", name="Varmeya · 1942 economy", exact=True).wait_for()
            page.get_by_role("button", name="Capacity", exact=True).click()
            page.get_by_text("Capital-ship berths", exact=True).wait_for()
            balanced = project['frames'][0]['world']['economy']['market']['scenario_config'].get('balance_rules')
            if balanced:
                page.get_by_role('button', name='Programs', exact=True).click()
                page.get_by_text('Kampong Rovel escort program', exact=True).first.wait_for()
                page.locator('[name="program-kind"]').select_option('escort')
                page.locator('[name="program-quantity"]').fill('1')
                page.get_by_role('button', name='Add to scenario draft', exact=True).click()
                page.get_by_text('Program added to the scenario draft.', exact=True).wait_for()
                with page.expect_download() as programs:
                    page.get_by_role('button', name='Download scenario draft', exact=True).click()
                added = read_json(programs.value.path())['procurement_programs'][-1]
                assert added['realm'] == '06A' and added['kind'] == 'escort' and added['quantity'] == 1
                page.get_by_role('button', name='Remove ' + added['name'], exact=True).click()
                page.get_by_text('Program removed from the scenario draft.', exact=True).wait_for()
            page.get_by_role("button", name="Relation matrix", exact=True).click()
            assert page.locator('.market-matrix tbody tr').count() == 38
            page.get_by_role('button', name='Diplomacy', exact=True).click()
            page.locator('[name="draft-stance"]').select_option('hostile')
            page.get_by_role('button', name='Set relationship', exact=True).click()
            page.get_by_text('Saved in the scenario draft.', exact=True).wait_for()
            with page.expect_download() as draft:
                page.get_by_role('button', name='Download scenario draft', exact=True).click()
            assert read_json(draft.value.path())["relations"][-1]["stance"] == "hostile"
            page.get_by_role('button', name='Mark closed waters on the map', exact=True).click()
            page.locator('#map').click(position={"x": 333, "y": 270})
            page.locator('#map').click(position={"x": 458, "y": 352})
            page.get_by_text('Marked the maritime area in the scenario draft.', exact=True).wait_for()
            with page.expect_download() as area:
                page.get_by_role('button', name='Download scenario draft', exact=True).click()
            assert len(read_json(area.value.path())["zones"][-1]["points"]) == 4
            if page.locator('[data-market-report="scenario"] option').count() > 1:
                page.locator('[data-market-report="scenario"]').select_option('1')
                page.get_by_role('button', name='Economy', exact=True).last.click()
                page.get_by_text('Compared with 1942 opening markets', exact=True).wait_for()
                page.locator('[data-market-report="scenario"]').select_option('0')
            page.locator('#modal [data-act="close"]').click()
            page.get_by_role("button", name="Varmeya crude oil").click()
            page.get_by_role("heading", name="Varmeya · Crude oil", exact=True).wait_for()
            assert page.locator('[data-market-filter="direction"]').input_value() == "imports"
            page.locator('[data-act="tradeRoute"]').first.click()
            page.get_by_text("Dispatched / expected arrival", exact=True).first.wait_for()
            page.locator('[data-market-filter="tab"]').select_option("finance")
            page.get_by_text("Foreign reserves", exact=True).wait_for()
            page.locator('[data-market-filter="month"]').select_option("12")
            assert page.locator('[data-market-filter="month"]').input_value() == "12"
            page.get_by_text("Shipment, port and passage filters", exact=True).click()
            page.locator('[data-market-filter="phase"]').select_option("arrivals")
            page.get_by_role("button", name="Clear filters").click()
            page.locator('[data-market-filter="passage"]').select_option(index=1)
            page.get_by_text("Cargo crossed this month", exact=True).wait_for()
            page.locator('[data-market-filter="port"]').select_option(index=1)
            page.get_by_text("Total monthly handling capacity", exact=True).wait_for()
            page.locator('[data-economy-filter="layer"]').select_option("Agriculture")
            page.get_by_role("heading", name="Economy", exact=True).wait_for()
            page.locator('[data-economy-filter="layer"]').select_option("marketRoutes")
            page.get_by_role("heading", name="Trade routes", exact=True).wait_for()
            with page.expect_download() as save:
                page.keyboard.press("Control+s")
            exported = read_json(save.value.path())
            assert exported["frames"][0]["world"]["economy"]["market"] == project["frames"][0]["world"]["economy"]["market"]
            assert not errors, errors
        finally:
            browser.close()
    print("Offline Atlas passed month, Varmeya oil, money ledger, port, passage, original-layer and export checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=HERE, type=Path)
    parser.add_argument("--source", default=SOURCE, type=Path)
    parser.add_argument("--check-browser", action="store_true")
    parser.add_argument("--chrome", default=Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"), type=Path)
    args = parser.parse_args()
    project = read_json(args.output / PROJECT_NAME)
    verify(project, read_json(args.source))
    matches = project["frames"][0]["world"]["economy"].get("market_cases", [])
    for case in range(1, len(matches) + 1):
        verify(project, read_json(args.source), case)
    if args.check_browser:
        verify_browser((args.output / ATLAS_NAME).resolve(), project, args.chrome)
