"""Deterministic synthetic fixture; never use its results as Olist evidence."""
from pathlib import Path
import numpy as np
import pandas as pd

def make_demo(path):
    path=Path(path); path.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(42)
    states=['SP','RJ','MG','BA','PR','RS','PE','CE']; cats=['health_beauty','bed_bath_table','sports_leisure','computers_accessories','furniture_decor','watches_gifts','housewares','toys']
    n=1200; ids=[f'DEMO-O{i:05}' for i in range(n)]; cs=[f'DEMO-C{i:05}' for i in range(n)]
    sellers=pd.DataFrame({'seller_id':[f'DEMO-S{i:02}' for i in range(24)],'seller_state':rng.choice(states,24),'seller_city':'Demo city'})
    products=pd.DataFrame({'product_id':[f'DEMO-P{i:03}' for i in range(80)],'product_category_name':rng.choice(cats+['untranslated'],80)})
    customers=pd.DataFrame({'customer_id':cs,'customer_unique_id':[f'DEMO-U{i%1050:05}' for i in range(n)],'customer_state':rng.choice(states,n,p=[.38,.17,.13,.08,.07,.07,.05,.05]),'customer_city':'Demo city'})
    orders=[]; items=[]; reviews=[]; payments=[]
    for i,(oid,cid) in enumerate(zip(ids,cs)):
        p=pd.Timestamp('2016-09-01')+pd.Timedelta(days=int(rng.integers(0,730)),hours=10)
        s=int(rng.integers(24)); state=customers.customer_state.iloc[i]; prob=.07+.17*(s<4)+.07*(state in ['BA','CE'])+.04*(p.month==11)
        late=rng.random()<prob; est=(p+pd.Timedelta(days=int(rng.integers(10,24)))).normalize()
        d=est+pd.Timedelta(days=int(rng.integers(1,19)) if late else -int(rng.integers(1,9)),hours=13)
        if i%101==0: d=est+pd.Timedelta(hours=14) # same-date timestamp edge
        if d<p: d=p+pd.Timedelta(days=1)
        status='canceled' if i%71==0 else 'delivered'; delivered=None if status!='delivered' or i%199==0 else d; estimate=None if i%307==0 else est
        orders.append([oid,cid,status,p,p+pd.Timedelta(minutes=30),p+pd.Timedelta(days=2),delivered,estimate])
        total=0
        for j in range(1,1+(2 if i%5==0 else 1)):
            sid=s if j==1 or i%10 else (s+1)%24; price=round(float(rng.uniform(15,350)),2); freight=round(float(rng.uniform(5,55)),2); total+=price+freight
            items.append([oid,j,products.product_id.iloc[int(rng.integers(80))],sellers.seller_id.iloc[sid],p+pd.Timedelta(days=3),price,freight])
        split=round(total*.4,2) if i%7==0 else 0; payments.append([oid,1,'credit_card',1,round(total-split,2)])
        if split: payments.append([oid,2,'voucher',1,split])
        if i%31:
            score=int(np.clip(round(rng.normal(2.65 if d>est else 4.45,.85)),1,5)); reviews.append([f'DEMO-R{i:05}',oid,score,d.normalize(),d+pd.Timedelta(days=1)])
            if i%37==0: reviews.append([f'DEMO-X{i:05}',oid,max(1,score-1),d.normalize(),d+pd.Timedelta(days=2)])
    frames={'orders':pd.DataFrame(orders,columns=['order_id','customer_id','order_status','order_purchase_timestamp','order_approved_at','order_delivered_carrier_date','order_delivered_customer_date','order_estimated_delivery_date']), 'order_items':pd.DataFrame(items,columns=['order_id','order_item_id','product_id','seller_id','shipping_limit_date','price','freight_value']), 'order_reviews':pd.DataFrame(reviews,columns=['review_id','order_id','review_score','review_creation_date','review_answer_timestamp']), 'order_payments':pd.DataFrame(payments,columns=['order_id','payment_sequential','payment_type','payment_installments','payment_value']), 'customers':customers,'sellers':sellers,'products':products,'category_name_translation':pd.DataFrame({'product_category_name':cats,'product_category_name_english':cats})}
    for k,v in frames.items(): v.to_csv(path/('product_category_name_translation.csv' if k=='category_name_translation' else f'olist_{k}_dataset.csv'),index=False)
