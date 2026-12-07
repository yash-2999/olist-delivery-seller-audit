# Build validation

| Check | Result |
|---|---|
| Original Kaggle download | Blocked; real analysis not executed |
| SQL | 18/18 queries executed successfully on synthetic fixture |
| Independent SQL/Pandas reconciliation | 7 metrics and identical order IDs |
| Fact table grain / revenue / exposure reconciliation | Passed |
| Notebook execution | Both notebooks executed end-to-end with saved outputs; no error cells |
| Excel summary | Matched SQL query 05 on demo; workbook has 4 native PivotTables and 4 chart XML parts; no error-type cells in exported worksheets |
| Excel summary preview | Rendered and visually checked |
| Desktop Excel application | Not available; workbook not opened in native Excel |
| Automated unit tests | 6/6 passed |
| Offline dashboard | HTML and 4 PNG pages generated; chart data sourced from SQL CSVs; not browser-interaction tested |
| Power BI | PBIP/PBIR source draft generated; no Desktop validation, no native PBIX export |

Synthetic run details: `outputs/demo/validation.json`. All real-data figures remain pending. Do not represent the fixture as marketplace data.
