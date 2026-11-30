"""Display-only comparison of compatible, dated issuer observations."""
from datetime import date
import json
from pathlib import Path

from .watch import finite, safe_url


METRICS = {
    "revenue": {
        "label": "Quarterly revenue", "unit": "USD",
        "definition": "Consolidated GAAP revenue for the latest reviewed three-month period, on the issuer’s reported continuing-operations basis.",
    },
    "growth": {
        "label": "Quarterly revenue growth YoY", "unit": "%",
        "definition": "Percentage change in consolidated quarterly revenue from the same fiscal quarter a year earlier, using comparable accounting scopes.",
    },
    "cash": {
        "label": "Cash and cash equivalents", "unit": "USD",
        "definition": "Consolidated balance-sheet cash and equivalents on the stated date, excluding restricted balances and investments.",
    },
    "rpo": {
        "label": "Remaining performance obligations", "unit": "USD",
        "definition": "Issuer-reported consideration allocated to unsatisfied or partly satisfied customer performance obligations at the measurement date. Recognition periods and exclusions vary.",
    },
}

# Qualify the actual period. A later report must not inherit an earlier quarter's caveats.
QUARTER_NOTES = {
    "nbis-2026-09-30": "Prior periods reflect the reclassification of Toloka to discontinued operations.",
    "iren-2026-09-30": "Includes AI cloud and bitcoin mining. The issuer rounds both comparison amounts to USD millions.",
    "hut-2026-09-30": "Includes American Bitcoin, after eliminating intercompany revenue.",
    "apld-2026-08-31": "Includes the consolidated ChronoScale business.",
    "wulf-2026-09-30": "Includes HPC lease and digital-asset revenue.",
    "wyfi-2026-09-30": "Includes termination fees and lease revenue following the reassessment of colocation arrangements.",
    "shaz-2026-09-30": "The prior-year quarter included legacy activities. Its small revenue base magnifies percentage growth.",
    "agpu-2026-09-30": "Continuing operations revenue came from Access. Helomics is classified as discontinued.",
}
RPO_FILE = Path(__file__).parent / "data" / "bubble_rpo.json"
IREN_SEC = "https://www.sec.gov/Archives/edgar/data/1878848/000187884826000066/iren-20260930.htm"
IREN_FILING = "https://iren.gcs-web.com/static-files/67ed720a-021d-471a-8d9c-ea109edec817"
REVENUE_SCOPES = {"consolidated issuer", "continuing operations", "consolidated continuing operations", "consolidated"}


def observation(fact, sources, date, label, caveat):
    if fact.get("value") is None or not date:
        return None
    for source_id in reversed(fact.get("source_ids", [])):
        source = sources.get(source_id, {})
        if safe_url(source.get("url")) and source.get("published_at"):
            url = source["url"]
            return {
                "value": float(finite(fact["value"])), "as_of": date, "period_label": label,
                "published_at": source["published_at"], "source_url": IREN_FILING if url == IREN_SEC else url,
                "caveat": caveat,
            }
    return None


def reviewed_rpo(ticker, record):
    """Require a dated primary passage before an authored RPO reaches the page."""
    text_fields = ("supporting_passage", "source_locator", "caveat", "period_label")
    if (record.get("evidence_status") != "reviewed_primary"
            or not all(str(record.get(field) or "").strip() for field in text_fields)
            or not safe_url(record.get("source_url"))
            or not record["source_url"].startswith("https://")):
        raise ValueError(f"{ticker} RPO requires reviewed primary-source evidence")
    if (date.fromisoformat(record["as_of"]) > date.fromisoformat(record["published_at"])
            or finite(record["value"]) < 0):
        raise ValueError(f"{ticker} RPO has an invalid value or reporting date")
    return record


def chart_dataset(snapshot):
    """Project the validated Watch snapshot; keep chart-only facts out of research exports."""
    sources = {s["id"]: s for s in snapshot["sources"]}
    rpo = json.loads(RPO_FILE.read_text())
    companies = {}
    for company in snapshot["companies"]:
        ticker = company["ticker"]
        if ticker not in snapshot["focus_tickers"]:
            continue
        row = {"missing": {}}
        companies[ticker] = row
        quarters = [q for q in company.get("quarters", []) if q.get("months") == 3 and q.get("period_type") == "quarter"]
        if quarters:
            quarter = max(quarters, key=lambda q: (q["period_end"], q["release_date"]))
            end, label = quarter["period_end"], quarter["fiscal_label"]
            note = QUARTER_NOTES.get(quarter["id"], "")
            metrics = quarter["metrics"]
            revenue = metrics["revenue"]
            if (revenue.get("scope", "").lower() in REVENUE_SCOPES and revenue.get("accounting_basis") == "GAAP"
                    and revenue.get("unit") == "USD" and revenue.get("period_end") == end):
                row["revenue"] = observation(revenue, sources, end, label, note)
                growth = metrics.get("revenue_yoy", {})
                if row["revenue"] and growth.get("formula") == "revenue_yoy/v1" and growth.get("scope") == revenue["scope"]:
                    row["growth"] = observation(growth, sources, end, label, note)
                    prior = metrics.get("revenue_prior_year", {})
                    if row["growth"] and prior.get("period_end"):
                        row["growth"]["prior_as_of"] = prior["period_end"]
                        row["growth"]["caveat"] = f"Compared with the quarter ended {prior['period_end']}. {note}".strip()
            if quarter["id"] == "agpu-2026-09-30":
                row["missing"]["growth"] = "Prior-year continuing revenue was zero. Percentage growth is undefined."
        balance = company.get("financing") or {}
        cash = balance.get("metrics", {}).get("cash", {})
        if cash.get("unit") == "USD":
            as_of = cash.get("as_of") or balance.get("as_of")
            row["cash"] = observation(cash, sources, as_of, "Balance sheet", cash.get("basis", ""))
        if ticker in rpo:
            row["rpo"] = reviewed_rpo(ticker, rpo[ticker])
        for key in METRICS:
            if row.get(key) is None:
                row.pop(key, None)
                row["missing"].setdefault(key, f"No comparable {METRICS[key]['label'].lower()} observation reviewed.")
    return {
        "companies": companies,
        "metrics": {key: metadata for key, metadata in METRICS.items() if sum(key in row for row in companies.values()) >= 3},
        "deferred": "1W, 1M, 3M and YTD returns lack a reusable, method-matched price series. Reported backlog lacks three comparable issuer definitions.",
    }
