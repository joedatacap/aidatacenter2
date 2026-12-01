# December 1 price return review

The SEC’s November first-half archive supplies an end-of-day USD reference price for all nine focus stocks on November 12. The SEC records a prior-session close only when a security has a settlement-failure row and an available price. Missing rows therefore limit coverage at earlier endpoints. The November file’s HTTP Last-Modified timestamp was November 30 at 12:48 UTC. Its most recent settlement day was November 13. [SEC archive and data definition](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data) · [Public use](https://www.sec.gov/about/privacy-information)

| Common November 12 end | Start | Available | Missing at the start |
|---|---|---:|---|
| 1W, 5 US trading sessions | Nov 5 | 8/9 | SHAZ |
| 1M, 21 sessions | Oct 14 | 6/9 | AGPU, CRWV, NBIS |
| 3M, 63 sessions | Aug 14 | 8/9 | AGPU |
| YTD | Dec 31, 2025 | 3/9 | CRWV, HUT, IREN, NBIS, SHAZ, WYFI |

The common-date 1W/1M comparison includes APLD, HUT, IREN, WULF and WYFI. Exact prices, matched security identifiers, split checks, settlement dates, ZIP URLs and SHA-256 checksums are in the [common-date records](../neocloud/data/bubble_prices.json).

## Full peer coverage using dated windows

For each stock, search US trading dates backwards from November 12 through October 1. Select the latest end with four USD closes for the same security: the end and the dates 5, 21 and 63 sessions earlier. This rule gives all nine stocks on every pairing of those three windows. Every window for a stock uses its own common end. The dates across stocks differ, so recent market moves can appear in one point and fall outside another point’s window. YTD uses the same stock-specific end when its prior year-end close is available. [US equity trading calendar](https://www.nyse.com/trade/hours-calendars) · [Prices, source dates, ZIP URLs and SHA-256 checksums](../neocloud/data/bubble_return_fallbacks.json)

| Ticker | End | 1W start | 1M start | 3M start |
|---|---|---|---|---|
| CRWV | Oct 19 | Oct 12 | Sep 18 | Jul 21 |
| SHAZ | Oct 21 | Oct 14 | Sep 22 | Jul 23 |
| NBIS | Nov 4 | Oct 28 | Oct 6 | Aug 6 |
| AGPU | Nov 11 | Nov 4 | Oct 13 | Aug 13 |
| APLD, HUT, IREN, WULF, WYFI | Nov 12 | Nov 5 | Oct 14 | Aug 14 |

Each percentage equals 100 × (end close ÷ starting close − 1), without dividends. Included windows have a split factor of one and matching share identifiers. Zero remains a valid percentage when both closes match. No close is imputed, carried forward or substituted from TradingView. Positive settlement-failure balances are used only to locate the published reference price.

The review also checked SEC-filed securities pricing supplements as a possible supplementary source. The October 14 CoreWeave entry in Goldman Sachs’ filing permits either intraday or closing strikes. It does not independently establish the closing-price basis required here. Fund-reported marks at quarter end also cannot establish the missing daily endpoints. [Goldman Sachs pricing supplement, basket stocks and initial price definition](https://www.sec.gov/Archives/edgar/data/886982/000119312526423907/gs-20261016.htm)
