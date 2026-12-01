"""Credit-stage isolation and scope-safe replay; synthetic cash is test-only."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from neocloud.credit_pilot import (
    BALANCE_KEYS,
    DATA,
    INSTRUMENT_IDS,
    load_credit_instrument,
    load_credit_pilot,
    project_credit_instrument,
    replay_credit_events,
    validate_credit_instrument,
)


def event(identifier="draw", kind="draw", amount=100, **changes):
    row = {
        "id": identifier,
        "kind": kind,
        "date": "2026-10-10",
        "amount_usd_m": amount,
        "source_ids": ["test-source"],
        "description": "SYNTHETIC TEST ONLY: documented economic event.",
    }
    if kind in ("draw", "customer_advance", "repayment"):
        row.update(
            cash_scope="unrestricted", cash_amount_usd_m=amount, cash_amount_basis="net"
        )
    return {**row, **changes}


def opening(**changes):
    return {
        "scope_id": "test-facility",
        "as_of": "2026-09-30",
        "balances": {
            "unrestricted_cash_usd_m": 10,
            "restricted_cash_usd_m": 2,
            "debt_usd_m": 5,
            "customer_advance_liability_usd_m": 0,
        },
        **changes,
    }


def replay(events, **kwargs):
    return replay_credit_events(events, scope_id="test-facility", **kwargs)


def instrument():
    return {
        "id": "test-facility",
        "issuer": "TEST",
        "name": "SYNTHETIC TEST ONLY facility",
        "review_date": "2026-11-30",
        "terms": {
            key: {
                "value": None,
                "source_ids": [],
                "note": "Not established by test evidence.",
            }
            for key in (
                "borrower",
                "collateral",
                "offtaker_support",
                "parent_recourse",
                "pricing",
            )
        },
        "events": [],
        "sources": {
            "test-source": {
                "title": "SYNTHETIC test disclosure",
                "url": "https://issuer.example/filing",
                "published": "2026-10-10",
                "locator": "Synthetic test passage",
            }
        },
        "review": {
            "checked": [
                {
                    "url": "https://issuer.example/filing",
                    "finding": "Test fixture only.",
                }
            ],
            "gap": "Actual facility terms are not represented by this test.",
        },
    }


def test_proposal_commitment_rating_and_seller_claim_are_not_funded_cash_or_debt():
    rows = [
        event("proposal", "proposal", 500),
        event("commitment", "commitment", 400),
        event("rating", "rating", 400),
        event("seller", "seller_claim", 300),
    ]
    out = replay(rows, opening=opening())
    assert out["balances"] == opening()["balances"]
    assert out["known_net_movements"] == {key: 0 for key in BALANCE_KEYS}
    assert out["applied_event_ids"] == []
    assert all(
        h["treatment"]
        == (
            "seller_claim_separate_from_funded_debt"
            if h["kind"] == "seller_claim"
            else "evidence_only_no_cash_or_debt"
        )
        for h in out["history"]
    )


def test_proposal_to_conditional_commitment_to_draw_only_draw_posts_and_history_preserved():
    proposal = event("proposal", "proposal", 500, date="2026-10-01")
    commitment = event("commitment", "commitment", 400, date="2026-10-05")
    draw = event("draw", "draw", 100, cash_scope="restricted", cash_amount_usd_m=98)
    first = replay([proposal], opening=opening(), as_of="2026-10-02")
    previous = deepcopy(first)
    second = replay([proposal, commitment], opening=first, as_of="2026-10-06")
    third = replay([proposal, commitment, draw], opening=second, as_of="2026-10-11")
    assert first == previous
    assert second["balances"] == first["balances"]
    assert third["balances"]["unrestricted_cash_usd_m"] == 10
    assert third["balances"]["restricted_cash_usd_m"] == 100
    assert third["balances"]["debt_usd_m"] == 105
    assert third["history"][0] == first["history"][0]
    assert third["history"][1] == second["history"][1]
    assert third["known_net_movements"]["debt_usd_m"] == 100
    assert third["known_net_movements"]["restricted_cash_usd_m"] == 98


def test_same_customer_advance_observed_twice_posts_cash_and_liability_only_once():
    receipt = event(
        "filing-observation", "customer_advance", 30, economic_id="customer-receipt-1"
    )
    repeated = {
        **receipt,
        "id": "press-release-observation",
        "source_ids": ["alternate-source"],
        "description": "Independent observation of the SAME receipt.",
    }
    out = replay([receipt, repeated], opening=opening())
    assert out["balances"]["unrestricted_cash_usd_m"] == 40
    assert out["balances"]["customer_advance_liability_usd_m"] == 30
    assert out["balances"]["debt_usd_m"] == 5
    assert len(out["applied_event_ids"]) == 1
    assert len(out["duplicate_observation_ids"]) == 1
    assert [h["treatment"] for h in out["history"]].count(
        "duplicate_observation_no_movement"
    ) == 1


def test_reapplying_complete_result_is_exactly_idempotent_even_after_later_review_cutoff():
    rows = [event()]
    out = replay(rows, opening=opening(), as_of="2026-11-30")
    resumed = replay(rows, opening=out)
    assert resumed == out
    assert replay(rows + rows, opening=out) == out


def test_unknown_opening_is_not_replaced_by_zero_even_when_draw_is_known():
    out = replay([event()])
    assert all(value is None for value in out["balances"].values())
    assert out["known_net_movements"]["unrestricted_cash_usd_m"] == 100
    assert out["known_net_movements"]["debt_usd_m"] == 100
    assert out["balance_as_of"] is None


def test_gross_restricted_draw_before_unknown_fees_does_not_create_net_liquidity():
    draw = event(cash_scope="restricted", cash_amount_basis="gross_before_fees")
    draw.pop("cash_amount_usd_m")
    out = replay([draw], opening=opening())
    assert out["balances"]["restricted_cash_usd_m"] is None
    assert out["balances"]["unrestricted_cash_usd_m"] == 10
    assert out["balances"]["debt_usd_m"] == 105
    assert out["gross_cash_inflows"]["restricted_cash_usd_m"] == 100
    assert out["known_net_movements"]["restricted_cash_usd_m"] == 0
    assert out["unknown_event_ids"] == ["test-facility/draw"]


def test_unknown_actual_draw_amount_stays_unknown_instead_of_zero():
    draw = event(amount=None)
    out = replay([draw], opening=opening())
    assert out["balances"]["unrestricted_cash_usd_m"] is None
    assert out["balances"]["debt_usd_m"] is None
    assert out["gross_cash_inflows"]["unrestricted_cash_usd_m"] is None
    assert out["unknown_event_ids"]


def test_noncash_lease_or_note_issuance_changes_only_explicit_debt_not_cash():
    noncash = event("lease", "noncash", 50, debt_delta_usd_m=50)
    out = replay([noncash], opening=opening())
    assert out["balances"]["debt_usd_m"] == 55
    assert out["balances"]["unrestricted_cash_usd_m"] == 10
    assert out["balances"]["restricted_cash_usd_m"] == 2
    assert out["history"][0]["treatment"] == "noncash_no_cash_movement"
    with pytest.raises(ValueError, match="cash cannot be introduced"):
        replay([{**noncash, "cash_amount_usd_m": 50}], opening=opening())


def test_opening_balance_cutoff_deduplicates_already_reported_draw():
    draw = event(date="2026-09-30", available_date="2026-10-10")
    out = replay([draw], opening=opening())
    assert out["balances"] == opening()["balances"]
    assert out["already_in_opening_event_ids"] == ["test-facility/draw"]
    assert out["known_net_movements"]["debt_usd_m"] == 0


def test_included_economic_receipt_ids_survive_replay_and_prevent_later_double_posting():
    baseline = opening(included_event_ids=["test-facility/prebooked"])
    first = replay([event("notice", "proposal", 100)], opening=baseline)
    second = replay(
        [
            event(
                "receipt",
                "customer_advance",
                100,
                economic_id="prebooked",
                date="2026-10-11",
            )
        ],
        opening=first,
    )
    assert second["balances"] == baseline["balances"]
    assert second["included_event_ids"] == baseline["included_event_ids"]
    assert second["already_in_opening_event_ids"] == ["test-facility/prebooked"]


def test_late_disclosed_earlier_draw_posts_after_knowledge_cutoff_but_not_after_original_balance():
    first = replay([], opening=opening(), as_of="2026-10-15")
    late = event("late-draw", date="2026-10-10", available_date="2026-10-20")
    still_unknown = replay([late], opening=first, as_of="2026-10-19")
    assert still_unknown["balances"] == opening()["balances"]
    disclosed = replay([late], opening=still_unknown, as_of="2026-10-20")
    assert disclosed["balances"]["debt_usd_m"] == 105
    assert disclosed["balances"]["unrestricted_cash_usd_m"] == 110
    assert disclosed["balance_as_of"] == "2026-09-30"
    assert disclosed["as_of"] == "2026-10-20"
    assert replay([late], opening=disclosed) == disclosed


def test_late_disclosed_draw_without_any_original_opening_is_not_mistaken_for_covered():
    first = replay([], as_of="2026-10-15")
    late = event("late-draw", date="2026-10-10", available_date="2026-10-20")
    second = replay([late], opening=first, as_of="2026-10-20")
    assert second["known_net_movements"]["debt_usd_m"] == 100
    assert second["balances"]["debt_usd_m"] is None
    assert second["balance_as_of"] is None


def test_unrelated_borrower_scopes_cannot_be_combined_or_inherit_each_others_cash():
    with pytest.raises(ValueError, match="unrelated"):
        replay([event(scope_id="other-facility")], opening=opening())
    with pytest.raises(ValueError, match="unrelated"):
        replay_credit_events([event()], opening=opening(), scope_id="other-facility")


@pytest.mark.parametrize(
    "change",
    [{"amount_usd_m": 101}, {"cash_scope": "restricted"}, {"date": "2026-10-11"}],
)
def test_conflicting_observations_of_same_economic_receipt_require_explicit_correction(
    change,
):
    first = event("first", economic_id="receipt")
    second = {**first, "id": "second", **change}
    with pytest.raises(ValueError, match="conflicting"):
        replay([first, second], opening=opening())


def test_reusing_observation_id_for_changed_evidence_is_not_a_silent_update():
    first = event()
    out = replay([first], opening=opening())
    with pytest.raises(ValueError, match="observation ID reused"):
        replay(
            [{**first, "description": "Changed text; new observation ID required."}],
            opening=out,
        )


def test_projection_keeps_stage_amounts_separate_and_never_imputes_a_rate():
    raw = instrument()
    raw["events"] = [
        event("p1", "proposal", 500, date="2026-10-01"),
        event("p2", "proposal", 600, date="2026-10-05"),
        event("commit", "commitment", 400),
    ]
    projection = project_credit_instrument(raw)
    assert projection["projection"]["proposed_usd_m"] == 600
    assert projection["projection"]["committed_usd_m"] == 400
    assert projection["projection"]["drawn_usd_m"] is None
    assert projection["projection"]["seller_claim_usd_m"] is None
    assert not projection["projection"]["has_documented_draw"]
    assert projection["terms"]["pricing"]["value"] is None
    assert "all_in_rate" not in projection["projection"]
    assert len(projection["projection"]["event_history"]) == 3
    assert raw["events"][0].get("available_date") is None


def test_latest_non_draw_observation_controls_amount_without_backfilling_unknown():
    raw = instrument()
    raw["events"] = [
        event("old", "proposal", None, date="2026-10-01"),
        event("new", "proposal", 500, date="2026-10-05"),
    ]
    assert project_credit_instrument(raw)["projection"]["proposed_usd_m"] == 500
    raw["events"].append(event("newest", "proposal", None, date="2026-10-06"))
    assert project_credit_instrument(raw)["projection"]["proposed_usd_m"] is None


def test_seller_claim_remains_a_distinct_unfunded_evidence_status():
    raw = instrument()
    raw["events"] = [event("seller", "seller_claim", 42.9)]
    out = project_credit_instrument(raw)["projection"]
    assert out["status"] == "seller_claim"
    assert (
        out["replay"]["history"][0]["treatment"]
        == "seller_claim_separate_from_funded_debt"
    )
    assert out["seller_claim_usd_m"] == 42.9
    assert out["drawn_usd_m"] is None
    assert out["replay"]["applied_event_ids"] == []


def test_duplicate_draw_observations_dont_double_the_drawn_projection():
    raw = instrument()
    first = event("first", economic_id="draw-1")
    raw["events"] = [first, {**first, "id": "second"}]
    out = project_credit_instrument(raw)["projection"]
    assert out["drawn_usd_m"] == 100
    assert out["has_documented_draw"]
    assert len(out["event_history"]) == 2


def test_publication_availability_is_distinct_from_economic_event_date():
    raw = instrument()
    raw["sources"]["test-source"]["published"] = "2026-10-20"
    raw["events"] = [event(date="2026-10-10")]
    out = project_credit_instrument(raw)
    normalized = out["projection"]["event_history"]
    assert normalized[0]["date"] == "2026-10-10"
    assert normalized[0]["available_date"] == "2026-10-20"
    before = replay(normalized, opening=opening(), as_of="2026-10-19")
    assert before["balances"]["debt_usd_m"] == 5
    after = replay(normalized, opening=before, as_of="2026-10-20")
    assert after["balances"]["debt_usd_m"] == 105


@pytest.mark.parametrize(
    "failure",
    [
        "bad_url",
        "future_event",
        "unresolved_source",
        "unsupported_version",
        "bare_term",
        "missing_draw_scope",
        "missing_amount",
        "numeric_pricing",
    ],
)
def test_validation_rejects_unsupported_or_unsafe_evidence(failure):
    raw = instrument()
    raw["events"] = [event()]
    if failure == "bad_url":
        raw["sources"]["test-source"][
            "url"
        ] = "https://issuer.example/file?api_key=secret"
    elif failure == "future_event":
        raw["events"][0]["date"] = "2099-01-01"
    elif failure == "unresolved_source":
        raw["events"][0]["source_ids"] = ["absent"]
    elif failure == "unsupported_version":
        raw["schema_version"] = "2.0"
    elif failure == "bare_term":
        raw["terms"]["pricing"] = None
    elif failure == "missing_draw_scope":
        del raw["events"][0]["cash_scope"]
    elif failure == "missing_amount":
        del raw["events"][0]["amount_usd_m"]
    elif failure == "numeric_pricing":
        raw["terms"]["pricing"] = {"value": 6.9, "source_ids": ["test-source"]}
    with pytest.raises(ValueError):
        validate_credit_instrument(raw)


def test_fixed_versioned_loader_identity_and_no_missing_file_substitution(tmp_path):
    for identifier in reversed(INSTRUMENT_IDS):
        raw = instrument()
        raw["id"] = identifier
        (tmp_path / f"{identifier}.json").write_text(json.dumps(raw))
    loaded = load_credit_pilot(tmp_path)
    assert loaded["schema_version"] == "1.0"
    assert [row["id"] for row in loaded["instruments"]] == list(INSTRUMENT_IDS)
    assert (
        load_credit_instrument("lambda-compute-i", tmp_path)["id"] == "lambda-compute-i"
    )
    with pytest.raises(ValueError, match="Unsupported"):
        load_credit_instrument("../private", tmp_path)
    (tmp_path / "agpu-georgia.json").unlink()
    with pytest.raises(FileNotFoundError):
        load_credit_pilot(tmp_path)


def test_actual_three_reviewed_records_preserve_terms_sources_and_no_fabricated_draws():
    original = {
        identifier: (DATA / f"{identifier}.json").read_bytes()
        for identifier in INSTRUMENT_IDS
    }
    loaded = load_credit_pilot()
    expected = {
        "crwv-dalton": ("in_syndication", 4300),
        "lambda-compute-i": ("conditional_commitment", 1008),
        "agpu-georgia": ("seller_claim", 42.9),
    }
    for row in loaded["instruments"]:
        raw = json.loads(original[row["id"]])
        assert row["terms"] == raw["terms"]
        assert row["sources"] == raw["sources"]
        assert row["events"] == raw["events"]
        assert row["projection"]["status"] == expected[row["id"]][0]
        if row["id"] == "crwv-dalton":
            assert row["projection"]["proposed_usd_m"] == 4500
            assert row["projection"]["marketed_usd_m"] == expected[row["id"]][1]
            assert row["projection"]["committed_usd_m"] is None
            assert row["projection"]["event_history"][-1]["kind"] == "syndication"
            assert all(v == 0 for v in row["projection"]["replay"]["known_net_movements"].values())
        assert row["projection"]["drawn_usd_m"] is None
        assert not row["projection"]["has_documented_draw"]
        replayed = row["projection"]["replay"]
        assert all(balance is None for balance in replayed["balances"].values())
        assert replayed["applied_event_ids"] == []
        assert (DATA / f'{row["id"]}.json').read_bytes() == original[row["id"]]


def pricing(kind="market_yield", low=None, high=None, **changes):
    return {
        "kind": kind,
        "as_of": "2026-10-10",
        "low": low,
        "high": high,
        "unit": "bp" if kind == "floating_spread" else "percent",
        "source_ids": ["test-source"],
        "description": "SYNTHETIC distinct pricing observation.",
        **changes,
    }


def test_real_pricing_coupon_talk_and_accounting_discount_do_not_become_replacement_or_market_rates():
    rows = {row["id"]: row for row in load_credit_pilot()["instruments"]}
    dalton = {p["kind"]: p for p in rows["crwv-dalton"]["pricing_observations"]}
    lam = {p["kind"]: p for p in rows["lambda-compute-i"]["pricing_observations"]}
    georgia = {p["kind"]: p for p in rows["agpu-georgia"]["pricing_observations"]}
    assert dalton["indicative_yield_range"]["low"] is not None
    assert dalton["fixed_coupon"]["low"] is None
    assert dalton["market_yield"]["low"] is None
    assert lam["fixed_coupon"]["low"] == lam["fixed_coupon"]["high"]
    assert lam["fixed_coupon"]["low"] is not None
    assert lam["market_yield"]["low"] is None
    assert georgia["stated_cash_interest"]["low"] == 0
    assert georgia["accounting_discount"]["low"] > 0
    assert georgia["replacement_rate"]["low"] is None
    assert georgia["market_yield"]["low"] is None


def test_populated_market_yield_needs_actual_timestamp_and_yield_convention():
    raw = instrument()
    raw["pricing_observations"] = [pricing(low=7, high=7)]
    with pytest.raises(ValueError, match="yield_convention"):
        validate_credit_instrument(raw)
    raw["pricing_observations"][0]["yield_convention"] = "yield_to_maturity"
    with pytest.raises(ValueError, match="timestamp"):
        validate_credit_instrument(raw)
    raw["pricing_observations"][0]["observed_at"] = "2026-10-10T16:00:00-04:00"
    validate_credit_instrument(raw)
    raw["pricing_observations"][0]["observed_at"] = "2026-10-11T16:00:00-04:00"
    with pytest.raises(ValueError, match="match observation date"):
        validate_credit_instrument(raw)


@pytest.mark.parametrize(
    "observation",
    [
        pricing(kind="floating_spread", unit="percent"),
        pricing(kind="fixed_coupon", unit="bp"),
        pricing(low=float("nan")),
        pricing(low=8, high=7),
        pricing(kind="inferred_coupon"),
        pricing(source_ids=["absent"]),
        pricing(as_of="2099-01-01"),
    ],
)
def test_pricing_types_bounds_units_and_sources_are_not_interchangeable(observation):
    raw = instrument()
    raw["pricing_observations"] = [observation]
    with pytest.raises(ValueError):
        validate_credit_instrument(raw)


def test_known_net_receipt_does_not_make_undisclosed_gross_proceeds_zero():
    draw = event(amount=100, cash_amount_usd_m=98)
    out = replay([draw], opening=opening())
    assert out["balances"]["unrestricted_cash_usd_m"] == 108
    assert out["known_net_movements"]["unrestricted_cash_usd_m"] == 98
    assert out["gross_cash_inflows"]["unrestricted_cash_usd_m"] is None
    explicit = {**draw, "gross_cash_amount_usd_m": 100}
    known = replay([explicit], opening=opening())
    assert known["gross_cash_inflows"]["unrestricted_cash_usd_m"] == 100
    assert known["balances"]["unrestricted_cash_usd_m"] == 108


def test_explicit_gross_amount_never_posts_to_known_net_cash_balance():
    draw = event(
        amount=100, cash_amount_usd_m=100, cash_amount_basis="gross_before_fees"
    )
    out = replay([draw], opening=opening())
    assert out["gross_cash_inflows"]["unrestricted_cash_usd_m"] == 100
    assert out["balances"]["unrestricted_cash_usd_m"] is None
    assert out["known_net_movements"]["unrestricted_cash_usd_m"] == 0
    assert out["balances"]["debt_usd_m"] == 105


def test_latest_evidence_stage_can_update_same_facility_without_posting_a_receipt():
    raw = instrument()
    raw["events"] = [
        event("old", "proposal", None, economic_id="same-facility", date="2026-10-01"),
        event("new", "proposal", 500, economic_id="same-facility", date="2026-10-05"),
    ]
    out = project_credit_instrument(raw)["projection"]
    assert out["proposed_usd_m"] == 500
    assert len(out["event_history"]) == 2
    assert out["replay"]["applied_event_ids"] == []
    raw["events"].append(
        event(
            "newest", "proposal", None, economic_id="same-facility", date="2026-10-06"
        )
    )
    assert project_credit_instrument(raw)["projection"]["proposed_usd_m"] is None


def test_facility_evidence_id_cannot_suppress_a_later_real_draw_of_same_facility():
    rows = [
        event("proposal", "proposal", 500, economic_id="facility"),
        event("commitment", "commitment", 400, economic_id="facility"),
        event("draw", "draw", 100, economic_id="facility"),
    ]
    out = replay(rows, opening=opening())
    assert out["balances"]["debt_usd_m"] == 105
    assert out["balances"]["unrestricted_cash_usd_m"] == 110
    assert out["applied_event_ids"] == ["test-facility/facility"]
