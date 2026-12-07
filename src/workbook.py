"""Generate Excel workbook with native PivotTables, formula scorecard and charts."""
from pathlib import Path
import argparse, json, math
import pandas as pd
from artifact_tool import Workbook, SpreadsheetFile
ROOT=Path(__file__).resolve().parents[1]

def build(mode):
    out=ROOT/'outputs'/mode; q=lambda n:pd.read_csv(next((out/'queries').glob(f'{n:02}_*.csv'))); o=pd.read_csv(out/'clean_orders.csv'); se=pd.read_csv(out/'seller_orders.csv'); it=pd.read_csv(out/'clean_items.csv'); sc=q(13); k=q(5).iloc[0]
    w=Workbook.create(); read=w.worksheets.add('README'); data=w.worksheets.add('Clean_Data'); piv=w.worksheets.add('Pivots'); score=w.worksheets.add('Seller_Scorecard'); summary=w.worksheets.add('Summary'); cat=w.worksheets.add('Category_Data'); sd=w.worksheets.add('Seller_Data')
    def put(sh,df,row=0,col=0):
        vals=df.astype(object).where(pd.notna(df),None).values.tolist(); sh.get_range_by_indexes(row,col,1,len(df.columns)).values=[list(df.columns)];
        for start in range(0,len(vals),5000):
            chunk=vals[start:start+5000]; sh.get_range_by_indexes(row+1+start,col,len(chunk),len(df.columns)).values=chunk
        h=sh.get_range_by_indexes(row,col,1,len(df.columns)); h.format={'fill':'#14243E','font':{'bold':True,'color':'#FFFFFF'},'row_height':25}; sh.get_range_by_indexes(row,col,max(2,len(df)+1),len(df.columns)).format.column_width=17
    label='SYNTHETIC DEMO — NOT OLIST RESULTS' if mode=='demo' else 'OLIST | Historical data 2016–2018'
    read.get_range('A1:B1').values=[['Delivery Promise Audit',label]]; read.get_range('A1:B1').format={'fill':'#14243E','font':{'bold':True,'color':'#FFFFFF'},'row_height':28}; read.get_range('A2:B12').values=[['Source','https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce'],['Mode',mode],['Scope','Delivered with valid delivered timestamp. Unknown estimates excluded from rates.'],['Late rule','Actual timestamp strictly greater than estimated timestamp.'],['Revenue','Item price + freight, BRL. Payments separately aggregated.'],['Exposure','Late and review <=2; exposure is not lost revenue.'],['Reviews','Latest valid answer, then creation date, ID and score.'],['Seller threshold','30 known-status orders; sensitivity 50.'],['Grain','Clean_Data order; Seller_Data seller-order; Category_Data category-order.'],['Pivots','Native pivot tables. Refresh All after edits; rebuild for new rows.'],['Scorecard','COUNTIFS/SUMIFS on unique seller-order rows.']]; read.get_range('A:A').format.column_width=24; read.get_range('B:B').format.column_width=85; read.get_range('B2:B12').format.wrap_text=True; read.get_range('A2:B12').format.row_height=30
    od=o[['order_id','purchase_date','purchase_month','customer_state','is_late','delay_bucket','delivery_days','estimated_days','review_score','revenue','revenue_at_risk','payment_total']].copy(); od['known']=od.is_late.notna().astype(int); od['late_flag']=od.is_late.fillna(0); od['reviewed']=od.review_score.notna().astype(int)
    cd=it.groupby(['category','order_id'],dropna=False).agg(is_late=('is_late','max'),review_score=('review_score','max'),revenue=('revenue','sum'),revenue_at_risk=('revenue_at_risk','sum')).reset_index(); cd['known']=cd.is_late.notna().astype(int); cd['late_flag']=cd.is_late.fillna(0)
    se['known']=se.is_late.notna().astype(int); se['late_flag']=se.is_late.fillna(0); se['reviewed']=se.review_score.notna().astype(int)
    put(data,od);put(cat,cd);put(sd,se)
    for sh in [data,cat,sd]: sh.freeze_panes.freeze_rows(1);sh.get_range('A:A').format.column_width=36
    data.get_range('B:C').format.column_width=17; data.get_range('F:F').format.column_width=18; data.get_range('G:L').set_number_format('#,##0.00'); cat.get_range('D:F').set_number_format('#,##0.00');sd.get_range('E:G').set_number_format('#,##0.00')
    piv.get_range('A1:L1').merge();piv.get_range('A1').values=[[label+' | Native PivotTables']];piv.get_range('A1:L1').format={'fill':'#14243E','font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
    def pivot(name,source,df,where,rowfield,fields):
        pt=piv.pivot_tables.add(name,source.get_range_by_indexes(0,0,len(df)+1,len(df.columns)),piv.get_range(where)); pt.row_hierarchies.add(pt.hierarchies.get_item(rowfield))
        for fld,agg,form in fields:
            h=pt.data_hierarchies.add(pt.hierarchies.get_item(fld)); h.summarize_by=agg; h.number_format=form
        pt.refresh_on_open=True
    pivot('StateLate',data,od,'A3','customer_state',[('is_late','Average','0.0%'),('known','Sum','0'),('late_flag','Sum','0')]);pivot('BucketReviews',data,od,'F3','delay_bucket',[('review_score','Average','0.00'),('reviewed','Sum','0')]);pivot('MonthlyTrend',data,od,'J3','purchase_month',[('is_late','Average','0.0%'),('known','Sum','0')]);pivot('CategoryPerformance',cat,cd,'N3','category',[('is_late','Average','0.0%'),('review_score','Average','0.00'),('revenue','Sum','#,##0.00')]);piv.get_range('A:Q').format.column_width=19;piv.get_range('N:N').format.column_width=30
    n=len(se)+1; rows=len(sc)+1; score.get_range(f'A1:I{rows}').values=[['seller_id','seller_state','orders','known_orders','late_orders','late_rate','avg_review','revenue','watchlist']]+[[x.seller_id,x.seller_state,None,None,None,None,None,None,None] for x in sc.itertuples()];score.get_range('A1:I1').format={'fill':'#14243E','font':{'bold':True,'color':'#FFFFFF'},'row_height':25};score.get_range('A:I').format.column_width=17;score.get_range('A:A').format.column_width=36;score.get_range('K1:L3').values=[['Parameters','Value'],['Min known orders',30],['Late-rate trigger',float(k.late_rate*1.5)]];score.get_range('L3').set_number_format('0.0%');score.get_range('K:K').format.column_width=22
    fr=[]
    for r in range(2,rows+1):
        key=f'$A{r}'; base=f'Seller_Data!$A$2:$A${n}'; fr.append([f'=COUNTIFS({base},{key})',f'=SUMIFS(Seller_Data!$H$2:$H${n},{base},{key})',f'=SUMIFS(Seller_Data!$I$2:$I${n},{base},{key})',f'=IF(D{r}=0,"",E{r}/D{r})',f'=IFERROR(SUMIFS(Seller_Data!$E$2:$E${n},{base},{key})/SUMIFS(Seller_Data!$J$2:$J${n},{base},{key}),"")',f'=SUMIFS(Seller_Data!$F$2:$F${n},{base},{key})',f'=IF(AND(D{r}>=$L$2,F{r}>$L$3),"WATCH","-")'])
    score.get_range(f'C2:I{rows}').formulas=fr;score.get_range(f'F2:F{rows}').set_number_format('0.0%');score.get_range(f'G2:H{rows}').set_number_format('#,##0.00');score.get_range(f'I2:I{rows}').conditional_formats.add_custom('=I2="WATCH"',{'fill':'#FCE1DD','font':{'color':'#B42318','bold':True}});score.freeze_panes.freeze_rows(1)
    summary.get_range('A1:L1').merge();summary.get_range('A1').values=[['DELIVERY PROMISE AUDIT | '+label]];summary.get_range('A1:L1').format={'fill':'#14243E','font':{'bold':True,'color':'#FFFFFF','size':16},'row_height':32};summary.get_range('A:L').format.column_width=16
    end=len(od)+1; summary.get_range('A3:F3').values=[['Delivered orders','Revenue BRL','On-time rate','Late rate','Avg review','Exposure BRL']];summary.get_range('A3:F3').format={'fill':'#DCEEF0','font':{'bold':True,'color':'#14243E'},'row_height':24};summary.get_range('A4:F4').formulas=[[f'=COUNTA(Clean_Data!A2:A{end})',f'=SUM(Clean_Data!J2:J{end})',f'=IFERROR(1-SUM(Clean_Data!N2:N{end})/SUM(Clean_Data!M2:M{end}),0)',f'=IFERROR(SUM(Clean_Data!N2:N{end})/SUM(Clean_Data!M2:M{end}),0)',f'=AVERAGE(Clean_Data!I2:I{end})',f'=SUM(Clean_Data!K2:K{end})']];summary.get_range('A4:F4').format={'font':{'bold':True,'color':'#007E87','size':17},'row_height':34};summary.get_range('B4').set_number_format('#,##0.00');summary.get_range('C4:D4').set_number_format('0.0%');summary.get_range('E4:F4').set_number_format('#,##0.00');summary.get_range('A6').values=[['Charts use SQL summary extracts; rerun build to refresh them.']]
    for n,qnum,cols,kind,position,title in [(0,6,['purchase_month','late_rate'],'line',('A8','G23'),'Monthly late rate'),(1,7,['customer_state','late_rate'],'bar',('H8','N23'),'Late rate by state'),(2,9,['delay_bucket','avg_review'],'bar',('A24','G39'),'Review by delay bucket'),(3,18,['category','revenue_at_risk'],'bar',('H24','N39'),'Category revenue exposure')]:
        t=q(qnum)[cols].head(30); put(summary,t,42,n*3); source=summary.get_range_by_indexes(42,n*3,len(t)+1,2); chart=summary.charts.add(kind,source);chart.title_text=title;chart.has_legend=False;chart.set_position(*position)
        if 'rate' in cols[1]: chart.y_axis.number_format_code='0%'
    print(w.inspect({'kind':'table','range':'Summary!A3:F4','include':'values,formulas','table_max_rows':2,'table_max_cols':6}).ndjson)
    target=ROOT/'excel'/f'olist_audit_{mode}.xlsx'; SpreadsheetFile.export_xlsx(w).save(str(target)); print(target)
    try: w.render({'sheet_name':'Summary','range':'A1:N39','scale':1}).save(str(out/'excel_preview.png'))
    except Exception as e: print('Preview unavailable:',e)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--mode',choices=['demo','real'],default='demo');build(a.parse_args().mode)
