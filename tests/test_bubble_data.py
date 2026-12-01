"""Release boundary for the chart-only issuer facts outside the Watch ledger."""
import json

from scripts.build_neocloud_watch import load_snapshot

import pytest

from neocloud.bubble_data import LATEST_PRICE_FILE, PRICE_FILE, RPO_FILE, chart_dataset, reviewed_rpo


def test_every_rpo_has_reviewed_primary_evidence():
    for ticker, record in json.loads(RPO_FILE.read_text()).items():
        assert reviewed_rpo(ticker, record) == record
        for field in ("source_url", "supporting_passage", "evidence_status"):
            with pytest.raises(ValueError, match="reviewed primary-source evidence"):
                reviewed_rpo(ticker, {**record, field: ""})


def test_chart_returns_reconcile_to_both_dated_prices():
    source = json.loads(PRICE_FILE.read_text())
    chart = chart_dataset(load_snapshot())
    end = source["end"]
    for key, window in source["windows"].items():
        start = window["start"]
        for ticker, chart_row in chart["companies"].items():
            prices = source["companies"].get(ticker, {})
            security = source["security_ids"].get(ticker, {})
            if (start not in prices or end not in prices or security.get(start) != security.get(end)
                    or not security.get(start) or source["split_review"].get(ticker, {}).get("factor_in_windows") != 1):
                assert key not in chart_row
                continue
            obs = chart_row[key]
            assert obs["value"] == pytest.approx((prices[end] / prices[start] - 1) * 100, abs=0.005)
            assert (obs["prior_as_of"], obs["as_of"]) == (start, end)
            for date, link in [(start, "start_source_url"), (end, "source_url")]:
                archive = source["settlements"][date]["archive"]
                assert obs[link] == source["archives"][archive]["url"]
            assert obs["reviewed_at"] == source["reviewed_at"]


def test_default_uses_quarterly_revenue_and_growth():
    chart = chart_dataset(load_snapshot())
    assert chart["default_axes"] == {"x": "revenue", "y": "growth"}
    assert {"return1w", "return1m", "return3m"} <= chart["metrics"].keys()

def test_latest_issuer_returns_reconcile_to_shared_close():
    source = json.loads(LATEST_PRICE_FILE.read_text())
    chart = chart_dataset(load_snapshot())
    for ticker, company in chart["companies"].items():
        raw = source["companies"][ticker]
        records = company["latest_returns"]
        assert {"return1w", "return1m", "return3m"} <= records.keys()
        assert raw["windows"].keys() == records.keys()
        for key, window in raw["windows"].items():
            obs = records[key]
            assert obs["value"] == pytest.approx((raw["end_close"] / window["start_close"] - 1) * 100, abs=0.0001)
            assert (obs["prior_as_of"], obs["as_of"]) == (window["start"], raw["end"])
            assert obs["source_url"] == source["archives"][raw["archive"]]["url"]
            assert obs["start_source_url"] == source["archives"][window["archive"]]["url"]
            assert window["sessions"] == {"return1w":5, "return1m":21, "return3m":63, "returnytd":None}[key]
