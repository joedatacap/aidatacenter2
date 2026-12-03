"""Actual CRWV evidence-to-decision paths; counterfactuals stay in tests."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from neocloud.coreweave_decision import PRIOR_VERSION, build_coreweave_decision
from neocloud.credit_pilot import load_credit_pilot, project_credit_instrument
from neocloud.credit_replay_example import build_credit_replay
from neocloud.underwriting import DATA, build_underwriting, load_underwriting
from scripts.build_neocloud_watch import load_snapshot
from scripts.equity_history import digest


@pytest.fixture(scope="module")
def inputs():
    watch = load_snapshot()
    model = load_underwriting("CRWV")
    legacy = json.loads((DATA / "equity/crwv.json").read_text())
    company = {
        "ticker": "CRWV",
        "underwriting": model,
        "prior_report": legacy["report"],
    }
    return company, load_credit_pilot(), build_credit_replay(watch)


def build(inputs, **kwargs):
    return build_coreweave_decision(*deepcopy(inputs), **kwargs)


def test_actual_decision_is_scoped_to_dated_reference_and_distinct_holder_new_money_actions(
    inputs,
):
    out = build(inputs)
    model = inputs[0]["underwriting"]
    base = model["computed"]["cases"][1]
    assert out["ticker"] == "CRWV"
    assert out["cutoff"] == model["cutoff"]
    assert out["review_date"] > out["cutoff"][:10]
    assert out["target_date"] == model["target_date"]
    assert out["holder"]["assessment"] == "Hold"
    assert out["new_money"]["assessment"] == "Wait"
    assert out["comparison_basis"]["reference_session"] == model["reference"]["as_of"]
    assert out["comparison_basis"]["upside_hurdle_pct"] == 30
    assert out["funding"]["base"]["return_pct"] == pytest.approx(base["return_pct"])
    assert "not today" in out["comparison_basis"]["note"]
    assert "30%" in out["change_summary"]
    assert f"{base['return_pct']:.2f}%" in out["change_summary"]


def test_actual_new_evidence_preserves_both_instruments_and_exactly_zero_current_postings(
    inputs,
):
    out = build(inputs)
    dalton, ddtl = out["instruments"]
    assert dalton["id"] == "crwv-dalton"
    assert dalton["status"] == "in_syndication"
    assert dalton["amount_usd_m"] == 4300
    assert ddtl["id"] != dalton["id"]
    assert ddtl["status"] == "draw_already_in_opening"
    assert ddtl["amount_usd_m"] == 1200
    assert ddtl["opening_facility_principal_usd_m"] == 1555
    assert ddtl["historical_gross_project_receipt_usd_m"] == 1200
    assert ddtl["historical_net_project_receipt_usd_m"] is None
    for instrument in out["instruments"]:
        assert all(value == 0 for value in instrument["movements"].values())
    assert ddtl["replay"]["already_in_opening_event_ids"]
    assert out["funding"]["status"] == "no_incremental_evidenced_funding"
    assert all(value == 0 for value in out["funding"]["delta"].values())
    assert out["funding"]["after_evidenced_events"] == out["funding"]["base"]


def test_visible_sources_include_cfo_confirmation_and_opening_statement(inputs):
    out = build(inputs)
    dalton, ddtl = out["instruments"]
    assert "ubs-cfo-20261201" in dalton["source_ids"]
    assert "v2-crwv-q" in ddtl["source_ids"]
    for instrument in out["instruments"]:
        assert all(
            key in instrument["source_register"] for key in instrument["source_ids"]
        )
    assert "December 1" in out["change_summary"]
    assert "$4.5B proposal" in out["change_summary"]
    assert "$4.3B lender offering" in out["change_summary"]
    assert "$1.2B DDTL 5.5" in out["change_summary"]
    assert "September 30" in out["change_summary"]


def test_actual_funding_shares_debt_cash_and_value_reconcile(inputs):
    out = build(inputs)
    model = inputs[0]["underwriting"]
    funding = out["funding"]
    base = funding["base"]
    reconciliation = funding["sources_and_uses"]
    assert sum(reconciliation["sources"].values()) == pytest.approx(
        sum(reconciliation["uses"].values())
    )
    assert reconciliation["residual_usd_m"] == pytest.approx(0, abs=1e-7)
    assert reconciliation["prepayments_already_in_ocf"] == 9000
    assert reconciliation["sources"]["additional_prepayments"] == 0
    assert base["gross_equity"] - base["issuance_fees"] == pytest.approx(
        base["funding_gap"]
    )
    assert base["new_shares"] * funding["issue_price_after_discount"] == pytest.approx(
        base["gross_equity"]
    )
    assert base["issuance_fees"] == pytest.approx(
        base["gross_equity"] * funding["issuance_fee_rate"]
    )
    assert base["post_financing_shares"] == pytest.approx(
        model["opening"]["shares"]
        + base["new_shares"]
        + funding["additional_award_shares_m"]
    )
    assert base["dilution_pct"] == pytest.approx(
        (1 - model["opening"]["shares"] / base["post_financing_shares"]) * 100
    )
    assert base["target_debt"] == pytest.approx(
        model["opening"]["debt"] + base["new_debt"] - base["total_principal_repayment"]
    )
    assert base["scheduled_principal_repayment"] + base[
        "modeled_new_facility_amortization"
    ] == pytest.approx(base["total_principal_repayment"])
    computed = model["computed"]["cases"][1]
    assert base["value_per_share"] == pytest.approx(
        max(0, computed["equity_value"] / base["post_financing_shares"])
    )
    assert funding["period_end"] == model["target_date"]
    assert funding["periods"][-1]["end"] == model["target_date"]
    assert funding["annual_operating"]["year"] == 2027


def test_the_dated_prior_call_is_content_verified_reproducible_and_untouched(inputs):
    path = DATA / "equity-history/versions/crwv" / f"{PRIOR_VERSION}.json"
    before = path.read_bytes()
    out = build(inputs)
    prior = out["prior_call"]
    raw = json.loads(before)
    assert prior["version_id"] == PRIOR_VERSION == digest(raw["content"])
    assert prior["reproducible"] and prior["unchanged"]
    assert prior["rating"] == raw["content"]["report"]["rating"]
    assert prior["target_12m"] == raw["content"]["report"]["target_12m"]
    assert (
        prior["expected_return_pct"] == raw["content"]["report"]["expected_return_pct"]
    )
    assert prior["release"]["published_at"].startswith("2026-11-28")
    assert prior["legacy_report"]["as_of"] == "2026-11-26"
    assert prior["legacy_report"]["target_12m"] is None
    assert path.read_bytes() == before


def test_input_packages_not_mutated_or_provider_quote_redistributed(inputs):
    before = deepcopy(inputs)
    out = build_coreweave_decision(*inputs)
    assert inputs == before
    assert out["reference"]["price"] is None
    assert f"{inputs[0]['underwriting']['reference']['price']:.2f}" not in json.dumps(
        out
    )
    assert not any("excerpt" in source for source in out["sources"].values())
    for instrument in out["instruments"]:
        assert not any(
            "excerpt" in source for source in instrument["source_register"].values()
        )
    assert "the the" not in json.dumps(out)
    assert "reference close reference" not in json.dumps(out)


def test_zero_deltas_reuse_actual_inputs_instead_of_hardcoded_7741_funding_or_target(
    inputs,
):
    changed = deepcopy(inputs)
    model = changed[0]["underwriting"]
    next(row for row in model["cases"] if row["id"] == "base")["periods"][0][
        "capex"
    ] += 100
    changed[0]["underwriting"] = build_underwriting(model)
    out = build(changed)
    original = build(inputs)
    assert (
        out["funding"]["base"]["funding_gap"]
        > original["funding"]["base"]["funding_gap"]
    )
    assert (
        out["funding"]["base"]["value_per_share"]
        < original["funding"]["base"]["value_per_share"]
    )
    assert all(value == 0 for value in out["funding"]["delta"].values())
    assert not out["prior_call"]["unchanged"]
    assert out["price_comparison"]["original"] == original["price_comparison"]["original"]
    assert out["price_comparison"]["threshold_usd"] < original["price_comparison"]["threshold_usd"]


def test_stale_displayed_base_is_rejected_instead_of_publishing_a_false_reconciliation(
    inputs,
):
    changed = deepcopy(inputs)
    changed[0]["underwriting"]["computed"]["cases"][1]["funding_gap"] += 1
    with pytest.raises(ValueError, match="does not reproduce"):
        build(changed)


def revised_dalton(inputs, kind="draw", unknown_net=False, unknown_principal=False):
    changed = deepcopy(inputs)
    raw = deepcopy(changed[1]["instruments"][0])
    raw.pop("projection")
    new = {
        "id": "synthetic-test-future-observation",
        "kind": kind,
        "date": "2026-12-02",
        "amount_usd_m": None if unknown_principal else 100,
        "source_ids": ["ubs-cfo-20261201"],
        "description": "Synthetic counterfactual test only; not actual observed financing.",
    }
    if kind == "draw":
        new.update(
            cash_scope="restricted",
            cash_amount_basis="gross_before_fees" if unknown_net else "net",
        )
        if not unknown_net:
            new["cash_amount_usd_m"] = 98
    raw["events"].append(new)
    changed[1]["instruments"][0] = project_credit_instrument(raw)
    return changed


def test_new_documented_net_draw_is_reported_gracefully_with_value_delta_pending(
    inputs,
):
    out = build(revised_dalton(inputs))
    instrument = out["instruments"][0]
    assert instrument["status"] == "documented_draw"
    assert instrument["amount_usd_m"] == 100
    assert instrument["movements"]["actual_incremental_restricted_cash_usd_m"] == 98
    assert instrument["movements"]["actual_incremental_unrestricted_cash_usd_m"] == 0
    assert instrument["movements"]["actual_incremental_debt_usd_m"] == 100
    assert instrument["movements"]["modeled_value_per_share_delta"] is None
    assert out["funding"]["status"] == "model_update_required"
    assert all(
        value is None for value in out["funding"]["after_evidenced_events"].values()
    )
    assert all(value is None for value in out["funding"]["delta"].values())
    assert out["call"]["status"] == "dated_call_pending_model_update"
    assert out["holder"]["assessment"] == "Reassess"
    assert out["prior_call"]["unchanged"] is None
    assert "newly documented Dalton draw" in out["change_summary"]


def test_new_gross_draw_does_not_become_net_parent_or_project_cash(inputs):
    out = build(revised_dalton(inputs, unknown_net=True))
    movement = out["instruments"][0]["movements"]
    assert movement["actual_incremental_restricted_cash_usd_m"] is None
    assert movement["actual_incremental_unrestricted_cash_usd_m"] == 0
    assert movement["actual_incremental_debt_usd_m"] == 100
    assert out["funding"]["delta"]["value_per_share"] is None


def test_unknown_new_draw_amount_is_not_zero_or_an_invented_target(inputs):
    out = build(revised_dalton(inputs, unknown_net=True, unknown_principal=True))
    movement = out["instruments"][0]["movements"]
    assert movement["actual_incremental_restricted_cash_usd_m"] is None
    assert movement["actual_incremental_debt_usd_m"] is None
    assert out["funding"]["status"] == "model_update_required"
    assert out["funding"]["delta"]["funding_gap"] is None
    comparison = out["price_comparison"]
    assert comparison["original"]["return_pct"] == out["prior_call"]["expected_return_pct"]
    assert comparison["base_value_usd"] is comparison["threshold_usd"] is comparison["max_whole_cent_price_usd"] is None


def test_signed_commitment_has_precedence_over_old_marketed_size_without_cash(inputs):
    out = build(revised_dalton(inputs, kind="commitment"))
    instrument = out["instruments"][0]
    assert instrument["status"] == "conditional_commitment"
    assert instrument["amount_usd_m"] == 100
    assert instrument["movements"]["actual_incremental_debt_usd_m"] == 0
    assert instrument["movements"]["actual_incremental_restricted_cash_usd_m"] == 0
    assert out["funding"]["status"] == "model_update_required"
    assert "commitment is not a draw" in out["change_summary"]
    assert "4.3B lender offering" not in out["change_summary"]


def test_prior_edition_hash_corruption_is_not_silently_accepted(inputs, tmp_path):
    path = tmp_path / "equity-history/versions/crwv" / f"{PRIOR_VERSION}.json"
    path.parent.mkdir(parents=True)
    raw = json.loads(
        (DATA / "equity-history/versions/crwv" / f"{PRIOR_VERSION}.json").read_text()
    )
    raw["content"]["report"]["rating"] = "Changed historical call"
    path.write_text(json.dumps(raw))
    with pytest.raises(ValueError, match="immutable edition"):
        build(inputs, data_dir=tmp_path)


def test_sensitivity_and_risk_margin_are_existing_recomputed_model_outputs(inputs):
    out = build(inputs)
    model = inputs[0]["underwriting"]
    assert out["sensitivity"] == model["computed"]["sensitivity"]
    assert len(out["sensitivity"]["cells"]) == len(
        out["sensitivity"]["x"]["values"]
    ) * len(out["sensitivity"]["y"]["values"])
    trigger = next(t for t in out["triggers"] if t["id"] == "valuation-and-risk-margin")
    base = out["funding"]["base"]
    assert trigger["upside_hurdle_pct"] == 30
    assert trigger["modeled_entry_price_for_hurdle"] == pytest.approx(
        base["value_per_share"] / 1.3
    )
    assert trigger["required_modeled_value_for_hurdle"] == pytest.approx(
        model["reference"]["price"] * 1.3
    )
    assert all(
        sid in out["sources"] for row in out["triggers"] for sid in row["source_ids"]
    )


def test_new_commitment_known_economic_date_before_model_cutoff_still_requires_review(
    inputs,
):
    changed = revised_dalton(inputs, kind="commitment")
    raw = deepcopy(changed[1]["instruments"][0])
    raw.pop("projection")
    raw["events"][-1]["date"] = "2026-11-26"
    changed[1]["instruments"][0] = project_credit_instrument(raw)
    out = build(changed)
    assert out["funding"]["status"] == "model_update_required"
    assert "commitment is not a draw" in out["change_summary"]
    assert "commitment and draw remain unverified" not in out["change_summary"]
    assert "lender offering" not in out["instruments"][0]["amount_basis"]
    assert "not a draw or cash receipt" in out["instruments"][0]["amount_basis"]


def test_hurdle_comparison_does_not_say_below_when_upside_is_above_a_changed_hurdle(
    inputs,
):
    changed = deepcopy(inputs)
    changed[0]["underwriting"]["call"][
        "rating_hurdle"
    ] = "An analyst criterion requires at least 10% upside and verified financing."
    out = build(changed)
    assert out["comparison_basis"]["upside_hurdle_pct"] == 10
    assert "above the authored 10%" in out["call"]["summary"]
    assert "below the authored 10%" not in out["call"]["summary"]
    assert out["new_money"]["assessment"] == "Wait"


def test_historical_draw_is_explicit_but_cannot_disagree_with_opening_model(inputs):
    out = build(inputs)
    old = out["instruments"][1]
    assert old["historical_debt_added_usd_m"] == 1200
    assert old["historical_parent_unrestricted_cash_added_usd_m"] == 0
    changed = deepcopy(inputs)
    changed[2]["steps"][-1]["principal_balance_usd_m"] += 1
    with pytest.raises(ValueError, match="disagrees"):
        build(changed)


def test_reader_price_threshold_preserves_the_published_reference(inputs):
    decision = build(inputs)
    prices = decision["price_comparison"]
    original = prices["original"]
    assert original["date"] == "2026-11-25"
    assert original["price_usd"] is None
    assert original["return_pct"] == pytest.approx(14.168748155099053)
    assert original["source_url"] == inputs[0]["underwriting"]["sources"]["quote"]["url"]
    assert prices["comparison"] == {
        "basis": "reader_entered", "date": None, "price_usd": None,
        "return_pct": None, "meets_price_hurdle": None,
    }
    base_value = decision["funding"]["after_evidenced_events"]["value_per_share"]
    assert prices["base_value_usd"] == base_value
    assert prices["threshold_usd"] == pytest.approx(base_value / 1.3)
    assert prices["max_whole_cent_price_usd"] == 37.38
    assert (base_value / 37.39 - 1) * 100 < prices["hurdle_pct"] <= (base_value / 37.38 - 1) * 100
    assert "$37.38" in decision["call"]["rating_hurdle"]
