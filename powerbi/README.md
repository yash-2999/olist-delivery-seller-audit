# Power BI handoff
The `demo/` folder contains an **unverified PBIP/PBIR source draft**, not a compiled PBIX. Power BI Desktop is Windows-only and was not available in the build environment. Report JSON was generated from public PBIR examples; native rendering and DAX execution remain to be checked. The HTML dashboard in `outputs/demo/dashboard.html` is the tested portable alternative. PNGs in `screenshots/demo/` are Python-rendered dashboard previews, not Power BI screenshots.

## Open in Desktop
1. Open a terminal at the extracted repository root. Run `python src/powerbi_project.py --mode demo` to set CSV paths for your computer. For actual data run `--mode real` after the real pipeline.
2. Open `powerbi/demo/DeliveryAudit.pbip` (or `powerbi/real/DeliveryAudit.pbip`) with a current Power BI Desktop. Enable Power BI project and enhanced report format if your Desktop version requires it. Click Refresh. Approve local CSV source if prompted.
3. Confirm relationships: Date[date] (1) → Orders[purchase_date] (*), Orders[order_id] (1) → Items[order_id] (*); single direction. Mark Date as date table; sort delay bucket manually or create an ordinal sort field. Format chart percentages/BRL. In Seller table filter `Linked Known Orders >= 30`; sort Eligible Late Rate descending. Validate against SQL 05, 10, 14, 15, 17, 18. Use File → Save As → Power BI report (.pbix).
4. If the draft is rejected by Desktop, create a blank report, use Get Data → Text/CSV for `clean_orders.csv`, `clean_items.csv`, `date_dim.csv` from the selected output directory. Name tables Orders, Items, Date, assign the column types using `Power_Query_M.txt` and paste measures individually from `DAX_measures.txt`. Build the pages using the table below. The draft is a convenience, not a substitute for a tested PBIX.

| Page | Cards | Visuals | Slicers |
|---|---|---|---|
| Overview | Delivered Orders, Revenue, On-Time Rate, Avg Delivery Days, Avg Review | Orders / late rate / revenue by Date[month], orders by delay_bucket | Year, customer state |
| Delivery Performance | Late Orders, Late Rate, Avg Delivery Days | Late rate by state; comparable actual vs estimated; monthly late trend; delay buckets | Year, customer state |
| Seller & Category | Linked Orders, Linked Late Orders, Linked Late Rate, Allocated Revenue | seller table (ID, state, known orders, eligible late rate, average review, allocated revenue); category late rate, review and revenue | Year, seller state, category |
| Customer Impact | Revenue at Risk, Avg Review, Reviewed Orders | review by delay bucket; review distribution; exposure by state and category | Year, customer state |

Order-level measures use Orders. Seller/category measures use Items and DISTINCTCOUNT or AVERAGEX by order to prevent duplicate item rows. Item values are allocated to their actual seller/category. A filter on Items does not filter Orders backwards. Do not sum seller order counts across sellers. `Eligible Late Rate` blanks out sellers below 30 known orders. For precise alignment with SQL compare unfiltered pages and known-status denominator. Use the current report files from the mode folder only; no demo numbers in the real report.

References: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview ; https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset ; https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report ; https://github.com/data-goblin/power-bi-agentic-development/tree/main/plugins/pbip/skills/pbir-format
