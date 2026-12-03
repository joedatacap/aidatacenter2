# NCW research API v1

Build the normal Watch site with `PYTHONPATH=. python scripts/build_neocloud_watch.py`. At the site root, open `research/` for Justin's investment brief or `api/v1/` for the browsable endpoint catalog. A standalone offline edition is generated at `work/NCW-Equity-Research.html`. Build inputs are reviewed JSON records, and the public site requires no database credentials or running Python service.

## HTTP resources

Use GET on the canonical paths. JSON MIME type is determined by the .json extension. The static Cloudflare redirects manifest additionally maps the extensionless forms. A plain static file server supports the .json paths. The JSON envelope contains schema_version, edition and data. Company symbols are uppercase. Unknown canonical resources return the host’s file-not-found response.

| Resource | Contents |
|---|---|
| /api/v1/index.json | Discover all resources |
| /api/v1/overview.json and /api/v1/companies.json | Dates, cohort, benchmark identities, coverage and ticker index |
| /api/v1/companies/NBIS.json | Complete company package and source registers |
| /api/v1/companies/NBIS/{financials,financing,contracts,valuation,events,audit}.json | Separate company collections; substitute any covered ticker and one section |
| /api/v1/market/history.json | Approved downloadable bars, identity and benchmark audits; empty when rights or data are missing |
| /api/v1/justin/research.json | Nine investment reports with separate tactical editions, sources, caveats and conflicts |
| /api/v1/justin/history.json | Immutable edition hashes, timestamps, original call, price objective and release status |
| /api/v1/justin/scorecard.json | Versioned, forward-only comparisons and pending reasons |
| /api/v1/events.json | Monitored disclosures, channel health, changes and review status |
| /api/v1/snapshot.json and /api/v1/snapshot.md | Consolidated machine-readable and human-readable snapshots |

## Reproduce comparisons

Issuer-reported actuals retain original periods, currency, units, attribution and source IDs. The financials resource distinguishes reported actuals, management guidance, external consensus status and Justin's independent models. Model outputs are USD millions per fiscal year. Contract bridges may only cover part of the business. A missing consolidated number is null. Model input changes require recalculation and passing arithmetic tests before release.

Common equity uses the reviewed reference close and the most recent reconciled common count. Same-date common plus nominal-exercise warrants is disclosed separately where available. A fully diluted count is withheld without a current bridge. Indicative EV uses available claim balances, retaining consolidated nonrecourse debt within consolidated EBIT/EBITDA scope. It uses book preferred/minority balances where measurable. Reported finance leases are added once. A missing claim blocks the complete bridge. The partial bridge explicitly omits minority/preferred claims. Check each issuer's note for cash restrictions, accounting differences and post-quarter financing. Forward multiples compare the dated bridge against modeled financials. P/E requires positive earnings attributable to common; EV/EBITDA requires a positive, comparable denominator. Signed FCF yield can be negative.

Source IDs resolve locally in sources, watch_sources or the audit source register. Dates describe distinct events including period end, publication, last verification and edition. Third-party editorial references do not grant permission to redistribute historical price series. No consensus license or paid price service was purchased. Public exports are built from reviewed repository inputs. The separate infrastructure database and private user journals are outside this projection.

## Versioning

Investment drafts, publications and subsequent outcomes are distinct. Official public release notices attach to an exact immutable hash. Edited calls produce new records. Use scorecard status and matched dates before quoting any performance. The event monitor queues review candidates; subsequent model changes need supporting public evidence and a new edition.

## November 27 underwriting edition

The overview and the existing NBIS and CRWV investment routes use the current financing scenarios. The additive endpoints `/api/v1/companies/NBIS/underwriting.json` and `/api/v1/companies/CRWV/underwriting.json` expose dated sources, assumptions, cash rolls, period cash flows, share issuance, scenario values, reverse valuation and sensitivity results. Monetary inputs are in USD millions, share counts in millions and targets in USD per share. The attributed reference close is visible in the HTML report. The downloadable reference-price field remains null under the existing market-data policy.

