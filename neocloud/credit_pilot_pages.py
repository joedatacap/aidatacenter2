"""Read-only credit pilot views of the same reviewed projection exposed by JSON."""
from html import escape
from math import isfinite
from urllib.parse import urlsplit

CSS = """
.cp-section{margin:32px 0;scroll-margin-top:16px}
.cp-section h2,.cp-record h3{font-family:Georgia,serif;font-weight:500}
.cp-note{font-size:.9rem;color:var(--muted)}
.cp-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.cp-card,.cp-record{min-width:0;background:white;border:1px solid var(--line);border-radius:5px;padding:18px}
.cp-record{margin:18px 0}
.cp-record h3{font-size:1.55rem;line-height:1.2;margin:8px 0 12px}
.cp-card p,.cp-record p{overflow-wrap:anywhere}
.cp-card h3,.cp-card h4{font-size:.9rem;margin:0 0 8px}
.cp-topline{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:start;gap:10px}
.cp-status{display:inline-block;padding:4px 8px;font-size:.8rem;background:#e7eee4;border:1px solid #bdcbbb;border-radius:3px}
.cp-proposed{background:#f6eee0;border-color:#e2cfaa}
.cp-unknown{color:var(--muted)}
.cp-amounts{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:16px 0}
.cp-amounts>div{background:#f3f6ef;padding:11px;min-width:0}
.cp-amounts small{display:block;font-size:.76rem;color:var(--muted)}
.cp-amounts strong{display:block;font-size:1.05rem;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.cp-card .cp-amounts{grid-template-columns:1fr 1fr}
.cp-value{margin:5px 0 10px}
.cp-evidence{font-size:.8rem;margin:10px 0}
.cp-evidence p{margin:6px 0}
.cp-evidence summary{font-size:.8rem}
.cp-evidence blockquote{white-space:pre-wrap;overflow-wrap:anywhere;margin:12px 0;padding:12px;border-left:3px solid #8ca887;background:#edf2e9}
.cp-source-label{display:block;color:var(--muted);font-size:.77rem}
.cp-terms{margin-top:18px}
.cp-table{font-size:.88rem;min-width:620px}
.cp-table th{white-space:normal;font-size:.8rem}
.cp-table td{min-width:130px;overflow-wrap:anywhere}
.cp-table .cp-term-name{font-weight:600;min-width:140px}
.cp-cash{min-width:560px}
.cp-history{list-style:none;padding:0}
.cp-history>li{border-left:2px solid #c4d3c4;padding:2px 0 16px 17px;margin:0 0 0 4px}
.cp-history h4{font-size:.95rem;margin:0 0 5px}
.cp-history p{font-size:.88rem;margin:5px 0}
.cp-history time{font-size:.8rem;color:var(--muted)}
.cp-history details{padding-bottom:0}
.cp-data{font-size:.86rem;overflow-wrap:anywhere}
.cp-data dl{margin:10px 0;padding:12px;background:#f2f5ee;border:1px solid var(--line)}
.cp-data dd{overflow-wrap:anywhere;margin:3px 0 10px}
.cp-links{display:flex;flex-wrap:wrap;gap:10px 20px;font-size:.9rem;margin:16px 0}
.cp-review{font-size:.88rem}
.cp-review li{overflow-wrap:anywhere}
.cp-replay{border-top:2px solid var(--ink);padding-top:20px}
.cp-route-link{font-size:.88rem}
.cp-section .scroll:focus-visible,.cp-record .scroll:focus-visible{outline:3px solid #ec9c2f;outline-offset:3px}
@media(max-width:700px){
 .cp-grid{grid-template-columns:1fr}
 .cp-record,.cp-card{padding:14px}
 .cp-amounts{grid-template-columns:1fr 1fr}
 .cp-amounts strong{font-size:1rem}
 .cp-table td,.cp-table th{padding:9px}
}
"""

