"""A filed draw on an existing CRWV instrument demonstrates the cash bridge."""
from .credit_pilot import replay_credit_events


def build_credit_replay(watch):
    instrument = next(r for r in watch["financing_rates"] if r["id"] == "RATE-CRWV-DDTL55")
    agreement = next(s for s in watch["sources"] if s["id"] == "rate-crwv-ddtl55")
    q3 = next(s for s in watch["sources"] if s["id"] == "v2-crwv-q")
    sources = {
        agreement["id"]: {"title": "August financing 8-K", "published": agreement["published_at"],
                          "url": agreement["url"], "locator": "Item 1.01, DDTL 5.5 Facility"},
        "ddtl55-purposes": {
            "title": "DDTL 5.5 credit agreement", "published": agreement["published_at"],
            "url": "https://www.sec.gov/Archives/edgar/data/1769628/000176962826000357/ex101creditagreement.htm",
            "locator": "Sections 3.11 and 5.08, permitted uses of proceeds"},
        "ddtl55-first-draw": {
            "title": "CoreWeave June-quarter 10-Q", "published": "2026-08-12",
            "url": "https://www.sec.gov/Archives/edgar/data/1769628/000176962826000366/crwv-20260630.htm",
            "locator": "Subsequent Events, August DDTL 5.5 paragraph. The following paragraph describes a separate revolver."},
        q3["id"]: {"title": "CoreWeave September-quarter 10-Q", "published": q3["published_at"],
                   "url": q3["url"], "locator": "Note 10, debt table, DDTL 5.5 Facility, September 30 principal"},
    }
    facility_id = instrument["id"]
    commitment = {
        "id": "signed", "kind": "commitment", "date": instrument["as_of"], "available_date": agreement["published_at"],
        "amount_usd_m": 2600, "source_ids": [agreement["id"]],
        "description": "The borrower signed on August 7. The August 10 filing disclosed the conditional facility."}
    draw = {
        "id": "reported-draw", "economic_id": "initial-ddtl55-funding", "kind": "draw",
        "date": "2026-08-12", "date_precision": "disclosed_by", "available_date": "2026-08-12",
        "amount_usd_m": 1200, "cash_scope": "restricted", "cash_amount_basis": "gross_before_fees",
        "source_ids": ["ddtl55-first-draw", "ddtl55-purposes"],
        "description": "By August 12 the borrower had drawn $1.2B. The precise settlement day, fees paid from proceeds and remaining cash were undisclosed."}
    events = [commitment, draw]
    opened = replay_credit_events(events, scope_id=facility_id, as_of=commitment["available_date"])
    funded = replay_credit_events(events, scope_id=facility_id, as_of=draw["available_date"])
    repeated = replay_credit_events(events, scope_id=facility_id, opening=funded, as_of=funded["as_of"])
    # This statement balance is for this facility, not all CoreWeave debt.
    september = {"scope_id": facility_id, "as_of": "2026-09-30",
                 "balances": {"unrestricted_cash_usd_m": None, "restricted_cash_usd_m": None,
                              "customer_advance_liability_usd_m": None, "debt_usd_m": 1555}}
    carried = replay_credit_events(events, scope_id=facility_id, opening=september, as_of=q3["published_at"])

    def step(label, state, description, source_ids):
        return {
            "label": label, "as_of": state["as_of"], "description": description, "source_ids": source_ids,
            "committed_usd_m": commitment["amount_usd_m"],
            "project_gross_cash_inflow_usd_m": state["gross_cash_inflows"]["restricted_cash_usd_m"],
            "debt_added_usd_m": state["known_net_movements"]["debt_usd_m"],
            "parent_unrestricted_cash_added_usd_m": state["known_net_movements"]["unrestricted_cash_usd_m"],
            "net_project_cash_usd_m": state["balances"]["restricted_cash_usd_m"],
            "principal_balance_usd_m": state["balances"]["debt_usd_m"],
            "applied_event_ids": state["applied_event_ids"],
            "already_in_opening_event_ids": state["already_in_opening_event_ids"],
        }

    return {
        "schema_version": "1.0", "instrument_id": facility_id, "issuer": "CRWV",
        "name": "CoreWeave DDTL 5.5", "borrower": instrument["borrower"], "unit": "USD millions",
        "description": "This separate facility demonstrates a documented draw. Totals are cumulative postings from the stated opening. Permitted uses include equipment, a liquidity account and fees. Gross project proceeds do not establish a GAAP restricted-cash balance or funds available to the parent.",
        "sources": sources, "events": events,
        "steps": [
            step("Agreement disclosed", opened, commitment["description"], commitment["source_ids"]),
            step("Draw disclosed", funded, draw["description"], draw["source_ids"]),
            step("Same draw replayed", repeated, "Reprocessing the same disclosure preserves the first posting. Incremental cash and principal are both zero.", draw["source_ids"]),
            step("Replay against the September statement", carried,
                 "The September 30 opening already contains $1,555M of principal. Replaying the earlier draw against this opening posts zero additional principal or cash.",
                 [q3["id"], "ddtl55-first-draw"]),
        ],
    }
