"""Presentation-only CoreWeave evidence-to-decision bridge, shared with the API."""
from html import escape
from math import isfinite, isclose
from pathlib import Path
import json
import re
from urllib.parse import urlsplit

CSS = """
.cdb{margin:20px 0 32px;scroll-margin-top:16px}
.cdb-panel{background:#e4eee7;border:1px solid #b6cbbd;border-radius:5px;padding:20px}
.cdb-stamp{font-size:.8rem;color:var(--muted);margin:0 0 8px}
.cdb h1{font:500 2rem/1.15 Georgia,serif;margin:6px 0 15px}
.cdb-rating{font-size:1rem;margin:0 0 14px}
.cdb-change{font-size:.95rem;margin:0 0 12px;line-height:1.45}
.cdb-change-links{font-size:.8rem;margin:0 0 14px}
.cdb-source-links{font-size:.82rem;overflow-wrap:anywhere;margin-top:10px}
.cdb-effect{font-size:.9rem;color:var(--green);padding:9px 12px;background:#edf3e9}
.cdb-actions{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.cdb-actions>section{background:white;border:1px solid var(--line);border-radius:4px;padding:14px;min-width:0}
.cdb-actions h3{font-size:.8rem;color:var(--muted);margin:0 0 5px}
.cdb-actions strong{display:block;color:var(--green);font-size:1.1rem}
.cdb-actions p{font-size:.9rem;margin:7px 0 0}
.cdb-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;padding-top:15px}
.cdb-metrics small{display:block;font-size:.77rem;color:var(--muted)}
.cdb-metrics strong{font-size:1.3rem;display:block;font-variant-numeric:tabular-nums}
.cdb-metrics .cdb-return{font-size:.9rem;white-space:nowrap}
.cdb-prior{font-size:.84rem;margin:14px 0 0}
.cdb-panel details{font-size:.88rem;padding:9px 0 0;margin-top:10px}
.cdb-panel summary{font-size:.84rem}
.cdb-panel details p{margin:10px 0}
.cdb-nav{display:flex;gap:7px;flex-wrap:wrap;font-size:.85rem;margin:16px 0}
.cdb-nav a{padding:6px 9px;background:white;border:1px solid var(--line);border-radius:3px;text-decoration:none}
.cdb-section{margin:25px 0;scroll-margin-top:16px}
.cdb-section>h2{font:500 1.7rem/1.2 Georgia,serif}
.cdb-note{font-size:.86rem;color:var(--muted)}
.cdb-table{font-size:.88rem;min-width:650px}
.cdb-table th{font-size:.8rem;white-space:normal}
.cdb-table td{min-width:125px;overflow-wrap:anywhere}
.cdb-table .cdb-number{font-variant-numeric:tabular-nums}
.cdb-evidence-row{padding:18px;margin:15px 0;background:white;border:1px solid var(--line);border-radius:5px}
.cdb-evidence-row h3{font:500 1.4rem/1.25 Georgia,serif;margin:9px 0}
.cdb-row-top{display:flex;justify-content:space-between;gap:12px;align-items:start}
.cdb-status{font-size:.78rem;background:#edf1e8;border:1px solid var(--line);border-radius:3px;padding:3px 7px}
.cdb-row-meta{font-size:.8rem;color:var(--muted)}
.cdb-sources{font-size:.82rem;margin:10px 0}
.cdb-sources article{margin:10px 0;overflow-wrap:anywhere}
.cdb-sources p{margin:5px 0}
.cdb-sources blockquote{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2e9;border-left:3px solid #8aa58b;padding:12px;margin:12px 0}
.cdb-source-meta{color:var(--muted);font-size:.78rem}
.cdb-trigger-list{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:0;list-style:none}
.cdb-trigger-list>li{background:white;border:1px solid var(--line);border-radius:4px;padding:16px;min-width:0}
.cdb-trigger-list h3{font-size:1rem;margin:8px 0}
.cdb-trigger-list p{font-size:.9rem}
.cdb-data{font-size:.86rem;overflow-wrap:anywhere}
.cdb-data dl{border:1px solid var(--line);background:white;padding:12px}
.cdb-data dd{overflow-wrap:anywhere}
.cdb .scroll:focus-visible{outline:3px solid #ec9c2f;outline-offset:3px}
.cdb-prior-boundary{font-size:.9rem;border-top:2px solid #879b8c;padding-top:15px;color:var(--muted)}
.cdb-comparison{margin:24px 0;padding:18px;border:1px solid var(--line);border-radius:5px;background:white}
.cdb-comparison h2{font:500 1.6rem/1.2 Georgia,serif;margin:0 0 10px}
.cdb-comparison-grid{display:grid;grid-template-columns:1fr 1fr;gap:15px;align-items:start}
.cdb-comparison-card{min-width:0;padding:15px;background:#f0f4ec;border:1px solid var(--line);border-radius:4px}
.cdb-comparison-card h3{font-size:.9rem;margin:0 0 8px}
.cdb-comparison-card strong{display:block;font-size:1.35rem;font-variant-numeric:tabular-nums}
.cdb-comparison-card p{margin:7px 0;font-size:.86rem}
.cdb-comparison-card label{display:block;font-size:.82rem;margin-top:9px}
.cdb-comparison-card input{display:block;box-sizing:border-box;min-width:0;width:100%;padding:9px;margin-top:4px;font:inherit;color:var(--ink);background:white;border:1px solid #adc1ad;border-radius:3px}
.cdb-comparison-card input[aria-invalid=true]{border-color:#a54435}
.cdb-comparison-buttons{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.cdb-comparison button{font:inherit;font-size:.84rem;padding:8px 10px;border:1px solid #adc1ad;border-radius:3px;background:white;color:var(--green);cursor:pointer}
.cdb-comparison input:focus-visible,.cdb-comparison button:focus-visible,.cdb-comparison pre:focus-visible{outline:3px solid #ec9c2f;outline-offset:3px}
.cdb-comparison-result{padding:13px;margin-top:14px;border-left:3px solid #6b9272;background:#edf3e9;font-size:.92rem}
.cdb-comparison-error{color:#923629;font-size:.86rem}
.cdb-comparison-json{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.78rem;padding:12px;background:#f0f3ed;max-height:420px;overflow-y:auto}
.cdb-comparison [hidden]{display:none!important}
@media(max-width:700px){.cdb-comparison{padding:13px}.cdb-comparison-grid{gap:9px}.cdb-comparison-card{padding:10px}.cdb-comparison-card h3{font-size:.83rem}.cdb-comparison-card strong{font-size:1.19rem}}
@media(max-width:380px){.cdb-comparison-grid{grid-template-columns:1fr}}
@media(max-width:700px){
 .pane-underwriting>.cdb,.pane-underwriting>.cdb-prior-boundary{order:1}
 .cdb{margin:8px 0 18px}
 .cdb-panel{padding:13px}
 .cdb h1{font-size:1.45rem;margin:5px 0 10px}
 .cdb-rating{font-size:.88rem;margin-bottom:10px}
 .cdb-actions{gap:9px}
 .cdb-actions>section{padding:10px}
 .cdb-actions strong{font-size:.95rem}
 .cdb-actions p{font-size:.82rem;line-height:1.4}
 .cdb-metrics{grid-template-columns:1fr 1fr;gap:9px 14px;padding-top:11px}
 .cdb-metrics strong{font-size:1.16rem}
 .cdb-stamp{font-size:.73rem}
 .cdb-trigger-list{grid-template-columns:1fr}
 .cdb-evidence-row{padding:13px}
 .cdb-prior{font-size:.78rem}
}
"""

