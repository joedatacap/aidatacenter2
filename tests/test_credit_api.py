"""Verify the credit projection through the standard release build."""
import json

from bs4 import BeautifulSoup
import pytest

from scripts.build_neocloud_watch import build


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    target = tmp_path_factory.mktemp("credit-release")
    build(base="/watch/", output=target, release=True)
    return target


def resource(site, name):
    return json.loads((site / "api/v1" / (name + ".json")).read_text())


@pytest.mark.parametrize("ticker, instrument_id, route", [
    ("CRWV", "crwv-dalton", "research/crwv"),
    ("LAMBDA", "lambda-compute-i", "research/credit/lambda-compute-i"),
    ("AGPU", "agpu-georgia", "research/agpu"),
])
def test_credit_terms_match_issuer_and_json(site, ticker, instrument_id, route):
    path = "credit/instruments/" + instrument_id
    envelope = resource(site, path)
    instrument = envelope["data"]
    assert envelope["edition"] == instrument["review_date"]
    catalog = resource(site, "credit/instruments")["data"]["instruments"]
    assert next(row for row in catalog if row["id"] == instrument_id) == instrument
    page = BeautifulSoup((site / route / "index.html").read_text(), "html.parser")
    card = page.select_one(f'[data-credit-instrument="{instrument_id}"]')
    for field, term in instrument["terms"].items():
        value = card.select_one(f'[data-credit-term="{field}"] [data-credit-value]')
        if term["value"] is not None:
            assert value.get_text(" ", strip=True) == term["value"]
    assert card.find("a", href="/watch/api/v1/" + path + ".json")
    if ticker != "LAMBDA":
        assert instrument in resource(site, "companies/" + ticker)["data"]["credit_instruments"]
        assert instrument_id in resource(site, "companies/" + ticker + "/financing")["data"]["credit_instrument_ids"]
    else:
        assert ticker not in {c["ticker"] for c in resource(site, "companies")["data"]}


def test_filed_draw_through_real_api_and_financing_sources(site):
    replay = resource(site, "credit/replay")["data"]
    before, drawn, repeated, carried = replay["steps"]
    for key in ("project_gross_cash_inflow_usd_m", "debt_added_usd_m"):
        assert [row[key] for row in replay["steps"]] == [0, 1200, 1200, 0]
    assert all(row["parent_unrestricted_cash_added_usd_m"] == 0 for row in replay["steps"])
    assert drawn["net_project_cash_usd_m"] is None
    assert before["committed_usd_m"] == 2600
    assert repeated["applied_event_ids"] == drawn["applied_event_ids"]
    assert carried["principal_balance_usd_m"] == 1555
    assert set(carried["already_in_opening_event_ids"]) >= set(drawn["applied_event_ids"])
    assert replay["sources"]["v2-crwv-q"]["url"].endswith("/crwv-20260930.htm")
    assert all(s in replay["sources"] for step in replay["steps"] for s in step["source_ids"])
