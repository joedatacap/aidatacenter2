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


@pytest.mark.parametrize("issuer, instrument, term, source_id, expected", [
    ("agpu", "agpu-georgia", "face_amount", "agpu-georgia-acquisition", "$42.9 million deferred purchase price"),
    ("agpu", "agpu-georgia", "pricing_accounting_discount", "agpu-q3-dpp", "imputed interest rate of 17.71%"),
    ("agpu", "agpu-georgia", "parent_recourse", "agpu-georgia-epa", "by Buyer to Seller"),
    ("agpu", "agpu-georgia", "parent_recourse", "agpu-q3-guarantee", "under agreements which the Company approves in writing"),
    ("crwv", "crwv-dalton", "facility_size", "lcd-launch", "launched a $4.3 billion term loan B"),
    ("crwv", "crwv-dalton", "pricing", "bloomberg-launch", "Price Talk: SOFR+325"),
])
def test_published_terms_include_supporting_passages(site, issuer, instrument, term, source_id, expected):
    record = resource(site, "credit/instruments/" + instrument)["data"]
    assert source_id in record["terms"][term]["source_ids"]
    excerpt = record["sources"][source_id]["excerpt"]
    assert expected in excerpt
    page = BeautifulSoup((site / "research" / issuer / "index.html").read_text(), "html.parser")
    passage = page.select_one(f'[data-credit-term="{term}"] [data-credit-source="{source_id}"] blockquote')
    assert passage.get_text(strip=True) == excerpt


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


def test_decision_review_is_identical_in_public_exports(site):
    bridge_name = "companies/CRWV/decision-bridge"
    bridge = resource(site, bridge_name)
    company = resource(site, "companies/CRWV")["data"]
    snapshot = resource(site, "snapshot")["data"]
    assert bridge["data"] == company["decision_bridge"] == snapshot["companies"]["CRWV"]["decision_bridge"]
    assert bridge["edition"] == bridge["data"]["review_date"] == "2026-12-02"
    assert company["report"]["as_of"] == "2026-11-27"
    assert resource(site, "index")["data"][bridge_name] == "/watch/api/v1/" + bridge_name + ".json"
    page = BeautifulSoup((site / "research/crwv/index.html").read_text(), "html.parser")
    assert page.find("a", href="/watch/api/v1/" + bridge_name + ".json")
    assert json.loads(page.select_one("#cdb-comparison-json").get_text()) == bridge["data"]["price_comparison"]
    assert all("decision_bridge" not in other for ticker, other in snapshot["companies"].items() if ticker != "CRWV")
    assert company["underwriting"]["reference"]["price"] is None