FUNDING_ROWS = (
    ("funding_gap", "Net hypothetical equity funding gap", "money"),
    ("gross_equity", "Gross hypothetical equity proceeds", "money"),
    ("issuance_fees", "Modeled equity issuance fees", "money"),
    ("new_debt", "Modeled new borrowing", "money"),
    ("scheduled_principal_repayment", "Modeled scheduled principal repayments", "money"),
    ("modeled_new_facility_amortization", "Assumed new-facility amortization", "money"),
    ("total_principal_repayment", "Total modeled principal repayments", "money"),
    ("cash_interest", "Modeled cash interest", "money"),
    ("new_shares", "New financing shares", "shares"),
    ("post_financing_shares", "Post-financing share count", "shares"),
    ("dilution_pct", "Total existing-holder dilution", "percent"),
    ("financing_dilution_pct", "Financing dilution", "percent"),
    ("target_debt", "Target-date debt", "money"),
    ("target_cash", "Target-date cash", "money"),
    ("value_per_share", "Modeled value per share", "price"),
    ("return_pct", "Modeled return from reference", "percent"),
)
MOVEMENTS = (
    ("actual_incremental_unrestricted_cash_usd_m", "Actual incremental unrestricted cash", "money"),
    ("actual_incremental_restricted_cash_usd_m", "Actual incremental restricted cash", "money"),
    ("actual_incremental_debt_usd_m", "Actual incremental debt", "money"),
    ("modeled_new_debt_delta_usd_m", "Modeled new borrowing change", "money"),
    ("modeled_equity_delta_usd_m", "Modeled equity funding change", "money"),
    ("modeled_new_shares_delta_m", "Modeled new financing shares change", "shares"),
    ("modeled_dilution_delta_pct", "Modeled dilution change (percentage points)", "points"),
    ("modeled_value_per_share_delta", "Modeled value-per-share change", "price"),
)