The current call in `justin/research.json` uses the base scenario's per-share value and return. A target here is conditional on the stated funding mix. In each company package, `prior_report` and `financials.model_as_of` identify the earlier report and forecasts. The rolling bridge through the November 27, 2027 target and the full FY2027 figures cover different periods. The review preserves both. The seven other investment reports and the shorter-horizon tactical calls retain their original dates.

`/api/v1/justin/call-audit.json` contains the nine original calls, their source checks and the three ranked follow-ups. Versioned calls are recorded as previews by the existing history command. Recording a version does not register a public release or start a return measurement. See the [call audit](CALL_AUDIT_2026_11_27.md).

## Instrument credit pilot, December 1 review

`/research/credit/` compares the three instruments and opens their term evidence. CoreWeave and Axe show their records on their existing issuer reports. Lambda has a private-company comparable page at `/research/credit/lambda-compute-i/`.

| Resource under `/api/v1/` | Use |
|---|---|
| `credit/instruments.json` | All three dated records and their separate funding stages |
| `credit/instruments/{id}.json` | One instrument, sourced terms and pricing, dated event history and scoped bridge postings |
| `credit/replay.json` | The DDTL 5.5 signing, documented draw, repeated observation and September statement replay |
| `companies/{ticker}/financing.json` | The existing financing inventory plus `credit_instrument_ids` on CRWV and AGPU |

Each credit resource uses the existing JSON envelope. Each instrument has its own review date. The catalog takes the most recent date. The earlier equity edition and underwriting scenarios keep theirs. The issuer package embeds the same record as the individual instrument JSON. Instrument IDs are `crwv-dalton`, `lambda-compute-i` and `agpu-georgia`. The ancillary replay reuses the existing `RATE-CRWV-DDTL55` facility reference.

`projection.proposed_usd_m`, `marketed_usd_m`, `committed_usd_m`, `drawn_usd_m` and `seller_claim_usd_m` are distinct stages in USD millions. Null means the amount has not been established for that stage. Terms and pricing observations reference local `sources` by ID. Updating a record requires a dated observation, its supporting publication and the specific passage or section. Retain the prior observation when new evidence appears.

Bridge results distinguish posted movements from balance levels. The replay uses separate IDs for the observation and its underlying economic event. Applying the same draw to the previous replay result preserves the first posting. A reported principal balance already includes earlier events. For a project draw before fees, the gross proceeds and principal can be known while remaining cash and the net proceeds stay unknown.

Reproduce with `PYTHONPATH=. python scripts/build_neocloud_watch.py` and `python -m pytest -q tests/test_credit_pilot.py tests/test_credit_api.py`. Run the browser checks with `npx playwright test --config playwright.watch.config.cjs credit-pilot` after building.

## CoreWeave decision review

The CoreWeave issuer page and `/api/v1/companies/CRWV/decision-bridge.json` trace two financing disclosures to the published investment call. The company package contains the same object under `decision_bridge`. Its edition dates the evidence review. The published call, reference session, model opening and target date retain their original dates.

For a refresh, check the latest Dalton instrument and replay DDTL 5.5 against the opening balance before rerunning the dated underwriting case. Separate cash at the project from cash available to the parent. A change to launch terms can be reported before it qualifies as a source of funds. If a future disclosure supports a new bridge input, reconcile the affected quarter and uses of proceeds, then compare modeled financing shares, dilution and value with the archived call.

The CoreWeave decision resource includes `price_comparison`. Its `original` return and session date come from the archived call. The attributed original close is display-only. The public JSON leaves the reader’s comparison date, price, return and price-hurdle result null. Entering a later dated USD price fills the same fields in the browser’s local JSON view.

The return is the potential gain to the fixed model target, calculated as `100 * (base_value_usd / price_usd - 1)`. The threshold divides the full-precision base value by `1 + hurdle_pct / 100`. The maximum qualifying whole-cent price rounds **down**. A price-only comparison leaves the financing assumptions and holder/new-money call intact. The target and thresholds are withheld when underwriting is pending.
