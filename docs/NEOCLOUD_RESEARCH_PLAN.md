# Neocloud Watch release ledger

Updated December 1, 2026. This is the current plan for product versions, lane ownership and handoffs. Use [#30](https://github.com/joedatacap/aidatacenter2/issues/30) for dated evidence and release receipts. Product versions describe what readers can do. Each production receipt also records the Sites deployment number, source SHA and verified URL.

## Accelerated release train

Target dates are in Singapore time. A **candidate** is a reviewable PR or preview. **Live** requires a verified production release. Dates are targets and the team can ship a smaller verified increment earlier.

| Version | Status | Target | What a reader gets | Release check |
|---|---|---|---|---|
| **v18** | Live since Nov 28 | [Research site](https://neocloud-watch.gpuchips.chatgpt.site/research/) | Dated NBIS/CRWV decisions, funding scenarios, APLD project cash and an 11-issuer credit study. | [Version 18 receipt and checks](https://github.com/joedatacap/aidatacenter2/issues/30). |
| **v18.1** | [Axe review live](https://neocloud-watch.gpuchips.chatgpt.site/research/agpu/) | Dec 1, Sites 22 | Dated economic shares, Georgia cash hurdle, seller balloon and refinancing scenarios. Existing exposure is a speculative hold. New fundamental capital waits. | Justin’s four requests appear in the report and JSON. [#35](https://github.com/joedatacap/aidatacenter2/pull/35) |
| **v18.2** | [Credit pilot live](https://neocloud-watch.gpuchips.chatgpt.site/research/credit/). SHAZ is the next research increment. | Dec 1, Sites 21. SHAZ review target Dec 3 | Instrument evidence for Dalton, Lambda and Georgia. Upcoming SHAZ review traces capex commitments through actual payments, draws and billing. | The pilot distinguishes proposed financing, signed commitments, draws and noncash claims. [#37](https://github.com/joedatacap/aidatacenter2/pull/37) |
| **v19** | Scoped; build in increments | Dec 4 integrated preview, Dec 7 launch review | From one issuer page, follow a disclosure to its impact on financing, dilution, per-share value and Justin's holder/new-money decision. | Nine dated equity statuses, three end-to-end examples (GPU operator, landlord and emerging operator), replayable prior calls, and one case with value withheld. Verify desktop, mobile and public JSON. [#31](https://github.com/joedatacap/aidatacenter2/issues/31) |
| **v20** | Proposed scope | Dec 11 candidate, Dec 14 launch review | Across the cohort, see who changed, why, what is stale and which catalyst to watch next. Compare prospective calls on matched dates where price rights allow. | Nine named equities with prior/current evidence, a reviewed change queue and scorecard; one rerun that changes a decision and one that leaves it intact. [#34](https://github.com/joedatacap/aidatacenter2/issues/34) |

**Homepage release, December 1.** Sites 23 opens on quarterly revenue versus YoY growth. Historical 1W, 1M and 3M returns cover all nine when each company uses its latest complete window. The same-date option retains the common November 12 close. [Coverage and dates](BUBBLE_DATA_REVIEW.md) · [Production receipts](NEOCLOUD_WATCH_RELEASE.md#december-1-production-releases)

## Lane ownership

| Lane | Owns | Current assignment | Returns |
|---|---|---|---|
| **Here: product management and release review** | Set scope, maintain this ledger, resolve overlap and verify user-facing results. | Review the first v19 CoreWeave preview in #31 against the decision evidence and JSON. Triage the SHAZ findings in #30 and record what changes the next decision. | Decision and rationale, tested PR/preview, unresolved gaps, public URL and release receipt when deployed. |
| **Justin: independent research analyst** | Audit primary filings, challenge the material assumption, decide the holder and new-money implications and identify what changes the call. | AGPU review delivered in #32. Trace SharonAI capex commitments through draws, cash paid and customer billing. Cover Dalton when evidence establishes a change. Use only public evidence for issuer analysis and retain the AGPU conflict disclosure. | One dated review in #32 or #30: sourced facts, strongest counterargument, supported conclusion, two triggers and what stays unknown. |
| **Codex: engineering** | Implement a narrow ticket in the existing codebase, expose the same evidence in the report and API, run tests and produce a preview. | Build one CoreWeave evidence-to-decision page in #31. Reuse the live credit pilot, show the decision impact, and verify the report against its JSON. | Branch, PR, tests, preview, reproduction steps and a short before/after example for PM and Justin. |

**Cadence.** Work in parallel from day one. Use one reviewable increment per lane every 24–48 hours during the sprint. Post a dated update to the owning issue when evidence, a blocker or a PR changes. PM records what shipped and the next decision at each release review. New filings can trigger an earlier review. A missing filing stays missing at the target date.

## Copy-ready handoffs

**Justin**

> Independently review SharonAI (SHAZ) for Neocloud Watch. Starting with the latest public filings, reconcile capex committed, cash paid, financing signed, cash drawn, customer acceptance, billing and collections by date. Quantify the unfunded amount where possible and identify the missing input elsewhere. Give your existing-holder and new-money stances, strongest contrary case, two disclosures that would change your call, and whether a 12-month target is defensible. Post the dated review and primary links to https://github.com/joedatacap/aidatacenter2/issues/30.

**Codex**

> In joedatacap/aidatacenter2, take the first v19 slice in https://github.com/joedatacap/aidatacenter2/issues/31. On current main, use CoreWeave to show what changed since the prior call, the existing-holder and new-money stances, and the financing evidence behind them. Reuse the credit pilot. Contrast Dalton’s marketed loan with DDTL 5.5’s documented draw. Show the impact on funding, dilution and value only where the model supports it. Match the issuer page to the JSON. Deliver one draft PR, a desktop/mobile preview and tests.

**December 1 release review.** PM verified the credit pilot, then released Justin’s four AGPU revisions covering power reimbursement, the November share awards, cash-margin hurdles and seller refinancing. A 12-month AGPU value remains withheld. [Justin’s independent review](https://github.com/joedatacap/aidatacenter2/issues/32#issuecomment-7268427359) · [Release verification](NEOCLOUD_WATCH_RELEASE.md#december-1-production-releases)

**Chart choices.** Use the homepage default to compare growth against the size of the quarterly revenue base (8/9). Revenue versus cash covers all nine. Revenue versus RPO covers six comparable issuers. Use 1M versus 1W to test momentum. The common-date pair covers five and the company-specific dates cover nine. [Definitions and periods](BUBBLE_DATA_REVIEW.md)

## Dated research and decisions


| Workstream | Decision or result | Next observation and action |
|---|---|---|
| [Nebius financing tests](NBIS_FINANCING_TESTS_2026_11_28.md) | Hold / high risk at the November 25 close. Favorable guidance yields $112.14 but 29.55% dilution. Delayed advances reduce value to $87.13. | Refresh actual dated advances, eligible collateral, lender draws and equity proceeds. Reopen the call when at least 25% upside and at most 25% dilution are supported, with New Jersey execution evidence. |
| [CoreWeave financing tests](CRWV_FINANCING_TEST.md) | Hold existing at the November 25 close. A one-quarter deposit delay adds $6B to immediate net equity. Reducing post-replacement cash conversion to 50% gives $28.48. | Reconcile collections to deferred revenue and eligible loans. Estimate GPU replacement spending from a mature fleet. Rerun against the 30% upside hurdle. |
| [Applied Digital project cash](APLD_PROJECT_CASH_2026_11_27.md) | Fundamental call stays under review. At Oracle-backed Harwood, illustrative stabilized midpoint NOI less initial interest and principal leaves $39.85M annually at the project. Distribution to common is unknown. | Track accepted MW and actual rent, cash reserve releases, preferred distributions, parent overhead and common shares. Reconcile the first disclosed project distribution to the parent. |
| [Eleven-issuer credit review](NEOCLOUD_CREDIT_REVIEW.md) | Use a facility-specific cost for identifiable borrowing. Date and classify each market observation before using it. | Refresh in-market packages when a signed agreement, rating or closing arrives. Prioritize Dalton, Delta Forge 1, the CORZ and WULF financings, and AGPU's Georgia refinancing. |
| Release | Completed November 28: merged #29 and #27, verified the combined checks and published both dated reports to the existing site. | [Issue #30](https://github.com/joedatacap/aidatacenter2/issues/30) carries the release receipt and any outstanding items. PR #28's separate 100 MW delivery sensitivity can advance independently. |

## Research queue

1. **SharonAI.** Trace each announced capex commitment to cash paid, drawable financing, customer acceptance and billing. Quantify any gap by date and identify which obligations can be deferred.
2. **Axe Compute.** Reopen the released call when public evidence establishes customer receipts, costs paid, cash reaching common or binding seller refinancing. Reconcile fresh share disclosures on one measurement date.
3. **Credit data refresh.** Capture instrument ID, obligor, collateral, pledged offtake, guarantee scope, cash controls, advance rate, maturity, amortization, fees, rating, status and source. For market quotes capture timestamp with zone, par amount, bid/offer versus execution, currency and yield convention. An executed loan can still have undrawn commitments. Track eligibility and first draw separately.
4. **Apply to equity models.** Map eligible assets and available draws to spending by quarter. Assign corporate borrowings and residual equity to the uncovered need. Shock spread, draw delay, reserve and replacement capex separately. Track interest, principal, cash belonging to the project and the resulting diluted shares. Enter later transactions in a new dated edition.

## How to update

For each new filing or market observation, add the primary link and effective date to the issuer note, duplicate the current assumptions into a dated scenario and rerun the related script. Record the previous call, changed inputs, new result, unresolved assumptions and publication date in the tracker. Keep the November 25 price reference and November 27, 09:00 UTC information cutoff on the two original calls. November 27 US-session credit trades belong to the later credit review.