def e(value):
    return escape(str(value), quote=True)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)


def show(value):
    return '<span class="muted">Not established</span>' if value is None or value == "" else e(value)


def formatted(value, kind):
    if not number(value):
        return show(None)
    if kind == "shares":
        return f"{value:,.2f}".rstrip("0").rstrip(".") + "M"
    if kind == "percent":
        return f"{value:,.2f}%"
    if kind == "points":
        return "0 pp" if value == 0 else f"{value:+,.2f} pp"
    if kind == "price":
        return ("−$" if value < 0 else "$") + f"{abs(value):,.2f}"
    return ("−$" if value < 0 else "$") + f"{abs(value):,.2f}".rstrip("0").rstrip(".") + "M"


def first_statement(value):
    return e(re.split(r"(?<=[.!?])\s+(?=[A-Z])", str(value), maxsplit=1)[0]) if value else show(None)


def raw(value):
    if isinstance(value, dict):
        return '<dl class="cdb-data">' + "".join("<dt>" + e(key.replace("_", " ")) + "</dt><dd>" + raw(item) + "</dd>" for key, item in value.items()) + "</dl>"
    if isinstance(value, list):
        return "<ul>" + "".join("<li>" + raw(item) + "</li>" for item in value) + "</ul>"
    return show(value)


def safe_url(value):
    try:
        parsed = urlsplit(str(value))
        return str(value) if parsed.scheme == "https" and parsed.netloc and not parsed.username else None
    except ValueError:
        return None


def citations(registry, identifiers, heading="Evidence and source locators"):
    if not identifiers:
        return '<p class="cdb-note">No separate source reference supplied.</p>'
    visible = []
    body = '<details class="cdb-sources"><summary>' + e(heading) + "</summary>"
    for identifier in dict.fromkeys(identifiers):
        source = registry.get(identifier, {})
        link = safe_url(source.get("url"))
        title = e(source.get("title", identifier))
        if link:
            title = '<a href="' + e(link) + '">' + title + "</a>"
            visible.append(title + ' <span class="cdb-source-meta">(' + e(source.get("published") or source.get("publication_date") or "date not established") + ")</span>")
        body += '<article data-decision-source="' + e(identifier) + '">' + title
        body += '<p class="cdb-source-meta">Published ' + show(source.get("published") or source.get("publication_date")) + "</p>"
        body += "<p><strong>Locator</strong> · " + show(source.get("locator") or source.get("section")) + "</p>"
        if source.get("excerpt"):
            body += "<blockquote>" + e(source["excerpt"]) + "</blockquote>"
        if source.get("note"):
            body += "<p>" + e(source["note"]) + "</p>"
        body += "</article>"
    return '<div class="cdb-source-links">' + "<br>".join(visible) + "</div>" + body + "</details>"


