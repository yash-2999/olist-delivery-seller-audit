# Findings — SYNTHETIC DEMO — NOT OLIST RESULTS

These findings are calculated from this run. Synthetic findings cannot be presented as real marketplace evidence.

1. **Promise performance:** 127 of 1,174 known-status deliveries were late (10.8%). → Set a monthly service baseline. → Q05.
2. **Review gap:** on-time reviews averaged 4.32; late reviews 2.64; gap 1.68. → Prioritize timely communications. → Q10.
3. **Delay severity:** the lowest observed bucket mean is 8-14 (2.55/5); late-only correlation 0.018. → Inspect sample sizes before declaring a cliff. → Q09/Q11 and notebook 02.
4. **Seller reach:** top 10 eligible sellers touch 85 distinct late orders (66.9%); not proof of fault. → Review jointly with logistics. → Q14 and validation.json.
5. **Geography:** CE has the highest observed late rate (19.0%, n=58). → Inspect regional lanes. → Q07.
6. **Categories:** watches_gifts has the highest observed late rate (13.6%, n=81). → Review fulfilment process. → Q15.
7. **Promise gap:** CE has the largest mean actual-minus-estimate gap (-1.22 days). → Validate regional estimates using percentiles. → Q08.
8. **Exposure:** R$ 15,714.36 in item + freight on late low-reviewed orders. → Prioritize outreach, not write-offs. → Q05/Q17/Q18.
9. **Monthly peak:** 2017-11 had the highest observed late rate (20.5%, n=44). → Check volume and partial months. → Q06.
10. **Sensitivity:** top-10 overlap at N=30 vs N=50 is 7; calendar-date late rate 9.9% versus timestamp 10.8%. → Rankings and midnight cutoff need governance. → validation.json/Q05.

## Recommendations (proposed, not proven interventions)
- Watchlist sellers with at least 30 known orders and late rate above 16.2% (1.5× baseline); retest with N=50.
- Pilot regional promise recalibration using actual transit-time percentiles; avoid blanket padding.
- Review categories above 16.2% late rate with at least 30 comparable orders.
- Contact customers when an order is predicted to miss its promise; measure review outcomes with a controlled pilot.
- Track on-time rate and unknown estimates monthly; report order counts with rates.
- Reassess flagged sellers after four weeks; compare against matched baseline and investigate carrier handoffs.
- Do not equate exposed transaction value to lost revenue or attribute order-level lateness solely to sellers.