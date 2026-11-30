# Neocloud Watch release ledger

Updated November 30, 2026. This is the current plan for product versions, lane ownership and handoffs. Use [#30](https://github.com/joedatacap/aidatacenter2/issues/30) for dated evidence and release receipts. Product versions describe what readers can do. Each production receipt also records the Sites deployment number, source SHA and verified URL.

## Accelerated release train

Target dates are in Singapore time. A **candidate** is a reviewable PR or preview. **Live** requires a verified production release. Dates are targets and the team can ship a smaller verified increment earlier.

| Version | Status | Target | What a reader gets | Release check |
|---|---|---|---|---|
| **v18** | Live since Nov 28 | [Research site](https://neocloud-watch.gpuchips.chatgpt.site/research/) | Dated NBIS/CRWV decisions, funding scenarios, APLD project cash and an 11-issuer credit study. | [Version 18 receipt and checks](https://github.com/joedatacap/aidatacenter2/issues/30). |
| **v18.1** | [Draft PR #35 ready for Justin](https://github.com/joedatacap/aidatacenter2/pull/35) | Dec 1 candidate, Dec 2 release review | Dated economic shares, Georgia cash hurdle, seller balloon and the evidence needed to issue a per-share value. | Tie each number to a dated source or explicit scenario. Justin challenges the decision. PM verifies the report and JSON agree. [#32](https://github.com/joedatacap/aidatacenter2/issues/32) |
| **v18.2** | Credit pilot ready for Codex; SHAZ follows AGPU for Justin | Dec 3 candidate, Dec 4 release review | SharonAI commitments versus actual draws and billing. Instrument-level pilot for Dalton, Lambda and Georgia. | Separate market talk, signed commitments and actual cash. If one workstream is ready first, release and date it independently. [#33](https://github.com/joedatacap/aidatacenter2/issues/33) |
| **v19** | Scoped; build in increments | Dec 4 integrated preview, Dec 7 launch review | From one issuer page, follow a disclosure to its impact on financing, dilution, per-share value and Justin's holder/new-money decision. | Nine dated equity statuses, three end-to-end examples (GPU operator, landlord and emerging operator), replayable prior calls, and one case with value withheld. Verify desktop, mobile and public JSON. [#31](https://github.com/joedatacap/aidatacenter2/issues/31) |
| **v20** | Proposed scope | Dec 11 candidate, Dec 14 launch review | Across the cohort, see who changed, why, what is stale and which catalyst to watch next. Compare prospective calls on matched dates where price rights allow. | Nine named equities with prior/current evidence, a reviewed change queue and scorecard; one rerun that changes a decision and one that leaves it intact. [#34](https://github.com/joedatacap/aidatacenter2/issues/34) |

**Homepage release, November 30.** The [peer fundamentals scatterplot](NEOCLOUD_WATCH_RELEASE.md#november-30-production-receipt) shipped in Sites deployment 19. The [price-return and backlog update](NEOCLOUD_WATCH_RELEASE.md#historical-price-returns-and-reported-backlog) shipped in deployment 20 with a dated 1M versus 1W default. The product v19 milestone above tracks the issuer decision workflow.

## Lane ownership

| Lane | Owns | Current assignment | Returns |
|---|---|---|---|
| **Here: product management and release review** | Set scope, maintain this ledger, resolve overlap and verify user-facing results. | Review candidate #35 against Justin's independent response on #32. Review #33 before expanding to other issuers. | Decision and rationale, tested PR/preview, unresolved gaps, public URL and release receipt when deployed. |
| **Justin: independent research analyst** | Audit primary filings, challenge the material assumption, decide the holder and new-money implications and identify what changes the call. | Review AGPU first, then SHAZ. Cover Dalton when evidence establishes a change. Use only public evidence for issuer analysis and retain the AGPU conflict disclosure. | One dated review in #32 or #30: sourced facts, strongest counterargument, supported conclusion, two triggers and what stays unknown. |
| **Codex: engineering** | Implement a narrow ticket in the existing codebase, expose the same evidence in the report and API, run tests and produce a preview. | Start #33 on current main. Coordinate shared field names in the issue; PM owns the AGPU editorial candidate. | Branch, PR, tests, preview, reproduction steps and a short before/after example for PM and Justin. |

**Cadence.** Work in parallel from day one. Use one reviewable increment per lane every 24–48 hours during the sprint. Post a dated update to the owning issue when evidence, a blocker or a PR changes. PM records what shipped and the next decision at each release review. New filings can trigger an earlier review. A missing filing stays missing at the target date.

## Copy-ready handoffs

**Justin**

> Independently review AGPU for Neocloud Watch v18.1, issue #32 in joedatacap/aidatacenter2. Start with https://github.com/joedatacap/aidatacenter2/issues/32 and review the candidate at https://github.com/joedatacap/aidatacenter2/pull/35. Verify the latest public filings, same-date common plus prefunded shares, Georgia acceptance, cash receipts/costs and seller repayment or refinancing. Distinguish a verified count from a floor, and a cash hurdle from realized margin. Return one dated review: holder action, new-money stance, strongest contrary case, two disclosures that change the call, source links, and whether a 12-month target is defensible. Post to #32 if GitHub access is available; otherwise return the review in chat.

**Codex**

> Implement the v18.2 credit pilot at https://github.com/joedatacap/aidatacenter2/issues/33, on a feature branch from current main. Reuse the existing financing and underwriting records. Show Dalton as proposed until new evidence, Lambda as a closed comparable, and Georgia as seller financing with an unknown replacement rate. Link a dated source to each event, preserve earlier states, and demonstrate talk → signed commitment → draw. Test that only an actual draw adds debt and cash once. Deliver a draft PR, matching issuer-page and JSON output, tests and a preview. Leave the AGPU editorial call to Justin and release integration to the PM lane.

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