def table(headers, rows, attributes=""):
    return '<div class="scroll" tabindex="0" role="region" aria-label="Scrollable decision-bridge data"><table class="cdb-table" ' + attributes + '><thead><tr>' + "".join('<th scope="col">' + e(header) + "</th>" for header in headers) + "</tr></thead><tbody>" + "".join(
        "<tr " + attrs + ">" + "".join("<td>" + cell + "</td>" for cell in cells) + "</tr>" for attrs, cells in rows
    ) + "</tbody></table></div>"


def opening(data):
    holder, new_money, call = data.get("holder", {}), data.get("new_money", {}), data.get("call", {})
    reference, prior = data.get("reference", {}), data.get("prior_call", {})
    after = data.get("funding", {}).get("after_evidenced_events") or {}
    gap = after.get("funding_gap")
    compact_gap = ("$" + f"{gap / 1000:,.2f}B") if number(gap) and abs(gap) >= 1000 else formatted(gap, "money")
    body = '<div class="cdb-panel" data-decision-opening><p class="cdb-stamp">Evidence reviewed ' + show(data.get("review_date")) + " · financial-model cutoff " + show(data.get("cutoff")) + " · target " + show(data.get("target_date")) + "</p>"
    body += '<h1>Investment decision</h1>'
    body += '<p class="cdb-change" data-decision-change>' + show(data.get("change_summary") or call.get("summary")) + "</p>"
    body += '<p class="cdb-change-links">Trace the evidence: ' + " · ".join(
        '<a href="#crwv-decision-instrument-' + e(item.get("id", "")) + '">' + e(item.get("name", item.get("id", "Instrument"))) + "</a>" for item in data.get("instruments", [])
    ) + "</p>"
    body += '<div class="cdb-actions">'
    for key, title, action in (("holder", "Existing holder", holder), ("new-money", "New money", new_money)):
        body += '<section data-decision-action="' + key + '"><h3>' + show(action.get("label") or title) + "</h3><strong>" + show(action.get("assessment")) + "</strong></section>"
    body += '</div><div class="cdb-metrics"><div><small>Model reference date</small><strong>' + show(reference.get("as_of")) + '</strong><small>'
    body += '<a href="#crwv-price-comparison">Compare another price</a>' if data.get("price_comparison") else "Original reference context retained below"
    body += '</small></div>'
    body += "<div><small>After-evidence modeled value</small><strong>" + formatted(after.get("value_per_share"), "price") + ' <span class="cdb-return">' + formatted(after.get("return_pct"), "percent") + "</span></strong></div>"
    body += "<div><small>Modeled net equity gap</small><strong>" + compact_gap + "</strong></div><div><small>Total modeled dilution</small><strong>" + formatted(after.get("dilution_pct"), "percent") + "</strong></div></div>"
    body += '<p class="cdb-prior" data-decision-prior>Prior call · ' + show(prior.get("as_of")) + ": " + show(prior.get("rating")) + "</p>"
    body += '<details><summary>Decision rationale, strongest objection and prior snapshot</summary>'
    body += '<p data-decision-current-rating><strong>' + show(call.get("rating")) + "</strong></p><p>" + show(call.get("summary")) + "</p>"
    for title, key in (("Most important fact", "driver"), ("Strongest objection", "strongest_objection"), ("Reassess if", "falsifier"), ("Valuation hurdle", "rating_hurdle")):
        if call.get(key):
            body += "<h3>" + title + "</h3><p>" + e(call[key]) + "</p>"
    for title, action in (("Existing-holder rationale", holder), ("New-money rationale", new_money)):
        body += "<h3>" + title + "</h3><p>" + show(action.get("rationale")) + "</p><p>" + show(action.get("assessment")) + "</p>"
    body += "<h3>Preserved prior call</h3>" + raw(prior) + "</details>"
    body += '<p class="cdb-note">Modeled values remain conditional scenarios. Actual financing evidence and changes to model assumptions are separated below.</p></div>'
    return body


