# Findings — OLIST | 2016–2018 HISTORICAL DATA

Results reflect the downloaded historical dataset; no causal inference is made.

1. **Promise performance:** 7,826 of 96,470 known-status deliveries were late (8.1%). → Set a monthly service baseline. → Q05.
2. **Review gap:** on-time reviews averaged 4.29; late reviews 2.57; gap 1.73. → Prioritize timely communications. → Q10.
3. **Delay severity:** the lowest observed bucket mean is 15+ (1.71/5); late-only correlation -0.235. → Inspect sample sizes before declaring a cliff. → Q09/Q11 and notebook 02.
4. **Seller reach:** top 10 eligible sellers touch 225 distinct late orders (2.9%); not proof of fault. → Review jointly with logistics. → Q14 and validation.json.
5. **Geography:** AL has the highest observed late rate (23.9%, n=397). → Inspect regional lanes. → Q07.
6. **Categories:** home_comfort_2 has the highest observed late rate (16.7%, n=24). → Review fulfilment process. → Q15.
7. **Promise gap:** AL has the largest mean actual-minus-estimate gap (-8.03 days). → Validate regional estimates using percentiles. → Q08.
8. **Exposure:** R$ 745,713.46 in item + freight on late low-reviewed orders. → Prioritize outreach, not write-offs. → Q05/Q17/Q18.
9. **Monthly peak:** 2016-09 had the highest observed late rate (100.0%, n=1). → Check volume and partial months. → Q06.
10. **Sensitivity:** top-10 overlap at N=30 vs N=50 is 4; calendar-date late rate 6.8% versus timestamp 8.1%. → Rankings and midnight cutoff need governance. → validation.json/Q05.

## Recommendations (proposed, not proven interventions)
- Watchlist sellers with at least 30 known orders and late rate above 12.2% (1.5× baseline); retest with N=50.
- Pilot regional promise recalibration using actual transit-time percentiles; avoid blanket padding.
- Review categories above 12.2% late rate with at least 30 comparable orders.
- Contact customers when an order is predicted to miss its promise; measure review outcomes with a controlled pilot.
- Track on-time rate and unknown estimates monthly; report order counts with rates.
- Reassess flagged sellers after four weeks; compare against matched baseline and investigate carrier handoffs.
- Do not equate exposed transaction value to lost revenue or attribute order-level lateness solely to sellers.