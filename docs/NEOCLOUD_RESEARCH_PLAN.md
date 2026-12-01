# Neocloud Watch release ledger

Updated December 1, 2026. This is the current plan for product versions, lane ownership and handoffs. Use [#30](https://github.com/joedatacap/aidatacenter2/issues/30) for dated evidence and release receipts. Product versions describe what readers can do. Each production receipt also records the Sites deployment number, source SHA and verified URL.

## Accelerated release train

Target dates are in Singapore time. A **candidate** is a reviewable PR or preview. **Live** requires a verified production release. Dates are targets and the team can ship a smaller verified increment earlier.

| Version | Status | Target | What a reader gets | Release check |
|---|---|---|---|---|
| **v18** | Live since Nov 28 | [Research site](https://neocloud-watch.gpuchips.chatgpt.site/research/) | Dated NBIS/CRWV decisions, funding scenarios, APLD project cash and an 11-issuer credit study. | [Version 18 receipt and checks](https://github.com/joedatacap/aidatacenter2/issues/30). |
| **v18.1** | [Justin reviewed](https://github.com/joedatacap/aidatacenter2/issues/32#issuecomment-7268427359). [PR #35 needs revisions](https://github.com/joedatacap/aidatacenter2/pull/35) | Dec 1 candidate, Dec 2 release review | Dated economic shares, Georgia cash hurdle, seller balloon and the evidence needed to issue a per-share value. | Tie each number to a dated source or explicit scenario. Justin challenges the decision. PM verifies the report and JSON agree. [#32](https://github.com/joedatacap/aidatacenter2/issues/32) |
| **v18.2** | [Credit pilot in draft PR #37](https://github.com/joedatacap/aidatacenter2/pull/37). SHAZ is next for Justin | Dec 3 candidate, Dec 4 release review | SharonAI commitments versus actual draws and billing. Instrument-level pilot for Dalton, Lambda and Georgia. | Separate market talk, signed commitments and actual cash. If one workstream is ready first, release and date it independently. [#33](https://github.com/joedatacap/aidatacenter2/issues/33) |
| **v19** | Scoped; build in increments | Dec 4 integrated preview, Dec 7 launch review | From one issuer page, follow a disclosure to its impact on financing, dilution, per-share value and Justin's holder/new-money decision. | Nine dated equity statuses, three end-to-end examples (GPU operator, landlord and emerging operator), replayable prior calls, and one case with value withheld. Verify desktop, mobile and public JSON. [#31](https://github.com/joedatacap/aidatacenter2/issues/31) |
| **v20** | Proposed scope | Dec 11 candidate, Dec 14 launch review | Across the cohort, see who changed, why, what is stale and which catalyst to watch next. Compare prospective calls on matched dates where price rights allow. | Nine named equities with prior/current evidence, a reviewed change queue and scorecard; one rerun that changes a decision and one that leaves it intact. [#34](https://github.com/joedatacap/aidatacenter2/issues/34) |

**Homepage release, November 30.** The [peer fundamentals scatterplot](NEOCLOUD_WATCH_RELEASE.md#november-30-production-receipt) shipped in Sites deployment 19. The [price-return and backlog update](NEOCLOUD_WATCH_RELEASE.md#historical-price-returns-and-reported-backlog) shipped in deployment 20 with a dated 1M versus 1W default. The product v19 milestone above tracks the issuer decision workflow.

## Lane ownership

| Lane | Owns | Current assignment | Returns |
|---|---|---|---|
| **Here: product management and release review** | Set scope, maintain this ledger, resolve overlap and verify user-facing results. | Verify the credit pilot against current main. Incorporate Justin’s four requests into #35, retain the conflict disclosure and compare the rendered report with the public JSON. | Decision and rationale, tested PR/preview, unresolved gaps, public URL and release receipt when deployed. |
| **Justin: independent research analyst** | Audit primary filings, challenge the material assumption, decide the holder and new-money implications and identify what changes the call. | AGPU review delivered in #32. Trace SharonAI capex commitments through draws, cash paid and customer billing. Cover Dalton when evidence establishes a change. Use only public evidence for issuer analysis and retain the AGPU conflict disclosure. | One dated review in #32 or #30: sourced facts, strongest counterargument, supported conclusion, two triggers and what stays unknown. |
| **Codex: engineering** | Implement a narrow ticket in the existing codebase, expose the same evidence in the report and API, run tests and produce a preview. | Bring #37 up to current main, resolve conflicts and rerun the instrument replay and issuer-page/JSON checks. PM owns the AGPU editorial candidate. | Branch, PR, tests, preview, reproduction steps and a short before/after example for PM and Justin. |

**Cadence.** Work in parallel from day one. Use one reviewable increment per lane every 24–48 hours during the sprint. Post a dated update to the owning issue when evidence, a blocker or a PR changes. PM records what shipped and the next decision at each release review. New filings can trigger an earlier review. A missing filing stays missing at the target date.

## Copy-ready handoffs

**Justin**

> Review SharonAI using public filings. Reconcile each material capex commitment to signed financing, actual cash drawn, cash spent, acceptance and customer billing. Give dates and sources, the cash still needed and two disclosures that would change your call. Preserve unknown amounts. Return one dated review for issue #30.

**Codex**

> Bring draft PR #37 in joedatacap/aidatacenter2 up to current main. Verify the latest Dalton disclosures, the Lambda commitment and the Georgia seller claim. Confirm the filed $1.2B DDTL 5.5 draw enters the bridge exactly once on replay. Rerun CI and check that the preview and JSON agree. Keep the instrument pilot independently releasable from the AGPU editorial revisions in #35.

**December 1 release review.** Justin accepted the dated share-count arithmetic and requested the Duos power reimbursement discrepancy, November award reconciliation, site cash-margin hurdles and refinancing sensitivities in the AGPU report and JSON. His position remains speculative hold for existing exposure, wait for new money, and no 12-month target. Both PRs were open drafts at this check. [Justin’s review](https://github.com/joedatacap/aidatacenter2/issues/32#issuecomment-7268427359) · [Credit pilot](https://github.com/joedatacap/aidatacenter2/pull/37)

**Chart recommendation.** Lead with quarterly revenue versus YoY revenue growth (8/9 issuers). Use quarterly revenue versus RPO (6/9) for contracted demand and quarterly revenue versus cash (9/9) for the full cohort. Keep 1M versus 1W as a historical momentum view (3/9 through October 28). The homepage currently opens on momentum. [Axis coverage and dates](BUBBLE_DATA_REVIEW.md)

## Dated research and decisions


| Workstream | Decision or result | Next observation and action |
|---|---|---|
| [Nebius financing tests](NBIS_FINANCING_TESTS_2026_11_28.md) | Hold / high risk at the November 25 close. Favorable guidance yields $112.14 but 29.55% dilution. Delayed advances reduce value to $87.13. | Refresh actual dated advances, eligible collateral, lender draws and equity proceeds. Reopen the call when at least 25% upside and at most 25% dilution are supported, with New Jersey execution evidence. |
| [CoreWeave financing tests](CRWV_FINANCING_TEST.md) | Hold existing at the November 25 close. A one-quarter deposit delay adds $6B to immediate net equity. Reducing post-replacement cash conversion to 50% gives $28.48. | Reconcile collections to deferred revenue and eligible loans. Estimate GPU replacement spending from a mature fleet. Rerun against the 30% upside hurdle. |
| [Applied Digital project cash](APLD_PROJECT_CASH_2026_11_27.md) | Fundamental call stays under review. At Oracle-backed Harwood, illustrative stabilized midpoint NOI less initial interest and principal leaves $39.85M annually at the project. Distribution to common is unknown. | Track accepted MW and actual rent, cash reserve releases, preferred distributions, parent overhead and common shares. Reconcile the first disclosed project distribution to the parent. |
| [Eleven-issuer credit review](NEOCLOUD_CREDIT_REVIEW.md) | Use a facility-specific cost for identifiable borrowing. Date and classify each market observation before using it. | Refresh in-market packages when a signed agreement, rating or closing arrives. Prioritize Dalton, Delta Forge 1, the CORZ and WULF financings, and AGPU's Georgia refinancing. |
| Release | Completed November 28: merged #29 and #27, verified the combined checks and published both dated reports to the existing site. | [Issue #30](https://github.com/joedatacap/aidatacenter2/issues/30) carries the release receipt and any outstanding items. PR #28's separate 100 MW delivery sensitivity can advance independently. |

## Research queue

1. **Axe Compute.** Reconcile a single-date economic share count, cash received after Georgia acceptance, compute supplier payments and the seller balance. Establish cash margin attributable to common shareholders before setting a per-share target.
2. **SharonAI.** Trace each announced capex commitment to cash on hand, customer receipts or a drawable financing line. Quantify any gap by date and identify which obligations can be deferred.
3. **Credit data refresh.** Capture instrument ID, obligor, collateral, pledged offtake, guarantee scope, cash controls, advance rate, maturity, amortization, fees, rating, status and source. For market quotes capture timestamp with zone, par amount, bid/offer versus execution, currency and yield convention. An executed loan can still have undrawn commitments. Track eligibility and first draw separately.
4. **Apply to equity models.** Map eligible assets and available draws to spending by quarter. Assign corporate borrowings and residual equity to the uncovered need. Shock spread, draw delay, reserve and replacement capex separately. Track interest, principal, cash belonging to the project and the resulting diluted shares. Enter later transactions in a new dated edition.

## How to update

For each new filing or market observation, add the primary link and effective date to the issuer note, duplicate the current assumptions into a dated scenario and rerun the related script. Record the previous call, changed inputs, new result, unresolved assumptions and publication date in the tracker. Keep the November 25 price reference and November 27, 09:00 UTC information cutoff on the two original calls. November 27 US-session credit trades belong to the later credit review.
