# Bubble chart V1 data review

Reviewed November 30, 2026. The historical 1M versus 1W price-return default plots three of the nine focus companies. Quarterly revenue versus YoY growth covers eight and revenue versus cash covers nine. The observations use issuer financial statements and the dated capitalization observations already displayed on the website. A selection may combine a quarter, a balance-sheet date and a later intraday market-cap date.

## Candidate coverage

| Candidate | Usable coverage | Definition and public use | Decision |
|---|---:|---|---|
| 1W, 1M, 3M and YTD price returns | 5, 3, 5 and 3 of 9 | Dated USD closing-price fields in SEC settlement archives. Excludes dividends and requires matching ordinary-share identifiers and verified split basis. | Enable all four. The 1M versus 1W default covers NBIS, WULF and WYFI through October 28. |
| Quarterly revenue | 9/9 | Issuer-reported consolidated GAAP revenue, in USD, for three actual fiscal months. Continuing businesses follow the issuer’s presentation. | Enable. Dates, fiscal labels and changing business mix accompany each observation. |
| Quarterly revenue growth YoY | 8/9 | Percentage change from the prior-year fiscal quarter using the current issuer presentation. The validated Watch calculation checks scope, currency, basis and period length. | Enable. AGPU has a zero prior-year continuing-operations denominator. |
| Cash and cash equivalents | 9/9 | USD closing balance, excluding separately reported restricted cash, investments and digital assets. Hut 8 labels its unrestricted line “Cash.” | Enable. The observation carries its balance-sheet date. This compares consolidated balances and makes no claim about parent access. |
| Remaining performance obligations (RPO) | 6/9 | USD unsatisfied customer consideration at September 30. The six reports identify the balance, service scope and recognition schedule. | Enable. The comparison covers reported RPO with issuer-specific contract conditions and horizons. |
| Reported backlog | 1 confirmed issuer definition in this review | CoreWeave’s broader commercial measure includes its RPO plus additional expected revenue subject to delivery and availability. | Show the dated CoreWeave disclosure in the chart footer and link to the comparable RPO plot. Three compatible commercial backlog definitions were not established. Lease commitments, RPO, announcements and demand pipeline are separate measures. |
| Market capitalization | 9/9 | Previously accepted USD intraday observations dated November 23, with date precision. The provider’s page metadata also displayed November 20. | Size only. The same nine values and issuer-specific qualifications as the existing size chart drive bubble area. See the [observation review](SIZE_OBSERVATION_REVIEW_2026-11-24.md). |