STATUSES = {
    "documented_draw": "Documented draw",
    "conditional_commitment": "Conditional commitment",
    "proposed": "Proposed",
    "in_syndication": "In syndication",
    "reviewed_no_documented_draw": "Reviewed; no documented draw",
    "seller_claim": "Seller claim",
}
BALANCES = (
    ("unrestricted_cash_usd_m", "Unrestricted cash"),
    ("restricted_cash_usd_m", "Restricted cash"),
    ("debt_usd_m", "Debt"),
    ("customer_advance_liability_usd_m", "Customer-advance liability"),
)
STAGES = (
    ("proposed_usd_m", "Proposed"),
    ("marketed_usd_m", "Marketed"),
    ("committed_usd_m", "Committed"),
    ("drawn_usd_m", "Documented drawn"),
    ("seller_claim_usd_m", "Seller claim"),
)


def e(value):
    return escape(str(value), quote=True)


def public_url(value):
    try:
        parsed = urlsplit(str(value))
        return str(value) if parsed.scheme == "https" and parsed.netloc and not parsed.username else None
    except ValueError:
        return None


def missing():
    return '<span class="cp-unknown">Not verified</span>'


def show(value):
    return missing() if value is None or value == "" else e(value)


def money(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        return missing()
    return ("−$" if value < 0 else "$") + f"{abs(value):,.3f}M"


def human(value):
    return str(value).replace("_", " ")


def raw(value):
    if isinstance(value, dict):
        return '<dl class="cp-data">' + "".join(
            "<dt>" + e(human(key)) + "</dt><dd>" + raw(item) + "</dd>" for key, item in value.items()
        ) + "</dl>"
    if isinstance(value, list):
        return "<ul>" + "".join("<li>" + raw(item) + "</li>" for item in value) + "</ul>"
    return show(value)


def table(headers, rows, classes=""):
    return '<div class="scroll" tabindex="0" role="region" aria-label="Scrollable credit evidence table"><table class="cp-table ' + e(classes) + '"><thead><tr>' + "".join(
        '<th scope="col">' + e(header) + "</th>" for header in headers
    ) + "</tr></thead><tbody>" + "".join(
        "<tr>" + "".join("<td>" + cell + "</td>" for cell in row) + "</tr>" for row in rows
    ) + "</tbody></table></div>"


def api_link(base, path, label, offline=False):
    href = ("/" if offline else base) + "api/v1/credit/" + path + ".json"
    return ('<span class="cp-note">Hosted JSON: <code>' + e(href) + "</code></span>" if offline
            else '<a data-credit-json href="' + e(href) + '">' + e(label) + "</a>")


def instrument_href(record, base, offline=False):
    identifier = record["id"]
    issuer = {"crwv-dalton": "crwv", "agpu-georgia": "agpu"}.get(identifier)
    if issuer:
        return "#" + issuer + "-credit-instruments" if offline else base + "research/" + issuer + "/#credit-instruments"
    return "#credit-" + identifier if offline else base + "research/credit/" + identifier + "/"


def citations(record, source_ids, label="Term evidence"):
    registry = record.get("sources", {})
    result = []
    for identifier in dict.fromkeys(source_ids or []):
        source = registry.get(identifier)
        if not source:
            result.append('<p class="cp-unknown">Unresolved source reference: ' + e(identifier) + "</p>")
            continue
        link = public_url(source.get("url"))
        title = e(source.get("title", identifier))
        if link:
            title = '<a href="' + e(link) + '">' + title + "</a>"
        result.append('<div data-credit-source="' + e(identifier) + '">' + title
            + '<span class="cp-source-label">Published ' + show(source.get("published"))
            + (" · " + e(human(source["source_kind"])) if source.get("source_kind") else "") + "</span>"
            + '<p><strong>Locator:</strong> ' + show(source.get("locator")) + "</p>"
            + ("<p>" + show(source["note"]) + "</p>" if source.get("note") else "")
            + ("<blockquote>" + e(source["excerpt"]) + "</blockquote>" if source.get("excerpt") else "")
            + "</div>")
    if not result:
        return '<p class="cp-note">No source reference supplied for this field.</p>'
    return '<details class="cp-evidence"><summary>' + e(label) + " (" + str(len(result)) + ")</summary>" + "".join(result) + "</details>"


def stage_amounts(record):
    projection = record.get("projection", {})
    return '<div class="cp-amounts">' + "".join(
        '<div data-credit-stage="' + key + '"><small>' + label + "</small><strong>" + money(projection.get(key)) + "</strong></div>"
        for key, label in STAGES
    ) + "</div>"


def status(record):
    state = record.get("projection", {}).get("status")
    return '<span class="cp-status' + (" cp-proposed" if state in {"proposed", "in_syndication"} else "") + '" data-credit-status="' + e(state or "") + '">' + e(STATUSES.get(state, human(state) if state else "Status not verified")) + "</span>"


def term_card(record, key, title):
    term = record.get("terms", {}).get(key, {})
    return ('<section class="cp-card" data-credit-term="' + e(key) + '"><h4>' + e(title) + '</h4><p class="cp-value" data-credit-value>' + show(term.get("value")) + "</p>"
        + ("<p class=\"cp-note\">" + show(term["note"]) + "</p>" if term.get("note") else "")
        + citations(record, term.get("source_ids", [])) + "</section>")


def cash_replay(record):
    replay = record.get("projection", {}).get("replay", {})
    balances, movements = replay.get("balances", {}), replay.get("known_net_movements", {})
    body = "<h4>Cash and claim bridge</h4><p class=\"cp-note\">USD millions. Unknown opening balances remain unknown. A proposal, commitment or seller claim is not cash received. Restricted proceeds do not become unrestricted parent liquidity.</p>"
    body += table(["Balance / claim", "Reconstructed balance", "Known event movement"], [
        [label, money(balances.get(key)), money(movements.get(key))] for key, label in BALANCES
    ], "cp-cash")
    body += '<p class="cp-note">Scope ' + show(replay.get("scope_id")) + " · replay as of " + show(replay.get("as_of")) + ". Known movements do not establish a missing balance.</p>"
    body += "<details><summary>Replay treatments and duplicate-observation checks</summary>" + raw(replay) + "</details>"
    return body


def event_history(record):
    events = record.get("projection", {}).get("event_history", record.get("events", []))
    body = '<h4>Status and sourcing history</h4><ol class="cp-history">'
    for event in events:
        body += '<li data-credit-event="' + e(event.get("id", "")) + '"><h4>' + e(human(event.get("kind", "Event"))) + "</h4>"
        body += '<time datetime="' + e(event.get("date", "")) + '">Event ' + show(event.get("date")) + "</time>"
        if event.get("available_date"):
            body += '<p class="cp-note">Publicly available ' + show(event["available_date"]) + "</p>"
        body += "<p>" + show(event.get("description")) + "</p>"
        if "amount_usd_m" in event:
            body += '<p class="cp-note">Event amount: ' + money(event["amount_usd_m"]) + " · classification remains " + e(human(event.get("kind", "unverified"))) + "</p>"
        body += citations(record, event.get("source_ids", []), "Event evidence") + "</li>"
    return body + "</ol>"


def instrument(record, base="", offline=False):
    identifier = record["id"]
    body = '<article class="cp-record" id="credit-' + e(identifier) + '" data-credit-instrument="' + e(identifier) + '"><div class="cp-topline"><span class="eyebrow">' + e(record.get("issuer", "")) + " / INSTRUMENT CREDIT</span>" + status(record) + "</div>"
    body += "<h3>" + e(record.get("name", identifier)) + '</h3><p class="cp-note">Evidence reviewed ' + show(record.get("review_date")) + "</p>"
    body += stage_amounts(record) + '<p class="cp-note">Stages are separate observations, never added together. Not verified does not mean zero. Documented drawn means cumulative distinct draw principal, not an outstanding balance or unused capacity. A seller claim is a liability, not a funded bank facility.</p>'
    body += '<div class="cp-grid">' + term_card(record, "borrower", "Legal borrower") + term_card(record, "pricing", "Pricing observation & kind") + term_card(record, "parent_recourse", "Parent recourse") + "</div>"
    rows = []
    for key, term in record.get("terms", {}).items():
        rows.append(['<span class="cp-term-name">' + e(human(key)) + "</span>",
            '<div data-credit-term="' + e(key) + '"><span data-credit-value>' + show(term.get("value")) + "</span>" + citations(record, term.get("source_ids", [])) + "</div>",
            show(term.get("note"))])
    body += '<details class="cp-terms"><summary>All instrument terms and source-per-term evidence (' + str(len(rows)) + ")</summary>"
    body += table(["Term", "Reviewed disclosure", "Qualification"], rows) + "</details>"
    pricing = record.get("pricing_observations", [])
    if pricing:
        price_rows = []
        for observation in pricing:
            bounds = [show(observation.get(key)) if observation.get(key) is not None else '<span class="cp-unknown">Not verified (null)</span>' for key in ("low", "high")]
            price_rows.append([
                '<span data-credit-price-kind="' + e(observation.get("kind", "")) + '">' + e(human(observation.get("kind", ""))) + "</span>",
                show(observation.get("as_of")), *bounds, show(observation.get("unit")),
                show(observation.get("description")) + citations(record, observation.get("source_ids", []), "Pricing evidence"),
            ])
        body += '<details class="cp-pricing"><summary>Pricing observations by kind (' + str(len(pricing)) + ")</summary><p class=\"cp-note\">These observations describe different economic quantities. A discount input is not a lender quote; price talk is not a contracted coupon or traded yield.</p>"
        body += table(["Pricing kind", "Observation date", "Low / point", "High / point", "Unit", "Definition & evidence"], price_rows) + "</details>"
    body += event_history(record) + cash_replay(record)
    review = record.get("review", {})
    body += '<details class="cp-review"><summary>Review coverage and unresolved evidence</summary><p>' + show(review.get("gap")) + "</p><ul>"
    for checked in review.get("checked", []):
        link = public_url(checked.get("url"))
        body += "<li>" + ('<a href="' + e(link) + '">Reviewed channel</a> · ' if link else "") + show(checked.get("finding")) + "</li>"
    body += "</ul></details><p>" + api_link(base, "instruments/" + identifier, "Instrument JSON", offline) + "</p></article>"
    return body


def issuer_section(records, ticker, base, offline):
    if not records:
        return ""
    anchor = ticker.lower() + "-credit-instruments" if offline else "credit-instruments"
    index = "#credit-pilot" if offline else base + "research/credit/"
    return ('<section class="cp-section" id="' + anchor + '"><h2>Instrument credit pilot</h2><p class="cp-note">A separate, dated financing evidence review. The equity call, historical financial models and their information cutoffs above are unchanged by this pilot.</p>'
        + '<p><a href="' + e(index) + '">Compare the three credit-pilot instruments</a></p>'
        + "".join(instrument(record, base, offline) for record in records) + "</section>")


def replay_view(replay, base, offline):
    if not replay:
        return ""
    body = '<section class="cp-section cp-replay" id="credit-replay"><h2>Replay demonstration</h2><p class="cp-note">This separate replay example does not add a draw or cash balance to any of the three instrument records above. Expand the dated inputs and before / after history to inspect cash classifications and deduplication.</p>'
    body += "<h3>" + show(replay.get("name")) + '</h3><p>' + show(replay.get("description")) + '</p><p class="cp-note">Scope '
    body += show(replay.get("instrument_id")) + " · " + show(replay.get("unit")) + "</p>"
    rows = []
    for step in replay.get("steps", []):
        rows.append([
            '<strong>' + show(step.get("label")) + '</strong><span class="cp-source-label">' + show(step.get("as_of")) + "</span><p>" + show(step.get("description")) + "</p>" + citations(replay, step.get("source_ids", []), "Step evidence"),
            money(step.get("committed_usd_m")), money(step.get("project_gross_cash_inflow_usd_m")),
            money(step.get("debt_added_usd_m")), money(step.get("parent_unrestricted_cash_added_usd_m")),
            money(step.get("net_project_cash_usd_m")),
        ])
    body += table(["Dated replay state", "Commitment", "Cumulative gross restricted-use posting", "Cumulative debt posting", "Parent unrestricted cash posting", "Net project cash"], rows)
    body += '<p class="cp-note">Rows are separate replay states and are not additive. An unchanged cumulative posting on rerun is not a new draw. A later statement opening already includes its earlier cash/debt events.</p>'
    body += '<p class="cp-note">Restricted-use refers to contractual purpose restrictions, not an asserted GAAP restricted-cash balance. Gross loan proceeds do not establish fees, net project cash or cash available to the parent.</p>'
    body += '<details><summary>Exact replay inputs and outputs</summary>' + raw(replay) + "</details>"
    return body + "<p>" + api_link(base, "replay", "Actual-source replay JSON", offline) + "</p></section>"


def index_view(research, base, offline=False):
    pilot = research.get("credit_pilot", {})
    records = pilot.get("instruments", [])
    body = '<section class="mast" id="credit-pilot"><p class="byline">NEOCLOUD WATCH / CREDIT PILOT</p><h1>Instrument credit comparison</h1><p>Three financing records, with legal scope, sourcing dates and distinct proposal, syndication, commitment, draw and seller-claim states. Pricing talk, cash coupons, accounting estimates and market yields remain distinct.</p>'
    body += '<p class="cp-note">Review date ' + show(pilot.get("review_date")) + "</p></section>"
    body += '<div class="cp-grid">'
    for record in records:
        body += '<section class="cp-card" data-credit-index="' + e(record["id"]) + '">' + status(record) + "<h3><a href=\"" + e(instrument_href(record, base, offline)) + '">' + e(record.get("name", record["id"])) + "</a></h3>"
        body += "<p>" + e(record.get("issuer", "")) + (" · private project comparable" if record["id"] == "lambda-compute-i" else "") + "</p>"
        body += stage_amounts(record) + '<p class="cp-note">USD millions · stages are not additive.</p></section>'
    body += "</div><nav class=\"cp-links\" aria-label=\"Credit pilot resources\">" + api_link(base, "instruments", "All instrument JSON", offline)
    body += ' <a href="' + e("#credit-replay") + '">Replay demonstration</a>'
    if not offline:
        body += '<a href="' + e(base + "research/") + '">Back to equity research</a>'
    body += "</nav>"
    return body + replay_view(research.get("credit_replay") or pilot.get("replay_example"), base, offline)


def private_view(record, base, offline=False):
    heading = "h2" if offline else "h1"
    return ('<section class="cp-section mast"><p class="byline">PRIVATE PROJECT COMPARABLE</p><' + heading + '>Lambda Compute I</' + heading + '><p>No public-equity issuer or share-price valuation is created for this private comparable. Its facility terms do not establish the pricing, guarantee or cash availability of another borrower.</p>'
        + instrument(record, base, offline) + '<p><a href="' + e("#credit-pilot" if offline else base + "research/credit/") + '">Back to the credit pilot</a></p></section>')


def render(research, folder, base, render_shell):
    pilot = research.get("credit_pilot", {})
    if not pilot.get("instruments"):
        return
    credit = folder / "credit"
    credit.mkdir(parents=True, exist_ok=True)
    (credit / "index.html").write_text(render_shell("Instrument credit pilot", index_view(research, base), base, False))
    for record in pilot["instruments"]:
        if record["id"] != "lambda-compute-i":
            continue
        page = credit / record["id"]
        page.mkdir(exist_ok=True)
        (page / "index.html").write_text(render_shell("Lambda Compute I credit comparable", private_view(record, base), base, False))