def evidence_bridge(data):
    body = '<section class="cdb-section" id="crwv-decision-evidence"><h2>Financing evidence → model change</h2><p class="cdb-note">Each row identifies its own financing scope. A proposal, commitment, rating or observation already in the opening does not become additional cash. Amounts and movements are USD millions; shares are millions.</p>'
    for instrument in data.get("instruments", []):
        body += '<article class="cdb-evidence-row" id="crwv-decision-instrument-' + e(instrument.get("id", "")) + '" data-decision-instrument="' + e(instrument.get("id", "")) + '"><div class="cdb-row-top"><span class="cdb-status" data-decision-status="' + e(instrument.get("status", "")) + '">' + e(str(instrument.get("status", "Not established")).replace("_", " ")) + '</span><span class="cdb-row-meta">' + show(instrument.get("period")) + "</span></div>"
        body += "<h3>" + show(instrument.get("name")) + '</h3><p class="cdb-row-meta">Observed amount: ' + formatted(instrument.get("amount_usd_m"), "money") + " · " + show(instrument.get("amount_basis")) + "</p>"
        body += "<p>" + show(instrument.get("rationale")) + "</p>"
        movements = instrument.get("movements", {})
        known_zero = all(number(movements.get(key)) and movements[key] == 0 for key, _, _ in MOVEMENTS)
        effect = "No incremental cash or debt posted; modeled financing, dilution and value remain unchanged." if known_zero else (
            "Incremental unrestricted cash: " + formatted(movements.get("actual_incremental_unrestricted_cash_usd_m"), "money")
            + " · incremental debt: " + formatted(movements.get("actual_incremental_debt_usd_m"), "money")
            + " · modeled value / share change: " + formatted(movements.get("modeled_value_per_share_delta"), "price"))
        body += '<p class="cdb-effect" data-decision-effect>' + effect + "</p>"
        body += '<details class="cdb-movements"><summary>Cash, debt and per-share reconciliation</summary>' + table(["Actual evidence / model effect", "Incremental change"], [
            ('data-decision-movement="' + key + '"', [e(label), formatted(movements.get(key), kind)]) for key, label, kind in MOVEMENTS
        ]) + "</details>"
        body += citations(instrument.get("source_register", {}), instrument.get("source_ids", [])) + "</article>"
    return body + "</section>"


def before_after(data):
    funding = data.get("funding", {})
    before, after, delta = funding.get("base") or {}, funding.get("after_evidenced_events") or {}, funding.get("delta") or {}
    body = '<section class="cdb-section" id="crwv-decision-funding"><h2>Before and after evidenced financing</h2><p class="cdb-note">Opening balances at ' + show(funding.get("as_of")) + ". Net funding need, gross issuance and the share denominator are different quantities. Monetary totals are USD millions; prices are USD/share.</p>"
    rows = [
        ('data-decision-funding="' + key + '"', [e(label), '<span class="cdb-before">' + formatted(before.get(key), kind) + "</span>",
          '<span class="cdb-after">' + formatted(after.get(key), kind) + "</span>", '<span class="cdb-delta">' + formatted(delta.get(key), "points" if kind == "percent" else kind) + "</span>"])
        for key, label, kind in FUNDING_ROWS
    ]
    core_keys = ("funding_gap", "new_debt", "new_shares", "dilution_pct", "value_per_share", "return_pct")
    body += table(["Base-case measure", "Before", "After evidenced events", "Change"], [row for row, (key, _, _) in zip(rows, FUNDING_ROWS) if key in core_keys])
    body += '<details class="cdb-funding-extra"><summary>Full financing, fees, shares and target cash/debt comparison</summary>'
    body += table(["Base-case measure", "Before", "After evidenced events", "Change"], [row for row, (key, _, _) in zip(rows, FUNDING_ROWS) if key not in core_keys]) + "</details>"
    if funding.get("sources_and_uses"):
        body += "<details><summary>Reconciled cash sources and uses; prepayments counted once</summary>" + raw(funding["sources_and_uses"]) + "</details>"
    body += "<details><summary>Cash-period inputs retained in the funding bridge</summary>" + raw(funding.get("periods", [])) + "</details>"
    body += "<details><summary>Issuance terms, valuation basis and dated capacity comparison</summary>" + raw({key: funding.get(key) for key in (
        "issue_price_after_discount", "issuance_discount", "issuance_fee_rate", "additional_award_shares_m", "equity_capacity", "valuation", "annual_operating"
    )}) + "</details>"
    return body + "</section>"


