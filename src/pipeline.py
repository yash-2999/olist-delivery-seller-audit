"""Load raw CSVs, execute the SQL audit and cross-check via independent Pandas logic."""
from pathlib import Path
import argparse, sqlite3, json, hashlib
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TABLES=['orders','order_items','order_reviews','order_payments','customers','sellers','products','category_name_translation']
KEYS={'orders':['order_id'],'order_items':['order_id','order_item_id'],'customers':['customer_id'],'sellers':['seller_id'],'products':['product_id'],'category_name_translation':['product_category_name']}

def load(raw):
    frames={}; hashes={}
    for t in TABLES:
        name='product_category_name_translation.csv' if t=='category_name_translation' else f'olist_{t}_dataset.csv'; p=Path(raw)/name
        if not p.exists(): raise FileNotFoundError(f'Missing {p}; see data/README.md')
        hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest(); df=pd.read_csv(p,low_memory=False)
        for col in df.columns:
            if col.endswith(('_date','_timestamp','_at')):
                df[col]=pd.to_datetime(df[col],errors='coerce',format='mixed') if int(pd.__version__.split('.')[0])>=2 else pd.to_datetime(df[col],errors='coerce')
                df[col]=df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
        if t in KEYS and (df.duplicated(KEYS[t]).any() or df[KEYS[t]].isna().any().any()): raise ValueError(f'Invalid key in {t}')
        frames[t]=df
    return frames,hashes

def pandas_orders(f):
    o=f['orders'].copy(); d=pd.to_datetime(o.order_delivered_customer_date); o=o[o.order_status.eq('delivered') & d.notna()].copy()
    o=o.merge(f['customers'][['customer_id','customer_state']],on='customer_id',how='left',validate='many_to_one')
    r=f['order_reviews'].query('1<=review_score<=5').sort_values(['review_answer_timestamp','review_creation_date','review_id','review_score'],ascending=False,na_position='last').drop_duplicates('order_id')
    i=f['order_items'].assign(revenue=lambda x:x.price+x.freight_value).groupby('order_id').revenue.sum().round(2); p=f['order_payments'].groupby('order_id').payment_value.sum().round(2)
    o=o.merge(r[['order_id','review_score']],on='order_id',how='left',validate='one_to_one').join(i,on='order_id').join(p.rename('payment_total'),on='order_id')
    d=pd.to_datetime(o.order_delivered_customer_date); e=pd.to_datetime(o.order_estimated_delivery_date); purchase=pd.to_datetime(o.order_purchase_timestamp)
    o['delivery_days']=(d-purchase).dt.total_seconds()/86400; o['is_late']=(d>e).astype(float).where(e.notna()); o['delay_days']=((d-e).dt.total_seconds()/86400).where(o.is_late.eq(1)); o['revenue_at_risk']=o.revenue.where(o.is_late.eq(1)&o.review_score.le(2),0)
    return o

def run(raw, out, mode):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); (out/'queries').mkdir(exist_ok=True)
    f,hashes=load(raw)
    if mode=='real' and f['orders'].order_id.astype(str).str.startswith('DEMO-').any(): raise ValueError('Synthetic input cannot be called real')
    if mode=='demo' and not f['orders'].order_id.astype(str).str.startswith('DEMO-').all(): raise ValueError('Demo mode requires demo input')
    db=out/'olist.sqlite'; db.unlink(missing_ok=True)
    with sqlite3.connect(db) as c:
        for t,df in f.items(): df.to_sql(t,c,index=False,if_exists='replace')
        for t,cols in KEYS.items(): c.execute(f'CREATE UNIQUE INDEX idx_{t} ON {t}({",".join(cols)})')
        for t in ['order_reviews','order_payments']: c.execute(f'CREATE INDEX idx_{t} ON {t}(order_id)')
        c.executescript((ROOT/'sql/00_model.sql').read_text())
        # Materialize views once for fast repeatable downstream queries; originals remain views in the model script.
        for v in ['fact_orders','fact_items','seller_orders','category_orders','seller_scorecard']:
            c.execute(f'CREATE TABLE tmp_{v} AS SELECT * FROM {v}'); c.execute(f'DROP VIEW {v}'); c.execute(f'CREATE TABLE {v} AS SELECT * FROM tmp_{v}'); c.execute(f'DROP TABLE tmp_{v}')
            if v in ['fact_orders','fact_items','seller_orders','category_orders']: c.execute(f'CREATE INDEX idx_{v}_order ON {v}(order_id)')
        for p in sorted((ROOT/'sql').glob('[0-9][0-9]_*.sql')):
            if p.name.startswith('00'): continue
            pd.read_sql_query(p.read_text(),c).to_csv(out/'queries'/f'{p.stem}.csv',index=False)
        orders=pd.read_sql_query('SELECT * FROM fact_orders',c); items=pd.read_sql_query('SELECT * FROM fact_items',c); seller=pd.read_sql_query('SELECT * FROM seller_orders',c); score=pd.read_sql_query('SELECT * FROM seller_scorecard',c)
        independent=pandas_orders(f).set_index('order_id').sort_index(); actual=orders.set_index('order_id').sort_index()
        assert actual.index.equals(independent.index) and actual.index.is_unique
        for col in ['is_late','delivery_days','delay_days','review_score','revenue','payment_total','revenue_at_risk']:
            np.testing.assert_allclose(actual[col].astype(float),independent[col].astype(float),atol=1e-5,equal_nan=True)
        assert abs(items.revenue.sum()-orders.revenue.sum())<.01 and abs(items.revenue_at_risk.sum()-orders.revenue_at_risk.sum())<.01
        top=[]
        for n in (30,50):
            eligible=score[score.known_orders>=n].sort_values(['late_rate','known_orders','seller_id'],ascending=[False,False,True]).head(10)
            top.append({'threshold':n,'eligible_sellers':int((score.known_orders>=n).sum()),'top10':eligible.seller_id.tolist()})
        late=orders.loc[orders.is_late.eq(1),'order_id']; touched=items[items.seller_id.isin(top[0]['top10']) & items.is_late.eq(1)].order_id.nunique()
        validation={'mode':mode,'rows':{k:len(v) for k,v in f.items()},'sha256':hashes,'checks':['SQL/Pandas order IDs and seven metrics match','one row per order','item and order revenue reconcile','item and order exposure reconcile','all 18 queries executed'],'threshold_sensitivity':top,'top10_overlap':len(set(top[0]['top10'])&set(top[1]['top10'])),'top10_late_order_share':touched/len(late) if len(late) else None,'late_orders_touched_by_top10':int(touched),'total_late_orders':len(late)}
    for name,df in [('clean_orders',orders),('clean_items',items),('seller_orders',seller),('seller_scorecard',score)]: df.to_csv(out/f'{name}.csv',index=False)
    (out/'validation.json').write_text(json.dumps(validation,indent=2)); print(json.dumps({k:v for k,v in validation.items() if k!='sha256'},indent=2)); return orders,items

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--demo',action='store_true'); a.add_argument('--raw',type=Path,default=ROOT/'data/raw'); a.add_argument('--out',type=Path); args=a.parse_args(); mode='demo' if args.demo else 'real'; raw=args.raw
    if args.demo:
        from demo import make_demo
        raw=ROOT/'data/demo'; make_demo(raw)
    run(raw,args.out or ROOT/'outputs'/mode,mode)
