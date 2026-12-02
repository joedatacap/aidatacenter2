# Neocloud Watch release ledger

Updated December 2, 2026. This is the current plan for product versions, lane ownership and handoffs. Use [#30](https://github.com/joedatacap/aidatacenter2/issues/30) for dated evidence and release receipts. Product versions describe what readers can do. Each production receipt also records the Sites deployment number, source SHA and verified URL.

## Accelerated release train

Target dates are in Singapore time. A **candidate** is a reviewable PR or preview. **Live** requires a verified production release. Dates are targets and the team can ship a smaller verified increment earlier.

| Version | Status | Target | What a reader gets | Release check |
|---|---|---|---|---|
| **v18** | Live since Nov 28 | [Research site](https://neocloud-watch.gpuchips.chatgpt.site/research/) | Dated NBIS/CRWV decisions, funding scenarios, APLD project cash and an 11-issuer credit study. | [Version 18 receipt and checks](https://github.com/joedatacap/aidatacenter2/issues/30). |
| **v18.1** | [Axe review live](https://neocloud-watch.gpuchips.chatgpt.site/research/agpu/) | Dec 1, Sites 22 | Dated economic shares, Georgia cash hurdle, seller balloon and refinancing scenarios. Existing exposure is a speculative hold. New fundamental capital waits. | Justin’s four requests appear in the report and JSON. [#35](https://github.com/joedatacap/aidatacenter2/pull/35) |
| **v18.2** | [Credit pilot live](https://neocloud-watch.gpuchips.chatgpt.site/research/credit/). [SHAZ independent review delivered](https://github.com/joedatacap/aidatacenter2/issues/30#issuecomment-7331457696). | Dec 1, Sites 21. SHAZ research reviewed Dec 2 | Instrument evidence for Dalton, Lambda and Georgia. SHAZ review documents payment and draw gaps and withholds a per-share target. | The pilot distinguishes proposed financing, signed commitments, draws and noncash claims. [#37](https://github.com/joedatacap/aidatacenter2/pull/37) |
| **v19** | [First CoreWeave candidate reviewed](https://github.com/joedatacap/aidatacenter2/pull/40) | Dec 4 integrated preview, Dec 7 launch review | From one issuer page, follow a disclosure to its impact on financing, dilution, per-share value and Justin's holder/new-money decision. | Nine dated equity statuses, three end-to-end examples (GPU operator, landlord and emerging operator), replayable prior calls, and one case with value withheld. Verify desktop, mobile and public JSON. [#31](https://github.com/joedatacap/aidatacenter2/issues/31) |
| **v20** | Proposed scope | Dec 11 candidate, Dec 14 launch review | Across the cohort, see who changed, why, what is stale and which catalyst to watch next. Compare prospective calls on matched dates where price rights allow. | Nine named equities with prior/current evidence, a reviewed change queue and scorecard; one rerun that changes a decision and one that leaves it intact. [#34](https://github.com/joedatacap/aidatacenter2/issues/34) |

**Homepage release, December 1.** Sites 23 opens on quarterly revenue versus YoY growth. Historical 1W, 1M and 3M returns cover all nine when each company uses its latest complete window. The same-date option retains the common November 12 close. [Coverage and dates](BUBBLE_DATA_REVIEW.md) · [Production receipts](NEOCLOUD_WATCH_RELEASE.md#december-1-production-releases)

## Lane ownership

| Lane | Owns | Current assignment | Returns |
|---|---|---|---|
| **Here: product management and release review** | Set scope, maintain this ledger, resolve overlap and verify user-facing results. | Reviewed both deliveries. Check the decision page's price context and the comparison with management's funding estimate before release review. | Decision and rationale, tested PR/preview, unresolved gaps, public URL and release receipt when deployed. |
| **Justin: independent research analyst** | Audit primary filings, challenge the material assumption, decide the holder and new-money implications and identify what changes the call. | AGPU and SHAZ reviews delivered. Next reconcile CoreWeave's December 1 parent-capital guidance against our net-equity assumptions. Cover Dalton when evidence establishes a change. Use only public evidence for issuer analysis and retain the AGPU conflict disclosure. | One dated review in #32 or #30: sourced facts, strongest counterargument, supported conclusion, two triggers and what stays unknown. |
| **Codex: engineering** | Implement a narrow ticket in the existing codebase, expose the same evidence in the report and API, run tests and produce a preview. | CoreWeave page and matching JSON delivered in #40. Add a separately dated price comparison and distinguish management’s financing scenario from the base case. | Branch, PR, tests, preview, reproduction steps and a short before/after example for PM and Justin. |

**Cadence.** Work in parallel from day one. Use one reviewable increment per lane every 24–48 hours during the sprint. Post a dated update to the owning issue when evidence, a blocker or a PR changes. PM records what shipped and the next decision at each release review. New filings can trigger an earlier review. A missing filing stays missing at the target date.

## Copy-ready handoffs

**Justin**

> Reconcile CoreWeave’s December 1 CFO guidance for less than $5B incremental parent capital against the model’s $7.74B net equity need. Match scope, horizon, deposits, eligible draws and equity issuance assumptions. Identify the observable evidence that would move the holder call. Post one dated sensitivity to #31.

**Codex**

> On #40, preserve the original November reference price and return. Show a dated decision-price comparison using a source cleared for display, or a reader-entered price if necessary. Link management’s December 1 countercase, keep the official model separate, and check the page against its JSON.

**December 1 release review.** PM verified the credit pilot, then released Justin’s four AGPU revisions covering power reimbursement, the November share awards, cash-margin hurdles and seller refinancing. A 12-month AGPU value remains withheld. [Justin’s independent review](https://github.com/joedatacap/aidatacenter2/issues/32#issuecomment-7268427359) · [Release verification](NEOCLOUD_WATCH_RELEASE.md#december-1-production-releases)

**Chart choices.** Use the homepage default to compare growth against the size of the quarterly revenue base (8/9). Revenue versus cash covers all nine. Revenue versus RPO covers six comparable issuers. Use 1M versus 1W to test momentum. The common-date pair covers five and the company-specific dates cover nine. [Definitions and periods](BUBBLE_DATA_REVIEW.md)

## December 2 decision review

- **CoreWeave.** [Draft #40](https://github.com/joedatacap/aidatacenter2/pull/40) passed [CI](https://github.com/joedatacap/aidatacenter2/actions/runs/46786014478) and [external preview verification](https://github.com/joedatacap/aidatacenter2/actions/runs/46785968738). The marketed Dalton facility contributes $0 of confirmed new cash. The separate DDTL 5.5 draw is in the September opening balance. The dated base remains $48.60 per share. Hold existing exposure and wait on new money under the published rule. The prior 14.17% return uses November 25 prices. [Management's December 1 estimate](https://stockanalysis.com/stocks/crwv/transcripts/808358-30th-annual-ubs-global-technology-and-ai-conference/) of less than $5B in incremental parent capital assumes the existing 2027 backlog. Reconcile the scope and receipts to the model’s $7.74B net equity before changing the base.
- **SharonAI.** [Justin’s review](https://github.com/joedatacap/aidatacenter2/issues/30#issuecomment-7331457696) supports a high-risk conditional Hold for existing exposure and Wait for new fundamental capital. Its [10-Q](https://www.sec.gov/Archives/edgar/data/2068385/000149315226052382/form10-q.htm) reports $5.3B aggregate commitments and separately describes about $1B of purchase and infrastructure commitments. The maturity and scope reconciliation is outstanding. The [$356M facility agreement](https://www.sec.gov/Archives/edgar/data/2068385/000149315226045368/form8-k.htm) gives committed capacity. Actual usable draws and project collections remain unverified. Leave the 12-month funding gap and price target open. Reassess on vendor payment dates, usable financing and cash collected after acceptance.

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
