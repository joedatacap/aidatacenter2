"""Evidence-to-decision projection for CRWV; no new financing assumptions.

The current model remains a dated, conditional scenario. A marketed loan is not
cash. An earlier draw already covered by the model's opening is not new funding.
New post-opening financing is shown with model outcomes withheld for review.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date
from decimal import Decimal, ROUND_FLOOR
import hashlib
import json
import math
from pathlib import Path
import re

from .credit_pilot import replay_credit_events
from .underwriting import DATA, evaluate_case

PRIOR_VERSION = "12143fba931baf7120827bf2c859714d84c771d9972e8b10704a3869356cdefd"
SUMMARY_KEYS = (
    "funding_gap",
    "gross_equity",
    "issuance_fees",
    "new_shares",
    "post_financing_shares",
    "dilution_pct",
    "financing_dilution_pct",
    "value_per_share",
    "return_pct",
    "target_debt",
    "target_cash",
    "cash_interest",
)


def _digest(value):
    # Same canonical content convention as scripts/equity_history.py.
    serialized = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    return hashlib.sha256(serialized.encode()).hexdigest()


def _public_source(source):
    """Citations without vendor quotes, prices, or other raw provider payloads."""
    return {
        key: deepcopy(source[key])
        for key in ("title", "url", "published", "locator", "section", "period", "unit")
        if key in source
    }


def _summary(case, raw_case):
    result = {key: case[key] for key in SUMMARY_KEYS}
    result.update(
        new_debt=sum(row["new_debt"] for row in case["bridge"]),
        total_principal_repayment=sum(row["debt_repayment"] for row in case["bridge"]),
        scheduled_principal_repayment=sum(
            row.get("scheduled_existing_principal", row["debt_repayment"])
            for row in raw_case["periods"]
        ),
        modeled_new_facility_amortization=sum(
            row.get("assumed_new_facility_amortization", 0)
            for row in raw_case["periods"]
        ),
    )
    return result


def _prior_call(data_dir, current, legacy):
    relative = f"equity-history/versions/crwv/{PRIOR_VERSION}.json"
    path = Path(data_dir) / relative
    version = json.loads(path.read_text())
    calculated = _digest(version["content"])
    if (
        calculated != PRIOR_VERSION
        or version["version_id"] != calculated
        or version["company"] != "crwv"
        or version["content"]["report"]["id"] != "crwv"
    ):
        raise ValueError(
            "Prior CRWV call failed immutable edition identity verification"
        )
    report = version["content"]["report"]
    archived_model = version["content"]["underwriting"]
    reference = archived_model["reference"]
    # The old authored investment edition is recoverable without copying its
    # licensed reference price or treating the older tactical call as this call.
    selected = {
        key: deepcopy(report[key])
        for key in (
            "as_of",
            "rating",
            "thesis",
            "target_12m",
            "target_date",
            "expected_return_pct",
            "kind",
            "conviction",
        )
        if key in report
    }
    unchanged = (
        report["rating"] == current["rating"]
        and all(
            report.get(key) is not None
            and math.isclose(report[key], current[key], abs_tol=1e-9)
            for key in ("target_12m", "expected_return_pct")
        )
        and report.get("target_date") == current.get("target_date")
    )
    notice_path = (
        Path(data_dir) / "equity-history/release-notices" / (PRIOR_VERSION + ".json")
    )
    release = json.loads(notice_path.read_text()) if notice_path.exists() else None
    if release is not None and release.get("version_id") != PRIOR_VERSION:
        raise ValueError("Prior CRWV release notice belongs to another edition")
    return {
        **selected,
        "version_id": PRIOR_VERSION,
        "recorded_at": version["recorded_at"],
        "reference_date": reference["as_of"],
        "reference_source_url": archived_model["sources"][reference["source"]]["url"],
        "source_path": "neocloud/data/" + relative,
        "reproducible": True,
        "content_sha256": calculated,
        "unchanged": unchanged,
        "unchanged_basis": "Investment stance, target date, modeled value and return; new evidence commentary can change.",
        "release": (
            {
                key: release[key]
                for key in ("published_at", "source_url")
                if key in release
            }
            if release
            else None
        ),
        "legacy_report": {
            key: deepcopy(legacy[key])
            for key in ("rating", "thesis", "target_12m", "target_reason", "conviction")
            if key in legacy
        },
    }


def _cash_overlay(events, scope, opening_date, as_of, opening_principal=None):
    baseline = {
        "scope_id": scope,
        "as_of": opening_date,
        "balances": {
            "unrestricted_cash_usd_m": None,
            "restricted_cash_usd_m": None,
            "debt_usd_m": opening_principal,
            "customer_advance_liability_usd_m": None,
        },
    }
    replay = replay_credit_events(events, opening=baseline, as_of=as_of, scope_id=scope)
    actual = deepcopy(replay["known_net_movements"])
    for event in events:
        if (
            not (opening_date < event["date"] <= as_of)
            or event.get("available_date", event["date"]) > as_of
        ):
            continue
        kind = event["kind"]
        if kind in ("draw", "customer_advance", "repayment"):
            if (
                event.get("cash_amount_basis") != "net"
                or event.get("cash_amount_usd_m") is None
            ):
                actual[event["cash_scope"] + "_cash_usd_m"] = None
            if (
                kind in ("draw", "repayment")
                and event.get("debt_amount_usd_m", event["amount_usd_m"]) is None
            ):
                actual["debt_usd_m"] = None
            if (
                kind == "customer_advance"
                and event.get("liability_amount_usd_m", event["amount_usd_m"]) is None
            ):
                actual["customer_advance_liability_usd_m"] = None
        elif kind == "noncash":
            if "debt_delta_usd_m" in event and event["debt_delta_usd_m"] is None:
                actual["debt_usd_m"] = None
    replay["actual_incremental_movements"] = actual
    return replay


def _movements(replay, delta):
    actual = replay["actual_incremental_movements"]
    return {
        "actual_incremental_unrestricted_cash_usd_m": actual["unrestricted_cash_usd_m"],
        "actual_incremental_restricted_cash_usd_m": actual["restricted_cash_usd_m"],
        "actual_incremental_debt_usd_m": actual["debt_usd_m"],
        "modeled_new_debt_delta_usd_m": delta["new_debt"],
        "modeled_equity_delta_usd_m": delta["funding_gap"],
        "modeled_new_shares_delta_m": delta["new_shares"],
        "modeled_dilution_delta_pct": delta["dilution_pct"],
        "modeled_value_per_share_delta": delta["value_per_share"],
    }


def _cash_reconciliation(model, case):
    periods = case["bridge"]
    opening = model["computed"]["opening"]["usable_cash"]
    sources = {
        "opening_usable_cash": opening,
        "operating_cash_flow_before_interest": sum(
            row["ocf_before_interest"] for row in periods
        ),
        "additional_prepayments": sum(row["prepayments_added"] for row in periods),
        "closed_transaction_net_cash": sum(
            row["transaction_net_cash"] for row in periods
        ),
        "new_debt": sum(row["new_debt"] for row in periods),
        "net_hypothetical_equity": case["gross_equity"] - case["issuance_fees"],
    }
    uses = {
        "capex": sum(row["capex"] for row in periods),
        "cash_interest": sum(row["cash_interest"] for row in periods),
        "other_uses": sum(row["other_uses"] for row in periods),
        "principal_repayment": sum(row["debt_repayment"] for row in periods),
        "ending_cash": case["target_cash"],
    }
    residual = sum(sources.values()) - sum(uses.values())
    if not math.isclose(residual, 0, abs_tol=1e-6):
        raise ValueError("CRWV target-period funding sources and uses do not reconcile")
    return {
        "sources": sources,
        "uses": uses,
        "residual_usd_m": residual,
        "prepayments_already_in_ocf": sum(
            row["prepayments_embedded"] for row in periods
        ),
        "note": "Embedded customer receipts are memorandum only, never an additional funding source. Gross equity less issuance fees equals the remaining net funding gap.",
    }


def _price_comparison(prior, base_value, hurdle, target_date):
    """Keep the published return independent of later prices and model revisions."""
    threshold = None
    max_cent_price = None
    if base_value is not None and base_value > 0 and hurdle is not None:
        threshold = Decimal(str(base_value)) / (1 + Decimal(str(hurdle)) / 100)
        # Nearest-cent rounding could put the displayed price above the hurdle.
        max_cent_price = threshold.quantize(Decimal("0.01"), rounding=ROUND_FLOOR)
    return {
        "original": {
            "date": prior["reference_date"],
            "price_usd": None,  # The attributed historical close is for report display.
            "source_url": prior["reference_source_url"],
            "return_pct": prior["expected_return_pct"],
        },
        "comparison": {
            "basis": "reader_entered",
            "date": None,
            "price_usd": None,
            "return_pct": None,
            "meets_price_hurdle": None,
        },
        "base_value_usd": base_value,
        "target_date": target_date,
        "hurdle_pct": hurdle,
        "threshold_usd": float(threshold) if threshold is not None else None,
        "max_whole_cent_price_usd": float(max_cent_price) if max_cent_price is not None else None,
        "return_formula": "100 * (base_value_usd / price_usd - 1)",
    }


def _without_raw_reference(value, reference):
    # Authored judgment can refer to a price without redistributing the vendor
    # observation. Existing attributed report display remains the quote surface.
    if isinstance(value, str):
        cleaned = re.sub(
            r"(?<![0-9.])\$?" + re.escape(f"{reference:.2f}") + r"(?![0-9.])",
            "the dated reference close",
            value,
        )
        return (
            cleaned.replace("the the dated", "the dated")
            .replace("dated reference close reference close", "dated reference close")
            .replace("dated reference close reference price", "dated reference price")
        )
    if isinstance(value, dict):
        return {
            key: _without_raw_reference(item, reference) for key, item in value.items()
        }
    if isinstance(value, list):
        return [_without_raw_reference(item, reference) for item in value]
    return value


def build_coreweave_decision(
    company, credit_pilot, credit_replay, *, data_dir=DATA, review_date=None
):
    """Build one public bridge from established, already sourced model paths."""
    if (
        company.get("ticker") != "CRWV"
        or company.get("underwriting", {}).get("ticker") != "CRWV"
    ):
        raise ValueError("CRWV company and underwriting package required")
    model = company["underwriting"]
    raw_case = next(row for row in model["cases"] if row["id"] == "base")
    computed = next(row for row in model["computed"]["cases"] if row["id"] == "base")
    before_case = evaluate_case(model, deepcopy(raw_case))
    for key in SUMMARY_KEYS:
        if not math.isclose(before_case[key], computed[key], abs_tol=1e-8):
            raise ValueError(
                "Current CRWV displayed base case does not reproduce its actual input path"
            )
    dalton = next(
        row for row in credit_pilot["instruments"] if row["id"] == "crwv-dalton"
    )
    if dalton["issuer"] != "CRWV" or credit_replay.get("issuer") != "CRWV":
        raise ValueError("Distinct CRWV borrower/instrument evidence required")
    if credit_replay["instrument_id"] == dalton["id"]:
        raise ValueError(
            "Two distinct instruments must not be treated as one financing"
        )
    reviewed = review_date or max(dalton["review_date"], model["cutoff"][:10])
    if reviewed < dalton["review_date"] or reviewed < model["cutoff"][:10]:
        raise ValueError("Decision review cannot precede its evidence or model cutoff")
    opening_date = model["opening"]["as_of"]
    dalton_events = dalton["projection"]["event_history"]
    dalton_replay = _cash_overlay(dalton_events, dalton["id"], opening_date, reviewed)
    dd_events = credit_replay["events"]
    statement = credit_replay["steps"][-1]
    if statement["principal_balance_usd_m"] is None:
        raise ValueError(
            "DDTL replay must identify its stated opening facility principal"
        )
    modeled_facility_principal = (
        model.get("observed", {}).get("conditional_funding", {}).get("ddtl55_drawn")
    )
    if modeled_facility_principal is not None and not math.isclose(
        modeled_facility_principal, statement["principal_balance_usd_m"], abs_tol=1e-8
    ):
        raise ValueError(
            "DDTL opening facility principal disagrees with the actual CRWV underwriting ledger"
        )
    dd_replay = _cash_overlay(
        dd_events,
        credit_replay["instrument_id"],
        opening_date,
        reviewed,
        statement["principal_balance_usd_m"],
    )
    # Re-run the real base when observations add no monetary input. Otherwise
    # show the known movement while withholding an unreviewed value/dilution delta.
    needs_reunderwriting = any(
        value is None or abs(value) > 1e-9
        for replay in (dalton_replay, dd_replay)
        for value in replay["actual_incremental_movements"].values()
    )
    before = _summary(before_case, raw_case)
    after_case = (
        None if needs_reunderwriting else evaluate_case(model, deepcopy(raw_case))
    )
    after = (
        {key: None for key in before}
        if after_case is None
        else _summary(after_case, raw_case)
    )
    delta = {
        key: None if after[key] is None else after[key] - before[key] for key in before
    }
    sources = {
        "underwriting-" + key: _public_source(value)
        for key, value in model["sources"].items()
    }
    dalton_sources = {
        key: _public_source(value) for key, value in dalton["sources"].items()
    }
    dd_sources = {
        key: _public_source(value) for key, value in credit_replay["sources"].items()
    }
    sources.update({"dalton-" + key: value for key, value in dalton_sources.items()})
    sources.update({"ddtl55-" + key: value for key, value in dd_sources.items()})
    latest_stage = next(
        (
            kind
            for kind in ("draw", "commitment", "syndication", "proposal")
            if any(e["kind"] == kind for e in dalton_events)
        ),
        None,
    )
    latest = (
        [event for event in dalton_events if event["kind"] == latest_stage][-1]
        if latest_stage
        else None
    )
    amount_field = {
        "draw": "drawn_usd_m",
        "commitment": "committed_usd_m",
        "syndication": "marketed_usd_m",
        "proposal": "proposed_usd_m",
    }.get(latest_stage)
    amount = dalton["projection"].get(amount_field) if amount_field else None
    if latest_stage == "commitment":
        needs_reunderwriting = True
        after = {key: None for key in before}
        delta = {key: None for key in before}
    dalton_visible_sources = list(
        dict.fromkeys(
            (latest["source_ids"] if latest else [])
            + dalton.get("terms", {}).get("financing_status", {}).get("source_ids", [])
        )
    )
    draw_events = [event for event in dd_events if event["kind"] == "draw"]
    earlier_draws = [event for event in draw_events if event["date"] <= opening_date]
    if not earlier_draws or not dd_replay["already_in_opening_event_ids"]:
        raise ValueError(
            "The sourced DDTL demonstration must identify a historical draw already covered by opening balances"
        )
    draw = earlier_draws[0]
    draw_step = credit_replay["steps"][1]
    instruments = [
        {
            "id": dalton["id"],
            "name": dalton["name"],
            "status": dalton["projection"]["status"],
            "period": f"{latest['date']} {latest_stage}" if latest else reviewed,
            "amount_usd_m": amount,
            "amount_basis": {
                "draw": "Newly documented draw principal; updated model outcome pending.",
                "commitment": "Reported commitment amount; not a draw or cash receipt. Funding conditions and net proceeds need review.",
                "syndication": "Reported marketed facility size; not a verified commitment, draw or outstanding debt.",
                "proposal": "Reported proposal size; no executed funding or cash receipt established.",
            }.get(latest_stage, "Facility amount remains unverified."),
            "rationale": (
                "A documented draw now requires a reviewed update to the funding and valuation model; its monetary movement is recorded separately below."
                if latest_stage == "draw"
                else "The latest facility terms and subsequent disclosure are evidence about possible funding. No verified draw enters the current bridge. Its rate is not substituted for the whole company's borrowing cost."
            ),
            "source_ids": dalton_visible_sources,
            "source_register": dalton_sources,
            "events": deepcopy(dalton_events),
            "review": deepcopy(dalton["review"]),
            "movements": _movements(dalton_replay, delta),
            "replay": dalton_replay,
        },
        {
            "id": credit_replay["instrument_id"],
            "name": credit_replay["name"],
            "status": (
                "new_movements_need_underwriting"
                if any(
                    value is None or abs(value) > 1e-9
                    for value in dd_replay["actual_incremental_movements"].values()
                )
                else "draw_already_in_opening"
            ),
            "period": f"{draw['date']} disclosed-by date; opening {opening_date}",
            "amount_usd_m": draw["amount_usd_m"],
            "amount_basis": "Historical documented gross draw; not a new post-opening cash receipt.",
            "rationale": "The real earlier draw changes the historical event ledger. The September statement already contains this facility, so posting it again would double-count financing. Purpose-restricted gross proceeds do not establish net available parent cash.",
            "source_ids": list(
                dict.fromkeys(
                    [sid for event in draw_events for sid in event["source_ids"]]
                    + statement["source_ids"]
                )
            ),
            "source_register": dd_sources,
            "historical_gross_project_receipt_usd_m": draw_step[
                "project_gross_cash_inflow_usd_m"
            ],
            "historical_debt_added_usd_m": draw_step["debt_added_usd_m"],
            "historical_parent_unrestricted_cash_added_usd_m": draw_step[
                "parent_unrestricted_cash_added_usd_m"
            ],
            "historical_net_project_receipt_usd_m": draw_step["net_project_cash_usd_m"],
            "opening_facility_principal_usd_m": statement["principal_balance_usd_m"],
            "events": deepcopy(dd_events),
            "movements": _movements(dd_replay, delta),
            "replay": dd_replay,
        },
    ]
    current = {
        "rating": model["call"]["rating"],
        "target_12m": before["value_per_share"],
        "expected_return_pct": before["return_pct"],
        "target_date": model["target_date"],
    }
    prior = _prior_call(data_dir, current, company.get("prior_report", {}))
    prior["legacy_report"]["as_of"] = model.get("historical", {}).get("as_of")
    call = deepcopy(model["call"])
    hurdle_text = call.get("rating_hurdle", "")
    match = re.search(r"at least ([0-9]+(?:\.[0-9]+)?)%", hurdle_text)
    hurdle = float(match.group(1)) if match else None
    comparison = _price_comparison(prior, after["value_per_share"], hurdle, model["target_date"])
    required_value_at_reference = model["reference"]["price"] * (1 + hurdle / 100) if hurdle is not None else None
    if comparison["max_whole_cent_price_usd"] is not None:
        hurdle_text = (
            f"The {hurdle:g}% price hurdle is met at whole-cent prices up to "
            f"${comparison['max_whole_cent_price_usd']:.2f} using the fixed base value. "
            f"At the dated reference close, the same hurdle requires a base value of about ${required_value_at_reference:.2f}. "
            "A new fundamental Buy also requires verified financing and credible fleet replacement economics."
        )
        call["rating_hurdle"] = hurdle_text
    triggers = [
        {
            "id": "customer-receipts",
            "label": "Verify customer cash collection",
            "threshold": call["falsifier"],
            "amount_usd_m": sum(
                row["prepayments_embedded"] for row in before_case["bridge"]
            ),
            "status": "Expected/modelled receipts; collection not independently reconciled",
            "rationale": "Receipts already embedded in modeled OCF must be verified, not added again as financing.",
            "source_ids": ["underwriting-call", "underwriting-customers"],
        },
        {
            "id": "closed-financing",
            "label": "Replace hypothetical funding with documented financing",
            "threshold": "Execute financing, satisfy draw conditions and identify net cash and repayment timing.",
            "amount_usd_m": before["new_debt"],
            "status": "Modeled new borrowing remains conditional",
            "rationale": "The marketed Dalton size is neither a new draw nor automatically additional to this modeled debt requirement.",
            "source_ids": ["underwriting-facilities", "underwriting-debt"],
        },
        {
            "id": "valuation-and-risk-margin",
            "label": "Require the existing risk margin and financing evidence",
            "threshold": hurdle_text,
            "upside_hurdle_pct": hurdle,
            "modeled_entry_price_for_hurdle": comparison["threshold_usd"],
            "required_modeled_value_for_hurdle": required_value_at_reference,
            "status": "Authored investment criterion, not a trading instruction",
            "rationale": "Meeting the price/value hurdle alone does not establish executable funding or replacement economics.",
            "source_ids": ["underwriting-call"],
        },
    ]
    result = {
        "schema_version": "1.0",
        "ticker": "CRWV",
        "review_date": reviewed,
        "cutoff": model["cutoff"],
        "target_date": model["target_date"],
        "unit": "USD millions and shares millions except modeled per-share USD and percent changes",
        "reference": {
            "price": None,
            "as_of": model["reference"]["as_of"],
            "source": "underwriting-" + model["reference"]["source"],
            "basis": "Dated attributed reference displayed in the existing underwriting report; raw provider price excluded from this decision resource.",
        },
        "call": call,
        "holder": {
            "label": "Existing holder",
            "assessment": "Reassess" if needs_reunderwriting else "Hold",
            "rationale": model["call"]["summary"],
        },
        "new_money": {
            "label": "New fundamental money",
            "assessment": "Wait",
            "rationale": call.get("rating_hurdle", call["falsifier"]),
        },
        "prior_call": prior,
        "price_comparison": comparison,
        "instruments": instruments,
        "funding": {
            "as_of": opening_date,
            "period_start": raw_case["periods"][0]["start"],
            "period_end": model["target_date"],
            "base": before,
            "after_evidenced_events": after,
            "delta": delta,
            "status": (
                "model_update_required"
                if needs_reunderwriting
                else "no_incremental_evidenced_funding"
            ),
            "assessment": (
                "New economic evidence requires a reviewed model update; new value and dilution outcomes are withheld."
                if needs_reunderwriting
                else "These observations add no post-opening financing; the dated conditional base case is unchanged."
            ),
            "sources_and_uses": _cash_reconciliation(model, before_case),
            "periods": deepcopy(before_case["bridge"]),
            "additional_award_shares_m": before_case["additional_shares"],
            "equity_capacity": deepcopy(before_case.get("equity_capacity")),
            "issue_price_after_discount": before_case["issue"]["actual_issue_price"],
            "issuance_discount": before_case["issue"]["discount"],
            "issuance_fee_rate": before_case["issue"]["fee_rate"],
            "valuation": deepcopy(before_case["valuation"]),
            "annual_operating": deepcopy(before_case["annual_operating"]),
        },
        "sensitivity": deepcopy(model["computed"]["sensitivity"]),
        "triggers": triggers,
        "sources": sources,
        "limitations": [
            "Evidence review and the financial model have different dates; the financing/valuation model retains its explicit cutoff.",
            "Zero incremental postings mean these specific observations do not add post-opening funding; they do not prove the company had no other cash or debt movements.",
            "A facility entering syndication, prospective deposits, construction-in-progress assets and undrawn conditional capacity are not interchangeable cash receipts.",
            "The base scenario still assumes new debt and hypothetical equity; marketing evidence does not make that path assured.",
            "A newly documented economic draw or amended financial terms requires another underwriting review; unknown outcomes are withheld rather than assigned zero.",
        ],
    }

    proposal_values = [
        event["amount_usd_m"]
        for event in dalton_events
        if event["kind"] == "proposal" and event["amount_usd_m"] is not None
    ]
    original = proposal_values[0] if proposal_values else None
    proposal_text = (
        f"a ${original / 1000:g}B proposal"
        if original is not None
        else "a reported proposal"
    )
    marketed_text = (
        f"a ${amount / 1000:g}B lender offering"
        if amount is not None
        else "a lender offering with unverified size"
    )
    cfo_source = dalton["sources"].get("ubs-cfo-20261201")
    cfo_date = date.fromisoformat(cfo_source["published"]) if cfo_source else None
    cfo_confirmation = (
        f" On {cfo_date.strftime('%B')} {cfo_date.day} the CFO confirmed marketing."
        if cfo_date
        else ""
    )
    opening_day = date.fromisoformat(opening_date)
    reference_day = date.fromisoformat(model["reference"]["as_of"])
    result["change_summary"] = (
        f"Dalton moved from {proposal_text} to {marketed_text}."
        + cfo_confirmation
        + " A commitment and draw remain unverified. "
        + f"The separate ${draw['amount_usd_m'] / 1000:g}B DDTL 5.5 draw is already in the {opening_day.strftime('%B')} {opening_day.day} opening. "
        + f"At the {reference_day.strftime('%B')} {reference_day.day} reference close the base case offered {before['return_pct']:.2f}% upside"
        + (
            f" against the {hurdle:g}% hurdle for a new Buy."
            if hurdle is not None
            else "."
        )
    )
    result["comparison_basis"] = {
        "reference_session": model["reference"]["as_of"],
        "upside_hurdle_pct": hurdle,
        "note": "Scenario return and Hold/Wait comparison use the dated reference session, not today's quote. The authored risk margin alone is insufficient without financing and replacement-economics evidence.",
    }
    relative_to_hurdle = (
        "below"
        if hurdle is not None and before["return_pct"] < hurdle
        else (
            "above"
            if hurdle is not None and before["return_pct"] > hurdle
            else "equal to"
        )
    )
    result["call"]["summary"] = (
        f"At the {model['reference']['as_of']} reference session, the unchanged conditional base value is "
        f"${before['value_per_share']:.2f} ({before['return_pct']:+.2f}%). "
        + (
            f"That is {relative_to_hurdle} the authored {hurdle:g}% upside hurdle. "
            if hurdle is not None
            else ""
        )
        + "The newer financing evidence does not yet establish incremental usable cash or remove execution risk."
    )
    if needs_reunderwriting:
        result["change_summary"] = (
            (
                "A newly documented Dalton draw is recorded."
                if latest_stage == "draw"
                else "New financing evidence is recorded; a reported commitment is not a draw."
            )
            + " Incremental project movements are shown separately. Updated financing, dilution and value outcomes await reviewed underwriting; the older marketed amount is not substituted for this new state."
        )
        result["call"]["status"] = "dated_call_pending_model_update"
        result["call"][
            "summary"
        ] = "The prior dated call remains reproducible, but newly observed financing has not yet been reconciled through the model. Updated value and dilution deltas are withheld."
        result["prior_call"]["unchanged"] = None
        result["prior_call"]["comparison_status"] = "pending_model_update"
    result["holder"]["rationale"] = result["call"]["summary"]
    return _without_raw_reference(result, model["reference"]["price"])
