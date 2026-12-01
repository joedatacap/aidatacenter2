"""Versioned, sourced credit terms and scope-safe dated event replay.

Stages are evidence, not interchangeable cash. No balance is manufactured from
an unknown opening. Known net movements are reported separately from balances.
Gross draw proceeds never become known net cash without an explicit cash amount.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from neocloud.underwriting import day, number, source_url, text

DATA = Path(__file__).parent / "data" / "credit_pilot"
SCHEMA_VERSION = "1.0"
INSTRUMENT_IDS = ("crwv-dalton", "lambda-compute-i", "agpu-georgia")
KINDS = {
    "proposal",
    "syndication",
    "commitment",
    "rating",
    "seller_claim",
    "draw",
    "customer_advance",
    "repayment",
    "noncash",
}
FINANCIAL_KINDS = {"draw", "customer_advance", "repayment", "noncash"}
BALANCE_KEYS = (
    "unrestricted_cash_usd_m",
    "restricted_cash_usd_m",
    "debt_usd_m",
    "customer_advance_liability_usd_m",
)
CASH_KEYS = BALANCE_KEYS[:2]


def _id(value, label):
    text(value, label)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*", value):
        raise ValueError(f"{label}: stable plain identifier required")
    return value


def _fingerprint(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def _optional_number(value, label, *, signed=False):
    if value is not None:
        number(value, label, minimum=None if signed else 0)
    return value


def _normalize_event(event, *, default_scope=None, sources=None, review_date=None):
    if not isinstance(event, dict):
        raise ValueError("event: object required")
    normalized = deepcopy(event)
    _id(event.get("id"), "event.id")
    scope = _id(event.get("scope_id", default_scope), "event.scope_id")
    economic = _id(event.get("economic_id", event["id"]), "event.economic_id")
    kind = event.get("kind")
    if kind not in KINDS:
        raise ValueError(
            "event.kind: explicit supported economic/evidence type required"
        )
    event_date = day(event.get("date"), "event.date")
    if event_date > date.today():
        raise ValueError("event: future observed event prohibited")
    if review_date is not None and event_date > day(review_date, "review_date"):
        raise ValueError("event: after instrument review date")
    if "amount_usd_m" not in event:
        raise ValueError("event.amount_usd_m: explicit numeric amount or null required")
    _optional_number(event["amount_usd_m"], "event.amount_usd_m")
    text(event.get("description"), "event.description")
    ids = event.get("source_ids")
    if (
        not isinstance(ids, list)
        or not ids
        or any(not isinstance(sid, str) for sid in ids)
    ):
        raise ValueError("event.source_ids: nonempty evidence references required")
    if sources is not None and any(
        not isinstance(sid, str) or sid not in sources for sid in ids
    ):
        raise ValueError("event.source_ids: unresolved evidence reference")
    available = event.get("available_date", event.get("observed_at", event["date"]))
    # The observed economic date can precede publication. A historical replay
    # cannot use the observation until its supporting disclosure was available.
    available_date = max(event_date, day(available, "event.available_date"))
    if sources is not None:
        available_date = max(
            available_date,
            *(day(sources[sid]["published"], "source.published") for sid in ids),
        )
    if review_date is not None and available_date > day(review_date, "review_date"):
        raise ValueError("event: evidence unavailable at review date")
    if available_date > date.today():
        raise ValueError("event: future evidence prohibited")
    if kind in ("draw", "customer_advance", "repayment"):
        if event.get("cash_scope") not in ("unrestricted", "restricted"):
            raise ValueError(
                "cash event: explicit unrestricted/restricted scope required"
            )
        basis = event.get("cash_amount_basis")
        if basis not in (None, "net", "gross_before_fees"):
            raise ValueError("cash_amount_basis: net or gross_before_fees required")
        if "cash_amount_usd_m" in event:
            _optional_number(event["cash_amount_usd_m"], "cash_amount_usd_m")
            if event["cash_amount_usd_m"] is not None and basis is None:
                raise ValueError("cash amount: explicit net/gross basis required")
        if "gross_cash_amount_usd_m" in event:
            _optional_number(
                event["gross_cash_amount_usd_m"], "gross_cash_amount_usd_m"
            )
        if "debt_amount_usd_m" in event:
            _optional_number(event["debt_amount_usd_m"], "debt_amount_usd_m")
        if "liability_amount_usd_m" in event:
            _optional_number(event["liability_amount_usd_m"], "liability_amount_usd_m")
    if kind == "noncash":
        for field in ("debt_delta_usd_m", "advance_liability_delta_usd_m"):
            if field in event:
                _optional_number(event[field], field, signed=True)
        if event.get("cash_amount_usd_m") not in (None, 0):
            raise ValueError("noncash event: cash cannot be introduced")
    normalized.update(
        scope_id=scope, economic_id=economic, available_date=available_date.isoformat()
    )
    return normalized


def _economic_key(event):
    key = event["scope_id"] + "/" + event["economic_id"]
    # Evidence stages may refer to the same facility as its later cash receipt.
    # Their scoped keys must not suppress a subsequent genuine draw.
    return key if event["kind"] in FINANCIAL_KINDS else key + "/" + event["kind"]


def _effect_signature(event):
    # Descriptions, source aliases and observation IDs do not create another
    # receipt. Conflicting economic amounts cannot silently replace prior facts.
    return _fingerprint(
        {
            key: event.get(key)
            for key in (
                "kind",
                "date",
                "amount_usd_m",
                "cash_scope",
                "cash_amount_basis",
                "cash_amount_usd_m",
                "debt_amount_usd_m",
                "liability_amount_usd_m",
                "debt_delta_usd_m",
                "advance_liability_delta_usd_m",
                "gross_cash_amount_usd_m",
            )
        }
    )


def _event_effects(event):
    effects = {key: 0.0 for key in BALANCE_KEYS}
    gross = {key: 0.0 for key in CASH_KEYS}
    kind = event["kind"]
    if kind not in FINANCIAL_KINDS:
        return effects, gross
    if kind == "noncash":
        effects["debt_usd_m"] = event.get("debt_delta_usd_m", 0)
        effects["customer_advance_liability_usd_m"] = event.get(
            "advance_liability_delta_usd_m", 0
        )
        return effects, gross
    cash_key = event["cash_scope"] + "_cash_usd_m"
    sign = -1 if kind == "repayment" else 1
    cash_amount = event.get("cash_amount_usd_m")
    if event.get("cash_amount_basis") == "net" and cash_amount is not None:
        effects[cash_key] = sign * cash_amount
        if kind != "repayment":
            gross[cash_key] = event.get("gross_cash_amount_usd_m")
    else:
        # Source identifies a draw, not necessarily cash net of fees/escrows.
        effects[cash_key] = None
        if kind != "repayment":
            gross[cash_key] = event.get("gross_cash_amount_usd_m")
            if (
                "gross_cash_amount_usd_m" not in event
                and event.get("cash_amount_basis") == "gross_before_fees"
            ):
                gross[cash_key] = (
                    cash_amount if cash_amount is not None else event["amount_usd_m"]
                )
    if kind in ("draw", "repayment"):
        principal = event.get("debt_amount_usd_m", event["amount_usd_m"])
        effects["debt_usd_m"] = sign * principal if principal is not None else None
    elif kind == "customer_advance":
        effects["customer_advance_liability_usd_m"] = event.get(
            "liability_amount_usd_m", event["amount_usd_m"]
        )
    return effects, gross


def replay_credit_events(events, opening=None, as_of=None, scope_id=None):
    """Replay one scope; pass the previous result as opening to resume safely.

    Event IDs identify observations; economic_id identifies the same receipt or
    claim across sources. Reusing either key for conflicting facts is rejected.
    An opening covers ALL economic events dated on/before its balance date.
    Its included_event_ids may additionally identify pre-booked later receipts.
    The same complete replay output can be reapplied without changing history.
    """
    if not isinstance(events, list):
        raise ValueError("events: array required")
    if opening is not None and not isinstance(opening, dict):
        raise ValueError("opening: explicit scoped balances required")
    if (
        opening is not None
        and opening.get("schema_version", SCHEMA_VERSION) != SCHEMA_VERSION
    ):
        raise ValueError("opening: unsupported replay schema version")
    inferred = scope_id or (opening or {}).get("scope_id")
    if inferred is None:
        scopes = {event.get("scope_id") for event in events if isinstance(event, dict)}
        if len(scopes) == 1:
            inferred = scopes.pop()
    scope = _id(inferred, "replay.scope_id")
    if opening is not None and opening.get("scope_id") != scope:
        raise ValueError("opening: unrelated cash/debt scope")
    normalized = [_normalize_event(event, default_scope=scope) for event in events]
    if any(event["scope_id"] != scope for event in normalized):
        raise ValueError("event: unrelated cash/debt scope")
    last_date = max(
        (max(event["date"], event["available_date"]) for event in normalized),
        default=(opening or {}).get("as_of", date.today().isoformat()),
    )
    last_date = max(last_date, (opening or {}).get("as_of", last_date))
    cutoff = day(as_of or last_date, "replay.as_of")
    if cutoff > date.today():
        raise ValueError("replay: future observation cutoff prohibited")
    knowledge_date = (
        day(opening["as_of"], "opening.as_of") if opening is not None else None
    )
    if knowledge_date is not None and cutoff < knowledge_date:
        raise ValueError(
            "opening: cannot replay backwards from a later knowledge cutoff"
        )
    baseline = (opening or {}).get("balance_as_of", (opening or {}).get("as_of"))
    # A replay output records its knowledge cutoff separately from the original
    # balance date. A newly disclosed earlier draw is not automatically covered.
    balance_date = (
        day(baseline, "opening.balance_as_of") if baseline is not None else None
    )
    if (
        balance_date is not None
        and knowledge_date is not None
        and balance_date > knowledge_date
    ):
        raise ValueError("opening: balance date after knowledge cutoff")
    balances = {key: None for key in BALANCE_KEYS}
    if opening is not None:
        supplied = opening.get("balances")
        if not isinstance(supplied, dict) or set(supplied) != set(BALANCE_KEYS):
            raise ValueError(
                "opening.balances: every balance must be explicit numeric or null"
            )
        for key in BALANCE_KEYS:
            balances[key] = _optional_number(supplied[key], "opening." + key)
    movements = {
        key: (opening or {}).get("known_net_movements", {}).get(key, 0.0)
        for key in BALANCE_KEYS
    }
    gross = {
        key: (opening or {}).get("gross_cash_inflows", {}).get(key, 0.0)
        for key in CASH_KEYS
    }
    for key, value in movements.items():
        number(value, "opening.known_net_movements." + key)
    for key, value in gross.items():
        _optional_number(value, "opening.gross_cash_inflows." + key)
    applied = list((opening or {}).get("applied_event_ids", []))
    initially_included = list((opening or {}).get("included_event_ids", []))
    included = set(initially_included) | set(applied)
    covered = list((opening or {}).get("already_in_opening_event_ids", []))
    duplicate_ids = list((opening or {}).get("duplicate_observation_ids", []))
    unknown_ids = list((opening or {}).get("unknown_event_ids", []))
    history = deepcopy((opening or {}).get("history", []))
    observations = dict((opening or {}).get("observations", {}))
    economics = dict((opening or {}).get("economic_events", {}))
    for event in sorted(
        normalized, key=lambda e: (e["available_date"], e["date"], e["id"])
    ):
        if (
            max(
                day(event["date"], "event.date"),
                day(event["available_date"], "available_date"),
            )
            > cutoff
        ):
            continue
        observation_id = scope + "/" + event["id"]
        observation_fingerprint = _fingerprint(event)
        if observation_id in observations:
            if observations[observation_id] != observation_fingerprint:
                raise ValueError(
                    "observation ID reused for changed evidence; append a new version"
                )
            continue
        key, effect_fingerprint = _economic_key(event), _effect_signature(event)
        if (
            key in economics
            and economics[key] != effect_fingerprint
            and event["kind"] in FINANCIAL_KINDS
        ):
            raise ValueError(
                "economic event reused with conflicting date, amount or cash scope"
            )
        before = deepcopy(balances)
        if key in economics and economics[key] == effect_fingerprint:
            duplicate_ids.append(observation_id)
            treatment = "duplicate_observation_no_movement"
        elif event["kind"] in FINANCIAL_KINDS and (
            (
                balance_date is not None
                and day(event["date"], "event.date") <= balance_date
            )
            or key in included
            or event["economic_id"] in included
        ):
            covered.append(key)
            treatment = "already_in_opening_no_movement"
        else:
            effects, gross_effects = _event_effects(event)
            for field, delta in effects.items():
                if delta is None:
                    balances[field] = None
                else:
                    movements[field] += delta
                    if balances[field] is not None:
                        balances[field] += delta
                        if balances[field] < -1e-7:
                            raise ValueError(
                                "event movement exceeds evidenced scoped opening balance"
                            )
            for field, delta in gross_effects.items():
                gross[field] = (
                    gross[field] + delta
                    if gross[field] is not None and delta is not None
                    else None
                )
            if any(delta is None for delta in effects.values()):
                unknown_ids.append(key)
            if event["kind"] in FINANCIAL_KINDS:
                applied.append(key)
                treatment = (
                    "noncash_no_cash_movement"
                    if event["kind"] == "noncash"
                    else "documented_economic_movement"
                )
            else:
                treatment = (
                    "seller_claim_separate_from_funded_debt"
                    if event["kind"] == "seller_claim"
                    else "evidence_only_no_cash_or_debt"
                )
        economics[key] = effect_fingerprint
        observations[observation_id] = observation_fingerprint
        history.append(
            {
                "event_id": event["id"],
                "economic_id": key,
                "date": event["date"],
                "available_date": event["available_date"],
                "kind": event["kind"],
                "treatment": treatment,
                "before": before,
                "after": deepcopy(balances),
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "scope_id": scope,
        "as_of": cutoff.isoformat(),
        "balance_as_of": balance_date.isoformat() if balance_date else None,
        "included_event_ids": initially_included,
        "balances": balances,
        "known_net_movements": movements,
        "gross_cash_inflows": gross,
        "applied_event_ids": applied,
        "already_in_opening_event_ids": covered,
        "duplicate_observation_ids": duplicate_ids,
        "unknown_event_ids": unknown_ids,
        "history": history,
        "observations": observations,
        "economic_events": economics,
        "balance_basis": "Unknown openings stay unknown. Known movements are not current balances; gross receipts exclude unverified fees and are not unrestricted net liquidity.",
    }


def validate_credit_instrument(raw):
    if not isinstance(raw, dict):
        raise ValueError("instrument: object required")
    if raw.get("schema_version", SCHEMA_VERSION) != SCHEMA_VERSION:
        raise ValueError("instrument: unsupported schema version")
    _id(raw.get("id"), "instrument.id")
    for key in ("issuer", "name"):
        text(raw.get(key), "instrument." + key)
    reviewed = day(raw.get("review_date"), "review_date")
    if reviewed > date.today():
        raise ValueError("review_date: future review prohibited")
    sources = raw.get("sources")
    if not isinstance(sources, dict) or not sources:
        raise ValueError("sources: evidence register required")
    for sid, source in sources.items():
        _id(sid, "source.id")
        if not isinstance(source, dict):
            raise ValueError("source: metadata object required")
        for key in ("title", "locator"):
            text(source.get(key), "source." + key)
        source_url(source.get("url"))
        if day(source.get("published"), "source.published") > reviewed:
            raise ValueError("source: evidence after review date")
    terms = raw.get("terms")
    if not isinstance(terms, dict):
        raise ValueError("terms: sourced field objects required")
    required = {
        "borrower",
        "collateral",
        "offtaker_support",
        "parent_recourse",
        "pricing",
    }
    if required - terms.keys():
        raise ValueError(
            "terms: required distinctions must be explicit, including unknowns"
        )
    for key, term in terms.items():
        if not isinstance(term, dict) or "value" not in term:
            raise ValueError("term: explicit display value or null required")
        value = term["value"]
        if value is not None:
            text(value, "term.value")
        refs = term.get("source_ids")
        if (
            not isinstance(refs, list)
            or any(not isinstance(sid, str) or sid not in sources for sid in refs)
            or (value is not None and not refs)
        ):
            raise ValueError("term: unresolved source references")
        if term.get("note") is not None:
            text(term["note"], "term.note")
    pricing = raw.get("pricing_observations", [])
    if not isinstance(pricing, list):
        raise ValueError("pricing_observations: typed observations array required")
    pricing_kinds = {
        "indicative_yield_range",
        "indicative_spread",
        "indicative_issue_price",
        "fixed_coupon",
        "stated_cash_interest",
        "accounting_discount",
        "floating_spread",
        "market_yield",
        "replacement_rate",
    }
    for observation in pricing:
        if (
            not isinstance(observation, dict)
            or observation.get("kind") not in pricing_kinds
        ):
            raise ValueError(
                "pricing observation: supported distinct pricing kind required"
            )
        if day(observation.get("as_of"), "pricing.as_of") > reviewed:
            raise ValueError(
                "pricing observation: future economic observation/check date"
            )
        expected_unit = {
            "floating_spread": "bp",
            "indicative_spread": "bp",
            "indicative_issue_price": "percent of par",
        }.get(observation["kind"], "percent")
        if observation.get("unit") != expected_unit:
            raise ValueError(
                "pricing observation: distinguish basis points from percent"
            )
        for bound in ("low", "high"):
            if bound not in observation:
                raise ValueError(
                    "pricing observation: explicit nullable bounds required"
                )
            _optional_number(observation[bound], "pricing." + bound, signed=True)
        low, high = observation["low"], observation["high"]
        if low is not None and high is not None and low > high:
            raise ValueError("pricing observation: reversed range")
        ids = observation.get("source_ids")
        if (
            not isinstance(ids, list)
            or not ids
            or any(not isinstance(sid, str) or sid not in sources for sid in ids)
        ):
            raise ValueError("pricing observation: unresolved source references")
        text(observation.get("description"), "pricing.description")
        if observation["kind"] == "market_yield" and (
            low is not None or high is not None
        ):
            text(observation.get("yield_convention"), "pricing.yield_convention")
            try:
                timestamp = datetime.fromisoformat(
                    observation["observed_at"].replace("Z", "+00:00")
                )
            except (KeyError, ValueError, TypeError):
                raise ValueError(
                    "market yield: dated timestamp and yield convention required"
                ) from None
            if timestamp.tzinfo is None or timestamp.date() != day(
                observation["as_of"], "pricing.as_of"
            ):
                raise ValueError(
                    "market yield: timezone-aware timestamp must match observation date"
                )
            if timestamp > datetime.now(timezone.utc):
                raise ValueError("market yield: future timestamp prohibited")
    events = raw.get("events")
    if not isinstance(events, list):
        raise ValueError("events: sourced dated array required")
    normalized = [
        _normalize_event(
            event,
            default_scope=raw["id"],
            sources=sources,
            review_date=raw["review_date"],
        )
        for event in events
    ]
    if any(event["scope_id"] != raw["id"] for event in normalized):
        raise ValueError("instrument events: unrelated borrower/facility scope")
    # Run conflict checks without inventing an opening.
    replay_credit_events(normalized, scope_id=raw["id"], as_of=raw["review_date"])
    review = raw.get("review")
    if (
        not isinstance(review, dict)
        or not isinstance(review.get("checked"), list)
        or not review["checked"]
    ):
        raise ValueError("review: checked disclosure channels required")
    for checked in review["checked"]:
        if not isinstance(checked, dict):
            raise ValueError("review.checked: channel result objects required")
        source_url(checked.get("url"))
        text(checked.get("finding"), "review.finding")
    text(review.get("gap"), "review.gap")
    return normalized


def project_credit_instrument(raw):
    events = validate_credit_instrument(raw)
    unique = {}
    for event in sorted(
        events, key=lambda e: (e["date"], e["available_date"], e["id"])
    ):
        unique.setdefault(_economic_key(event), event)
    stage_amounts = {}
    for kind, field in (
        ("proposal", "proposed_usd_m"),
        ("syndication", "marketed_usd_m"),
        ("commitment", "committed_usd_m"),
        ("draw", "drawn_usd_m"),
        ("seller_claim", "seller_claim_usd_m"),
    ):
        candidates = (
            unique.values()
            if kind == "draw"
            else sorted(events, key=lambda e: (e["date"], e["available_date"], e["id"]))
        )
        stage = [event for event in candidates if event["kind"] == kind]
        if not stage:
            stage_amounts[field] = None
        elif kind == "draw":
            stage_amounts[field] = (
                None
                if any(event["amount_usd_m"] is None for event in stage)
                else sum(event["amount_usd_m"] for event in stage)
            )
        else:
            # Later proposal/commitment observations replace that stage's
            # headline, never add successive announcements of one facility.
            stage_amounts[field] = stage[-1]["amount_usd_m"]
    kinds = {event["kind"] for event in events}
    status_by_priority = (
        ("draw", "documented_draw"),
        ("commitment", "conditional_commitment"),
        ("syndication", "in_syndication"),
        ("proposal", "proposed"),
        ("seller_claim", "seller_claim"),
    )
    status = next(
        (label for kind, label in status_by_priority if kind in kinds),
        "reviewed_no_documented_draw",
    )
    projection = {
        "status": status,
        "has_documented_draw": "draw" in kinds,
        **stage_amounts,
        "event_history": sorted(
            events, key=lambda e: (e["date"], e["available_date"], e["id"])
        ),
        "replay": replay_credit_events(
            events, scope_id=raw["id"], as_of=raw["review_date"]
        ),
        "scope_note": "Instrument-specific evidence. Proposed, marketed, committed, seller-claimed and drawn amounts are separate stages, never additive funding or a company-wide debt total.",
    }
    return {**deepcopy(raw), "schema_version": SCHEMA_VERSION, "projection": projection}


def load_credit_instrument(instrument_id, data_dir=DATA):
    if instrument_id not in INSTRUMENT_IDS:
        raise ValueError("Unsupported credit-pilot instrument")
    path = Path(data_dir) / f"{instrument_id}.json"
    raw = json.loads(path.read_text())
    if raw.get("id") != instrument_id:
        raise ValueError("Credit instrument file identity mismatch")
    return project_credit_instrument(raw)


def load_credit_pilot(data_dir=DATA):
    instruments = [
        load_credit_instrument(identifier, data_dir) for identifier in INSTRUMENT_IDS
    ]
    return {
        "schema_version": SCHEMA_VERSION,
        "review_date": max(row["review_date"] for row in instruments),
        "instruments": instruments,
    }