def trigger_view(data):
    body = '<section class="cdb-section" id="crwv-decision-triggers"><h2>Observable decision triggers</h2><ul class="cdb-trigger-list">'
    for trigger in data.get("triggers", []):
        body += '<li data-decision-trigger="' + e(trigger.get("id", "")) + '"><span class="cdb-status">' + show(trigger.get("status")) + "</span><h3>" + show(trigger.get("label")) + "</h3>"
        body += "<p><strong>Threshold:</strong> " + show(trigger.get("threshold")) + "</p><p>" + show(trigger.get("rationale")) + "</p>"
        body += citations(data.get("sources", {}), trigger.get("source_ids", []), "Trigger evidence") + "</li>"
    return body + "</ul></section>"


def sensitivity_view(data):
    sensitivity = data.get("sensitivity", {})
    body = '<section class="cdb-section" id="crwv-decision-sensitivity"><h2>Decision sensitivity</h2><p class="cdb-note">These are model sensitivities, not changes established by a financing headline.</p>'
    x, y, cells = sensitivity.get("x", {}), sensitivity.get("y", {}), sensitivity.get("cells", [])
    if cells:
        body += table([str(y.get("field", "y")) + " / " + str(x.get("field", "x")), *[str(v) for v in x.get("values", [])]], [
            ("", [e(y_value), *[
                formatted(next((cell for cell in cells if cell["x"] == x_value and cell["y"] == y_value), {}).get("value_per_share"), "price")
                for x_value in x.get("values", [])
            ]]) for y_value in y.get("values", [])
        ])
    body += "<details><summary>Exact sensitivity assumptions and outputs</summary>" + raw(sensitivity) + "</details>"
    return body + "</section>"


def comparison_script():
    """Read from the existing wheel-packaged static directory."""
    return (Path(__file__).parent / "static" / "coreweave-price-comparison.js").read_text()