The chart presents selected facts, calculated growth, issuer links and original research notes. It reuses the existing quarterly and financing records for revenue, growth and cash. Reviewed RPO facts and source-specific qualifications are maintained in [bubble_rpo.json](../neocloud/data/bubble_rpo.json). Source documents below support the individual observations. The existing short market-cap excerpts retain linked Stock Analysis attribution, the provider’s displayed wording and the site’s existing public-display treatment. The chart adds no vendor observations to downloadable research datasets and initiates no vendor refresh. [Source audit](WATCH_MARKET_SOURCES.md) · [Provider terms](https://stockanalysis.com/terms-of-use/)

## Price return snapshot

The last SEC archive listed at review on November 30 was October 2026, second half. Its price field gives the previous trading session’s close when available. October 28 was the latest common end with at least three peers on both default axes. Prices published later by TradingView remain accessible in its own widget. The SEC permits public redistribution under its website dissemination policy. The dates below refer to completed US trading sessions. Exact market-data publication times are unknown. [SEC file index, schedule and price definition](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data) · [SEC public use policy](https://www.sec.gov/about/privacy-information) · [Observations, settlement dates, archive checksums and split reviews](../neocloud/data/bubble_prices.json)

| Window | Start | End | Companies with both closes |
| --- | --- | --- | --- |
| 1W (5 sessions) | Oct 21, 2026 | Oct 28, 2026 | AGPU, IREN, NBIS, WULF, WYFI |
| 1M (21 sessions) | Sep 29, 2026 | Oct 28, 2026 | NBIS, WULF, WYFI |
| 3M (63 sessions) | Jul 30, 2026 | Oct 28, 2026 | APLD, IREN, NBIS, WULF, WYFI |
| YTD | Dec 31, 2025 | Oct 28, 2026 | AGPU, APLD, WULF |

Each return equals 100 × (end close / starting close − 1). All included windows have a verified split factor of one. No dividends are included. A missing settlement row leaves the close missing and never means a flat return. No trading or short-selling signal is inferred from settlement coverage. The chart links both endpoint archives. The November 23 market-cap snapshot has its own date.

## Fiscal quarters and balance sheets

The full figures below are in USD. Prior-year quarter ends are the same month and day one year before each listed period end. The cited filing or exhibit contains both compared quarters and the balance sheet.

| Company | Fiscal quarter | End | Published | Revenue | Prior-year revenue | YoY | Cash/equivalents | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| CRWV | Q3 2026 | 2026-09-30 | 2026-11-10 | 3,661,000,000 | 1,365,000,000 | 168.21% | 4,122,000,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000461/coreweave3q26earningspress.htm) |
| NBIS | Q3 2026 | 2026-09-30 | 2026-11-12 | 980,800,000 | 146,100,000 | 571.32% | 7,425,600,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1513845/000110465926126008/tm2629571d1_ex99-1.htm) |
| IREN | Q1 FY2027 | 2026-09-30 | 2026-11-05 | 228,000,000 | 240,000,000 | -5.00% | 3,522,000,000 | [Issuer statement](https://iren.gcs-web.com/static-files/67ed720a-021d-471a-8d9c-ea109edec817) |
| HUT | Q3 2026 | 2026-09-30 | 2026-11-04 | 71,071,000 | 83,510,000 | -14.90% | 156,865,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1964789/000119312526446146/hut-20260930.htm) |
| APLD | Q1 FY2027 | 2026-08-31 | 2026-10-07 | 341,875,000 | 80,934,000 | 322.41% | 2,949,909,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1144879/000114487926000059/apld-20260831.htm) |
| WULF | Q3 2026 | 2026-09-30 | 2026-11-06 | 76,230,000 | 50,578,000 | 50.72% | 1,602,127,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1083301/000162828026071671/wulf-20260930.htm) |
| WYFI | Q3 2026 | 2026-09-30 | 2026-11-10 | 24,017,000 | 20,180,000 | 19.01% | 138,544,000 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/2042022/000121390026117728/ea0310427-10q_whitefiber.htm) |
| SHAZ | Q3 2026 | 2026-09-30 | 2026-11-16 | 9,930,669 | 506,747 | 1,859.69% | 1,341,257,049 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/2068385/000149315226052382/form10-q.htm) |
| AGPU | Q3 2026 | 2026-09-30 | 2026-11-17 | 7,243,043 | 0 | undefined | 147,710,376 | [Issuer statement](https://www.sec.gov/Archives/edgar/data/1446159/000117184326007507/agpu20260930_10q.htm) |

IREN reports to the nearest USD million. APLD includes ChronoScale and ends its quarter one month before the others. Nebius restates prior-period scope for discontinued operations. HUT includes American Bitcoin. WYFI's termination fees and lease accounting affect its revenue mix. AGPU's current revenue covers its continuing businesses, and the comparable prior-year amount in its filing is zero. Its share-basis qualification and exact dated cap excerpt appear when the company can be plotted, including on revenue versus cash.

## Remaining performance obligations

The six balances measure contracted customer consideration allocated to future performance. All use USD and the same September 30 measurement date. The chart keeps each issuer's recognition horizon, accounting perimeter, exclusions and conditions visible. Short-contract exclusions, variable consideration and service-versus-lease mix make these amounts unsuitable for comparisons of total contracts signed or of guaranteed future cash. No assumed uniform contract life or cancellation protection enters the chart.

| Company | Reported USD | Filing publication | Recognition and qualification | Source |
|---|---:|---|---|---|
| CRWV | 132,300,000,000 | 2026-11-12 | Billed and unbilled committed service revenue, adjusted for service credits, delays and capacity CoreWeave can resell. Excludes lease arrangements. Expected recognition: 36% within 24 months, 38% in months 25–48 and the rest by month 86. | [Issuer filing](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000465/crwv-20260930.htm) |
| NBIS | 38,700,000,000 | 2026-11-12 | Deferred and unbilled contracted revenue, all from AI cloud. Excludes terms of one year or less. Unbilled contracts are noncancelable. Timing and performance can change variable consideration. Expected recognition: 40% within 24 months, 40% in months 25–48 and the balance thereafter. | [Issuer filing](https://www.sec.gov/Archives/edgar/data/1513845/000110465926126238/nbis-ex99d2.htm) |
| IREN | 6,347,000,000 | 2026-11-05 | ASC 606 customer contracts only. Excludes lease revenue and includes $50M of financing on advances. Expected recognition: $1.529B within 12 months, $1.652B in months 13–24 and the balance by month 60. The RPO note gives no portfolio-wide cancellation term. | [Issuer filing](https://iren.gcs-web.com/static-files/67ed720a-021d-471a-8d9c-ea109edec817) |
| WYFI | 728,982,000 | 2026-11-10 | Cloud and ASC 606 colocation services. Excludes leases, original terms of one year or less and variable amounts wholly allocated to unsatisfied obligations. Expected recognition extends beyond 2030. The RPO note gives no portfolio-wide cancellation term. | [Issuer filing](https://www.sec.gov/Archives/edgar/data/2042022/000121390026117728/ea0310427-10q_whitefiber.htm) |
| SHAZ | 3,800,000,000 | 2026-11-16 | Committed customer consideration, billed and unbilled, adjusted for availability credits and delivery delays. Expected recognition: 35% within 24 months, 40% in months 25–48 and 25% in months 49–78. | [Issuer filing](https://www.sec.gov/Archives/edgar/data/2068385/000149315226052382/form10-q.htm) |
| AGPU | 569,338,973 | 2026-11-17 | Contracted compute and storage services. Fixed subscription fees are generally noncancelable and nonrefundable during term. Scheduled recognition runs from Q4 2026 through 2029. This amount overlaps the reported customer advance balance. | [Issuer filing](https://www.sec.gov/Archives/edgar/data/1446159/000117184326007507/agpu20260930_10q.htm) |

APLD, HUT and WULF have no comparable consolidated ASC 606 RPO total verified in the filings linked above. Large ASC 842 future rent schedules cannot fill those gaps. CoreWeave's broader $132.5B September revenue backlog is the clearest company-defined backlog observation. Its $132.3B RPO is separately sourced from the November 12 10-Q. [CoreWeave backlog definition](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000461/coreweave3q26earningspress.htm)
