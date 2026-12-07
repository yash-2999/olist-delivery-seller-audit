"""Author a PBIP/PBIR source draft. Desktop validation and Save As PBIX are required."""
from pathlib import Path
import json, argparse, hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
BASE='https://developer.microsoft.com/json-schemas/fabric/'
def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,indent=2),encoding='utf-8')
def ident(s):return hashlib.sha1(s.encode()).hexdigest()[:20]
def build(mode):
    out=ROOT/'outputs'/mode; base=ROOT/'powerbi'/mode; rp=base/'DeliveryAudit.Report'; sm=base/'DeliveryAudit.SemanticModel'; dp=rp/'definition'; prefix=BASE+'item/report/definition/'
    orders=pd.read_csv(out/'clean_orders.csv'); dates=pd.date_range(pd.to_datetime(orders.purchase_date).min(),pd.to_datetime(orders.purchase_date).max()); pd.DataFrame({'date':dates.strftime('%Y-%m-%d'),'year':dates.year,'month':dates.strftime('%Y-%m')}).to_csv(out/'date_dim.csv',index=False)
    write(base/'DeliveryAudit.pbip',{'$schema':BASE+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'DeliveryAudit.Report'}}],'settings':{'enableAutoRecovery':True}})
    write(rp/'definition.pbir',{'$schema':BASE+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../DeliveryAudit.SemanticModel'}}})
    write(sm/'definition.pbism',{'$schema':BASE+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'1.0','settings':{}})
    write(dp/'version.json',{'$schema':prefix+'versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    write(dp/'report.json',{'$schema':prefix+'report/3.0.0/schema.json','themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':{'visual':'1.8.95','report':'2.0.95','page':'1.3.95'},'type':'SharedResources'}},'filterConfig':{'filters':[]},'settings':{'useEnhancedTooltips':True}})
    # Explicit M column types; all paths regenerated from the user's extracted project directory.
    order_fields={'order_id':'string','purchase_date':'dateTime','purchase_month':'string','customer_state':'string','customer_city':'string','delivery_days':'double','estimated_days':'double','signed_delay_days':'double','is_late':'int64','calendar_late':'int64','review_score':'int64','revenue':'double','payment_total':'double','delay_days':'double','delay_bucket':'string','revenue_at_risk':'double'}
    item_fields={'order_id':'string','purchase_date':'dateTime','seller_id':'string','seller_state':'string','category':'string','is_late':'int64','review_score':'int64','revenue':'double','revenue_at_risk':'double'}
    date_fields={'date':'dateTime','year':'int64','month':'string'}
    def table(name,file,fields,measures):
        types={'string':'type text','dateTime':'type date','double':'type number','int64':'Int64.Type'}; p=str((out/file).resolve()).replace('"','""'); cols=', '.join('"'+f+'"' for f in fields); transform=', '.join('{"'+f+'", '+types[t]+'}' for f,t in fields.items())
        m=['let',f'    Source = Csv.Document(File.Contents("{p}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',f'    Selected = Table.SelectColumns(Headers, {{{cols}}}),',f'    Typed = Table.TransformColumnTypes(Selected, {{{transform}}}, "en-US")','in','    Typed']
        columns=[{'name':f,'dataType':t,'sourceColumn':f,'summarizeBy':'none',**({'formatString':'yyyy-MM-dd'} if t=='dateTime' else {})} for f,t in fields.items()]
        return {'name':name,'columns':columns,'measures':[{'name':k,'expression':e,'formatString':fmt} for k,(e,fmt) in measures.items()],'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':m}}]}
    n='#,##0'; dec='0.00'; money='"R$ "#,##0.00'; pct='0.0%'
    om={'Delivered Orders':('COUNTROWS(Orders)',n),'Known Orders':('COUNT(Orders[is_late])',n),'Late Orders':('CALCULATE(COUNTROWS(Orders), Orders[is_late] = 1)',n),'Late Rate':('DIVIDE([Late Orders], [Known Orders])',pct),'On-Time Rate':('DIVIDE(CALCULATE(COUNTROWS(Orders), Orders[is_late] == 0), [Known Orders])',pct),'Revenue':('SUM(Orders[revenue])',money),'Avg Review':('AVERAGE(Orders[review_score])',dec),'Avg Delivery Days':('AVERAGE(Orders[delivery_days])',dec),'Avg Estimated Days':('AVERAGEX(FILTER(Orders, NOT ISBLANK(Orders[estimated_days]) && NOT ISBLANK(Orders[delivery_days])), Orders[estimated_days])',dec),'Comparable Actual Days':('AVERAGEX(FILTER(Orders, NOT ISBLANK(Orders[estimated_days]) && NOT ISBLANK(Orders[delivery_days])), Orders[delivery_days])',dec),'Revenue at Risk':('SUM(Orders[revenue_at_risk])',money),'Reviewed Orders':('COUNT(Orders[review_score])',n)}
    im={'Linked Orders':('DISTINCTCOUNT(Items[order_id])',n),'Linked Known Orders':('CALCULATE(DISTINCTCOUNT(Items[order_id]), NOT ISBLANK(Items[is_late]))',n),'Linked Late Orders':('CALCULATE(DISTINCTCOUNT(Items[order_id]), Items[is_late] = 1)',n),'Linked Late Rate':('DIVIDE([Linked Late Orders], [Linked Known Orders])',pct),'Linked Avg Review':('AVERAGEX(VALUES(Items[order_id]), CALCULATE(MAX(Items[review_score])))',dec),'Allocated Revenue':('SUM(Items[revenue])',money),'Allocated Exposure':('SUM(Items[revenue_at_risk])',money),'Eligible Late Rate':('IF([Linked Known Orders] >= 30, [Linked Late Rate])',pct)}
    tables=[table('Orders','clean_orders.csv',order_fields,om),table('Items','clean_items.csv',item_fields,im),table('Date','date_dim.csv',date_fields,{})]; tables[-1]['dataCategory']='Time';tables[-1]['columns'][0]['isKey']=True
    rel=[{'name':'Date_Orders','fromTable':'Orders','fromColumn':'purchase_date','toTable':'Date','toColumn':'date','crossFilteringBehavior':'oneDirection'},{'name':'Orders_Items','fromTable':'Items','fromColumn':'order_id','toTable':'Orders','toColumn':'order_id','crossFilteringBehavior':'oneDirection'}]
    write(sm/'model.bim',{'name':'DeliveryAudit','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','tables':tables,'relationships':rel}})
    (base/'DAX_measures.txt').write_text('\n\n'.join(f'{k} = {v[0]}' for group in [om,im] for k,v in group.items()),encoding='utf-8')
    (base/'Power_Query_M.txt').write_text('\n\n'.join(t['name']+'\n'+'\n'.join(t['partitions'][0]['source']['expression']) for t in tables),encoding='utf-8')
    def col(t,p):return ('Column',t,p)
    def measure(t,p):return ('Measure',t,p)
    def proj(f): typ,t,p=f;return {'field':{typ:{'Expression':{'SourceRef':{'Entity':t}},'Property':p}},'queryRef':t+'.'+p,'nativeQueryRef':p,'active':True}
    O=lambda x:measure('Orders',x);I=lambda x:measure('Items',x);C=lambda x:col('Orders',x);IC=lambda x:col('Items',x);D=lambda x:col('Date',x)
    pages=[]
    def page(title,cards,charts,slicers=[]):
        key=ident(title);pages.append(key);path=dp/'pages'/key; display=('DEMO | ' if mode=='demo' else '')+title;write(path/'page.json',{'$schema':prefix+'page/2.0.0/schema.json','name':key,'displayName':display,'displayOption':'FitToPage','height':720,'width':1280})
        count=0
        def visual(title,typ,roles,x,y,w,h):
            nonlocal count
            name=ident(key+str(count)); count+=1; vis={'visualType':typ,'query':{'queryState':{r:{'projections':[proj(f) for f in fs]} for r,fs in roles.items()}},'visualContainerObjects':{'title':[{'properties':{'text':{'expr':{'Literal':{'Value':"'"+title.replace("'","''")+"'"}}}}}]},'drillFilterOtherVisuals':True};write(path/'visuals'/name/'visual.json',{'$schema':prefix+'visualContainer/2.7.0/schema.json','name':name,'position':{'x':x,'y':y,'z':count*100,'width':w,'height':h,'tabOrder':count},'visual':vis})
        for j,(name,f) in enumerate(cards): width=int(1240/len(cards));visual(name,'card',{'Values':[f]},20+j*width,15,width-10,100)
        for j,(name,f) in enumerate(slicers):visual(name,'slicer',{'Values':[f]},20+j*240,125,225,70)
        y0=205 if slicers else 130; height=int((700-y0)/2)-8
        for j,(title,typ,roles) in enumerate(charts):visual(title,typ,roles,20+(j%2)*630,y0+(j//2)*(height+10),610,height)
    def chart(title,typ,category,*measures):return (title,typ,{'Category':[category],'Y':list(measures)})
    page('Overview',[(x,O(x)) for x in ['Delivered Orders','Revenue','On-Time Rate','Avg Delivery Days','Avg Review']],[chart('Orders by month','lineChart',D('month'),O('Delivered Orders')),chart('Late rate by month','lineChart',D('month'),O('Late Rate')),chart('Revenue by month','lineChart',D('month'),O('Revenue')),chart('Orders by delay bucket','clusteredColumnChart',C('delay_bucket'),O('Delivered Orders'))],[('Year',D('year')),('Customer state',C('customer_state'))])
    page('Delivery performance',[(x,O(x)) for x in ['Late Orders','Late Rate','Avg Delivery Days']],[chart('Late rate by state','clusteredBarChart',C('customer_state'),O('Late Rate')),chart('Actual vs estimated','clusteredColumnChart',C('customer_state'),O('Comparable Actual Days'),O('Avg Estimated Days')),chart('Late rate over time','lineChart',D('month'),O('Late Rate')),chart('Delay buckets','clusteredColumnChart',C('delay_bucket'),O('Delivered Orders'))],[('Year',D('year')),('Customer state',C('customer_state'))])
    page('Seller and category scorecard',[(x,I(x)) for x in ['Linked Orders','Linked Late Orders','Linked Late Rate','Allocated Revenue']],[('Seller scorecard','tableEx',{'Values':[IC('seller_id'),IC('seller_state'),I('Linked Known Orders'),I('Eligible Late Rate'),I('Linked Avg Review'),I('Allocated Revenue')]}),chart('Category late rate','clusteredBarChart',IC('category'),I('Linked Late Rate')),chart('Category review','clusteredBarChart',IC('category'),I('Linked Avg Review')),chart('Category revenue','clusteredBarChart',IC('category'),I('Allocated Revenue'))],[('Year',D('year')),('Seller state',IC('seller_state')),('Category',IC('category'))])
    page('Customer impact',[(x,O(x)) for x in ['Revenue at Risk','Avg Review','Reviewed Orders']],[chart('Review by delay bucket','clusteredColumnChart',C('delay_bucket'),O('Avg Review')),('Review distribution','clusteredColumnChart',{'Category':[C('delay_bucket')],'Series':[C('review_score')],'Y':[O('Reviewed Orders')]}),chart('Exposure by state','clusteredBarChart',C('customer_state'),O('Revenue at Risk')),chart('Exposure by category','clusteredBarChart',IC('category'),I('Allocated Exposure'))],[('Year',D('year')),('Customer state',C('customer_state'))])
    write(dp/'pages'/'pages.json',{'$schema':prefix+'pagesMetadata/1.0.0/schema.json','pageOrder':pages,'activePageName':pages[0]}); print('PBIP source draft:',base)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--mode',choices=['demo','real'],default='demo');build(a.parse_args().mode)
