from pathlib import Path
import nbformat as n
ROOT=Path(__file__).resolve().parents[1]; target=ROOT/'notebooks'
setup='''from pathlib import Path
import os, sys, json
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
ROOT = Path.cwd() if (Path.cwd() / 'src').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT / 'src'))
MODE = os.environ.get('OLIST_MODE', 'demo')  # set to real only after downloading Kaggle CSVs
assert MODE in ('demo', 'real')
OUT = ROOT / 'outputs' / MODE
RAW = ROOT / 'data' / ('demo' if MODE == 'demo' else 'raw')
print('SYNTHETIC DEMO — NOT OLIST RESULTS' if MODE == 'demo' else 'OLIST historical data')'''
md=n.v4.new_markdown_cell; code=n.v4.new_code_cell
nb1=[md('# 01 | Cleaning & exploratory analysis\nBusiness question: How reliably are marketplace delivery promises met?\n\nDemo mode is explicitly synthetic. Use `OLIST_MODE=real` after downloading the original files. Read the README metric definitions first.'),code(setup),md('## Load and inspect eight source tables'),code('''from pipeline import load, run, pandas_orders
if MODE == 'demo':
    from demo import make_demo
    make_demo(RAW)
frames, hashes = load(RAW)
display(pd.DataFrame([{'table': k, 'rows': len(v), 'columns': len(v.columns), 'missing_cells': int(v.isna().sum().sum())} for k,v in frames.items()]))
for name, df in frames.items():
    print(name, df.dtypes.astype(str).to_dict())'''),md('## Data quality and safe joins\nThe raw order grain must be unique. Review duplicates are expected: latest valid answer wins. Payments are aggregated before merging. Unknown estimated dates do not count as on-time.'),code('''orders_raw=frames['orders']
display(orders_raw.filter(regex='date|timestamp|_at$').isna().sum().rename('missing'))
print('Duplicate order IDs:', orders_raw.order_id.duplicated().sum())
print('Extra review rows:',frames['order_reviews'].order_id.duplicated().sum())
print('Extra payment rows:',frames['order_payments'].order_id.duplicated().sum())
print('Delivered status but missing actual date:',((orders_raw.order_status=='delivered') & orders_raw.order_delivered_customer_date.isna()).sum())'''),md('## Build order and item facts in SQL; independently cross-check with Pandas\nThe SQL logic lives in `sql/00_model.sql`. `pandas_orders` separately aggregates and joins to one row per order. The pipeline asserts reconciliation.'),code('''orders, items = run(RAW, OUT, MODE)
independent = pandas_orders(frames)
assert independent.order_id.is_unique and orders.order_id.is_unique
print('Clean order rows:', len(orders), '| Item rows:', len(items))
display(orders[['order_id','delivery_days','is_late','delay_days','review_score','revenue','payment_total','revenue_at_risk']].head())'''),md('## Delivery duration distribution'),code('''ax=orders.delivery_days.dropna().plot.hist(bins=30, title='Actual delivery duration (days)'); ax.set_xlabel('Days'); plt.show()
print(f"Median {orders.delivery_days.median():.2f} days; 90th percentile {orders.delivery_days.quantile(.9):.2f} days. The tail indicates where service can be investigated.")'''),md('## Monthly late-rate trend'),code('''monthly=orders.groupby('purchase_month').agg(orders=('order_id','size'),known=('is_late','count'),late_rate=('is_late','mean'))
ax=monthly.late_rate.mul(100).plot(marker='o',title='Late rate by purchase month'); ax.set_ylabel('Late %'); plt.tight_layout(); plt.show()
print('Overall late rate:',f'{orders.is_late.mean():.2%}', '| Highest observed month:',monthly.late_rate.idxmax(), '| Review partial months and counts before inferring seasonality.')'''),md('## Exports\nThe run creates `clean_orders.csv`, `clean_items.csv`, `seller_orders.csv`, `seller_scorecard.csv`, the SQLite database, all 18 query CSVs and a validation record. Item revenue and order revenue reconcile.')]
nb2=[md('# 02 | Delay versus customer reviews\nOrder-level analysis and seller/category exposure. Demo results are never evidence about Olist.'),code(setup),code('''assert (OUT/'clean_orders.csv').exists(), 'Run notebook 01 or pipeline first'
o=pd.read_csv(OUT/'clean_orders.csv'); i=pd.read_csv(OUT/'clean_items.csv'); s=pd.read_csv(OUT/'seller_scorecard.csv')
validation=json.loads((OUT/'validation.json').read_text()); assert validation['mode']==MODE
bucket_order=['On time','1-3','4-7','8-14','15+','Unknown']'''),md('## Review score by delay bucket'),code('''bucket=o.groupby('delay_bucket').review_score.agg(['count','mean']).reindex(bucket_order).dropna(how='all'); display(bucket)
bucket['mean'].plot.bar(title='Mean review score by delay bucket',ylim=(0,5)); plt.ylabel('Review / 5'); plt.tight_layout(); plt.show()
comparison=o.groupby('is_late').review_score.mean(); print(f'On-time vs late difference: {comparison.get(0,float("nan"))-comparison.get(1,float("nan")):.2f} points. Check bucket sample sizes and do not infer causality.')'''),md('## Customer state'),code('''states=o.groupby('customer_state').is_late.agg(['count','sum','mean']).sort_values('mean',ascending=False);display(states)
states['mean'].head(12).mul(100).plot.bar(title='Highest observed state late rates');plt.ylabel('Late %');plt.tight_layout();plt.show()
print('Highest observed state:',states.index[0], '| Compare volume before prioritising.')'''),md('## Categories: deduplicate order/category pairs; allocate item revenue only'),code('''co=i.groupby(['category','order_id']).agg(is_late=('is_late','max'),review_score=('review_score','max'),revenue=('revenue','sum'),exposure=('revenue_at_risk','sum')).reset_index()
category=co.groupby('category').agg(orders=('order_id','size'),late_rate=('is_late','mean'),avg_review=('review_score','mean'),revenue=('revenue','sum'),exposure=('exposure','sum')).sort_values('late_rate',ascending=False);display(category.head(12))
category.late_rate.head(10).sort_values().mul(100).plot.barh(title='Category late rate');plt.xlabel('Late %');plt.tight_layout();plt.show()
print('Highest observed category:',category.index[0], '| Multi-category orders count once per category; category counts are not additive.')'''),md('## Seller scorecard & threshold sensitivity'),code('''for threshold in (30,50):
    top=s[s.known_orders>=threshold].sort_values(['late_rate','known_orders','seller_id'],ascending=[False,False,True]).head(10)
    print('Threshold:',threshold,'| Eligible:',(s.known_orders>=threshold).sum());display(top)
print('Top 10 overlap:',validation['top10_overlap'],'| Distinct late-order reach:',f"{validation['top10_late_order_share']:.1%}")
s.to_csv(OUT/'seller_scorecard.csv',index=False)
print('Seller association does not identify the party responsible for delay.')'''),md('## Correlation and revenue exposure'),code('''late=o[o.is_late.eq(1)].dropna(subset=['delay_days','review_score']); corr=late.delay_days.corr(late.review_score)
plt.scatter(late.delay_days,late.review_score,alpha=.25);plt.xlabel('Days beyond estimate');plt.ylabel('Review score');plt.title('Late orders only');plt.show()
print(f'Late-only Pearson r={corr:.3f}; association is not causation.')
print(f'Exposure = R$ {o.revenue_at_risk.sum():,.2f}; not proven lost revenue.')
assert abs(o.revenue_at_risk.sum()-i.revenue_at_risk.sum())<.01'''),md('## Conclusions\nUse late rates, volume, review differences and exposure jointly. Investigate estimates and carrier handoffs before penalizing sellers. Historical Brazilian data does not establish current performance.')]
for name,cells in [('01_cleaning_eda',nb1),('02_delay_vs_reviews',nb2)]:
    nb=n.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}});n.write(nb,target/f'{name}.ipynb')