def price_comparison(data, original_reference=None):
    config = data.get("price_comparison")
    if not config:
        return ""
    original = config.get("original") or {}
    reference = original_reference or {}
    prior_value = data.get("prior_call", {}).get("target_12m")
    price = reference.get("price")
    display_original = (
        number(price) and price > 0
        and reference.get("as_of") == original.get("date")
        and reference.get("source_url") == original.get("source_url")
        and number(prior_value) and number(original.get("return_pct"))
        and isclose(100 * (prior_value / price - 1), original["return_pct"], rel_tol=1e-9, abs_tol=1e-8)
    )
    human_price = ('<strong data-original-reference-price>' + formatted(price, "price") + "</strong>") if display_original else '<p class="cdb-note">Original close is not displayed: attribution or archived-return match could not be established.</p>'
    archived_return = original.get("return_pct")
    signed_return = ("+" if number(archived_return) and archived_return >= 0 else "") + formatted(archived_return, "percent")
    source = safe_url(original.get("source_url"))
    body = '<section class="cdb-comparison" id="crwv-price-comparison" data-price-comparison><h2>Compare independently dated prices</h2>'
    body += '<p class="cdb-note">Keep the original dated call beside a later reader-entered observation. Entries stay in this browser.</p>'
    body += '<div class="cdb-comparison-grid"><section class="cdb-comparison-card"><h3>Original published reference</h3><p><time data-original-reference-date datetime="' + e(original.get("date", "")) + '">' + show(original.get("date")) + "</time></p>"
    body += human_price + '<p>Published modeled return <strong data-original-reference-return>' + signed_return + "</strong></p>"
    if source:
        body += '<p><a data-original-reference-source href="' + e(source) + '">Dated reference source</a></p>'
    body += '<p class="cdb-note">The original quote is attributed display context. It is not copied into the comparison JSON.</p></section>'
    body += '<form class="cdb-comparison-card" data-price-comparison-form novalidate><h3>Later reader-entered observation</h3>'
    body += '<div class="cdb-comparison-result" id="cdb-comparison-result" role="status" aria-live="polite">Enter both date and price.</div>'
    body += '<label for="cdb-comparison-date">Observation date<input id="cdb-comparison-date" type="date" required aria-describedby="cdb-comparison-help"></label>'
    body += '<label for="cdb-comparison-price">Observed price (USD per share)<input id="cdb-comparison-price" type="text" inputmode="decimal" required autocomplete="off" aria-describedby="cdb-comparison-help"></label>'
    body += '<p class="cdb-note" id="cdb-comparison-help">Use a later date, up to today (UTC), and a positive price in USD per share. This need not be a market close.</p>'
    body += '<div class="cdb-comparison-buttons"><button type="submit">Compare price</button><button type="button" data-comparison-reset>Clear</button></div>'
    body += '<p class="cdb-comparison-error" id="cdb-comparison-error" role="alert" hidden></p>'
    body += '</form></div>'
    body += '<p class="cdb-note">Fixed modeled value: <span data-comparison-base>' + formatted(config.get("base_value_usd"), "price") + "</span> · target " + show(config.get("target_date")) + ".</p>"
    body += '<p class="cdb-note">Price hurdle: ' + formatted(config.get("hurdle_pct"), "percent") + ". Highest qualifying whole-cent price: <strong data-comparison-cent-threshold>" + formatted(config.get("max_whole_cent_price_usd"), "price") + "</strong> (inclusive). The calculation uses the full-precision threshold. Meeting the price test alone does not satisfy the financing and replacement-economics requirements.</p>"
    encoded = json.dumps(config, ensure_ascii=False, allow_nan=False, indent=2)
    body += '<details data-comparison-json-details><summary>Local comparison JSON and calculation basis</summary><p class="cdb-note">Same comparison schema as the public decision bridge. The original price remains null; only your later entry is filled locally.</p>'
    body += '<pre class="cdb-comparison-json" id="cdb-comparison-json" tabindex="0" aria-label="Local price comparison JSON">' + e(encoded) + "</pre></details>"
    body += '<noscript><p class="cdb-note">Enable JavaScript for the local price comparison. The original dated report remains readable.</p></noscript></section>'
    return body


def render(data, base="/", offline=False, original_reference=None):
    if not data:
        return ""
    body = '<section class="cdb" id="crwv-decision-bridge" data-decision-bridge="CRWV">' + opening(data)
    body += price_comparison(data, original_reference)
    body += '<nav class="cdb-nav" aria-label="Evidence-to-decision sections"><a href="#crwv-decision-evidence">Financing evidence</a><a href="#crwv-decision-funding">Before / after model</a><a href="#crwv-decision-triggers">Decision triggers</a><a href="#crwv-decision-sensitivity">Sensitivity</a><a href="' + e("#" if offline else base + "research/") + '">Research overview</a></nav>'
    body += evidence_bridge(data) + before_after(data) + trigger_view(data) + sensitivity_view(data)
    body += '<details class="cdb-data"><summary>Limitations and remaining evidence gaps</summary>' + raw(data.get("limitations", [])) + "</details>"
    endpoint = ("/" if offline else base) + "api/v1/companies/CRWV/decision-bridge.json"
    body += '<p class="cdb-note">' + ("Hosted JSON: <code>" + e(endpoint) + "</code>" if offline else '<a data-decision-json href="' + e(endpoint) + '">Decision bridge JSON</a>') + "</p>"
    body += "</section>"
    if data.get("price_comparison"):
        body += "<script>" + comparison_script() + "</script>" if offline else '<script src="' + e(base + "research/coreweave-price-comparison.js") + '" defer></script>'
    return body
