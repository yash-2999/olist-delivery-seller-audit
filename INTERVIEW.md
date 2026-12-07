# Five-minute interview walkthrough
Use real-run figures only after the official dataset has been processed. If demonstrating the supplied demo, disclose synthetic data at the start.

**0:00–0:30 | Problem:** I wanted to audit missed marketplace delivery promises and see how delays relate to reviews, seller exposure and regional performance. The intended users are logistics, seller-success and category managers.

**0:30–1:30 | Data & pitfalls:** Orders, items, reviews and payments have different grains. A naïve many-to-many join multiplies revenue. I first aggregate payment rows and item value at order level, choose the latest valid review per order and keep seller/category revenue at the line-item grain. Unknown estimates are excluded from late rates, not counted on-time. I also compare timestamp versus calendar-date lateness.

**1:30–3:00 | Tools:** SQL uses CTEs, joins, group-by, ROW_NUMBER and DENSE_RANK for 18 repeatable audit queries. Pandas independently checks seven order-level metrics. Excel uses four native pivots, COUNTIFS/SUMIFS, a threshold-based seller watchlist and a summary dashboard. The four report pages answer overview, delivery, seller/category and customer-impact questions. Power BI uses a date table and distinct order-count measures; the supplied draft must be checked in Desktop.

**3:00–4:30 | Findings:** Take three figures from the real-run findings.md: late rate and denominator, on-time versus late average review, and distinct late-order reach or revenue exposure. Explain each operational implication. Avoid asserting causation or assigning fault from an order-level flag.

**4:30–5:00 | Limitations and next steps:** 2016–2018 Brazilian data, observational evidence, missing reviews, estimates at midnight, threshold sensitivity. Pilot region-specific promises and proactive outreach; evaluate with an appropriate baseline or control group.

## Likely questions
- Why not use total payments as revenue? Item + freight is the chosen metric; payments are separately reconciled at order grain.
- Why ROW_NUMBER? Select one deterministic review per order.
- Why DENSE_RANK? Rank eligible sellers within their state while sharing rank on tied rates.
- Why minimum 30? Reduce tiny-sample noise; compare against 50 rather than claiming universal stability.
- Why no ML? This is descriptive operational diagnosis, not a prediction task.
- Is revenue exposure a loss? No. It is the transaction value associated with late, low-rated orders.
