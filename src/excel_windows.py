"""Local Windows Excel COM automation (requires installed Excel; not tested here)."""
from pathlib import Path
import argparse
import pandas as pd
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
def build(mode):
    out=ROOT/'outputs'/mode; q=lambda n:pd.read_csv(next((out/'queries').glob(f'{n:02}_*.csv'))); o=pd.read_csv(out/'clean_orders.csv'); s=pd.read_csv(out/'seller_orders.csv'); it=pd.read_csv(out/'clean_items.csv'); sc=q(13); k=q(5).iloc[0]; label='SYNTHETIC DEMO — NOT OLIST RESULTS' if mode=='demo' else 'OLIST | historical data'
    od=o[['order_id','purchase_date','purchase_month','customer_state','is_late','delay_bucket','delivery_days','estimated_days','review_score','revenue','revenue_at_risk','payment_total']].copy();od['known']=od.is_late.notna().astype(int);od['late_flag']=od.is_late.fillna(0);od['reviewed']=od.review_score.notna().astype(int)
    cd=it.groupby(['category','order_id']).agg(is_late=('is_late','max'),review_score=('review_score','max'),revenue=('revenue','sum'),revenue_at_risk=('revenue_at_risk','sum')).reset_index();cd['known']=cd.is_late.notna().astype(int);cd['late_flag']=cd.is_late.fillna(0)
    s['known']=s.is_late.notna().astype(int);s['late_flag']=s.is_late.fillna(0);s['reviewed']=s.review_score.notna().astype(int)
    xl=win32.DispatchEx('Excel.Application');xl.Visible=False;xl.DisplayAlerts=False;wb=xl.Workbooks.Add()
    try:
        while wb.Worksheets.Count>1:wb.Worksheets(wb.Worksheets.Count).Delete()
        names=['README','Clean_Data','Pivots','Seller_Scorecard','Summary','Category_Data','Seller_Data'];wb.Worksheets(1).Name=names[0]
        for name in names[1:]:wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count)).Name=name
        sh={n:wb.Worksheets(n) for n in names}
        def put(sheet,df,row=1,col=1):
            vals=df.astype(object).where(pd.notna(df),None).values.tolist(); sheet.Cells(row,col).Resize(1,len(df.columns)).Value=(tuple(df.columns),)
            for start in range(0,len(vals),5000):
                chunk=vals[start:start+5000];sheet.Cells(row+1+start,col).Resize(len(chunk),len(df.columns)).Value=tuple(map(tuple,chunk))
            h=sheet.Cells(row,col).Resize(1,len(df.columns));h.Interior.Color=0x3E2414;h.Font.Color=0xFFFFFF;h.Font.Bold=True;sheet.Cells(row,col).Resize(1,len(df.columns)).EntireColumn.ColumnWidth=17
        sh['README'].Range('A1:B6').Value=(('Delivery audit',label),('Source','https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce'),('Rates','Known estimates only'),('Exposure','Not proven loss'),('Threshold','30 known orders; sensitivity 50'),('Grain','Order / seller-order / category-order'));sh['README'].Columns('A:B').ColumnWidth=50
        for name,df in [('Clean_Data',od),('Seller_Data',s),('Category_Data',cd)]:put(sh[name],df);sh[name].Columns('A:A').ColumnWidth=36
        piv=sh['Pivots'];piv.Range('A1').Value=label
        def pivot(name,src,df,dest,rowfield,fields):
            addr=src.Range(src.Cells(1,1),src.Cells(len(df)+1,len(df.columns))).Address(ReferenceStyle=-4150,External=True); cache=wb.PivotCaches().Create(SourceType=1,SourceData=addr); pt=cache.CreatePivotTable(TableDestination=piv.Range(dest),TableName=name);pt.PivotFields(rowfield).Orientation=1
            for f,agg,fmt in fields:
                pf=pt.AddDataField(pt.PivotFields(f),f'{f} {"mean" if agg==-4106 else "sum"}',agg);pf.NumberFormat=fmt
        pivot('StateLate',sh['Clean_Data'],od,'A3','customer_state',[('is_late',-4106,'0.0%'),('known',-4157,'0')]);pivot('BucketReviews',sh['Clean_Data'],od,'F3','delay_bucket',[('review_score',-4106,'0.00'),('reviewed',-4157,'0')]);pivot('MonthlyTrend',sh['Clean_Data'],od,'J3','purchase_month',[('is_late',-4106,'0.0%'),('known',-4157,'0')]);pivot('CategoryPerformance',sh['Category_Data'],cd,'N3','category',[('is_late',-4106,'0.0%'),('review_score',-4106,'0.00'),('revenue',-4157,'#,##0.00')]);piv.Columns('A:Q').ColumnWidth=20
        ss=sh['Seller_Scorecard'];put(ss,sc[['seller_id','seller_state']].assign(orders=None,known_orders=None,late_orders=None,late_rate=None,avg_review=None,revenue=None,watchlist=None));ss.Columns('A:A').ColumnWidth=36;ss.Range('K1:L3').Value=(('Parameters','Value'),('Min known orders',30),('Late-rate trigger',float(k.late_rate*1.5)));ss.Range('L3').NumberFormat='0.0%';n=len(s)+1;rows=len(sc)+1;fr=[]
        for r in range(2,rows+1):
            key=f'$A{r}';base=f'Seller_Data!$A$2:$A${n}';fr.append((f'=COUNTIFS({base},{key})',f'=SUMIFS(Seller_Data!$H$2:$H${n},{base},{key})',f'=SUMIFS(Seller_Data!$I$2:$I${n},{base},{key})',f'=IF(D{r}=0,"",E{r}/D{r})',f'=IFERROR(SUMIFS(Seller_Data!$E$2:$E${n},{base},{key})/SUMIFS(Seller_Data!$J$2:$J${n},{base},{key}),"")',f'=SUMIFS(Seller_Data!$F$2:$F${n},{base},{key})',f'=IF(AND(D{r}>=$L$2,F{r}>$L$3),"WATCH","-")'))
        ss.Range(f'C2:I{rows}').Formula=tuple(fr);ss.Range(f'F2:F{rows}').NumberFormat='0.0%';ss.Range(f'G2:H{rows}').NumberFormat='#,##0.00';fc=ss.Range(f'I2:I{rows}').FormatConditions.Add(Type=2,Formula1='=I2="WATCH"');fc.Interior.Color=0xDDE1FC
        su=sh['Summary'];su.Range('A1').Value=label;su.Range('A3:F3').Value=(('Delivered orders','Revenue BRL','On-time rate','Late rate','Avg review','Exposure BRL'),);end=len(od)+1;su.Range('A4:F4').Formula=((f'=COUNTA(Clean_Data!A2:A{end})',f'=SUM(Clean_Data!J2:J{end})',f'=1-SUM(Clean_Data!N2:N{end})/SUM(Clean_Data!M2:M{end})',f'=SUM(Clean_Data!N2:N{end})/SUM(Clean_Data!M2:M{end})',f'=AVERAGE(Clean_Data!I2:I{end})',f'=SUM(Clean_Data!K2:K{end})'),);su.Range('C4:D4').NumberFormat='0.0%';su.Range('B4').NumberFormat='#,##0.00';su.Range('E4:F4').NumberFormat='#,##0.00';su.Range('A3:F4').Font.Bold=True
        for j,qn,cols,ct,title in [(0,6,['purchase_month','late_rate'],4,'Monthly late rate'),(1,7,['customer_state','late_rate'],51,'State late rate'),(2,9,['delay_bucket','avg_review'],51,'Review by delay bucket'),(3,18,['category','revenue_at_risk'],51,'Category exposure')]:
            df=q(qn)[cols].head(30);put(su,df,45,1+j*3);ch=su.ChartObjects().Add(10+(j%2)*530,100+(j//2)*300,510,280).Chart;ch.ChartType=ct;ch.SetSourceData(su.Cells(45,1+j*3).Resize(len(df)+1,2));ch.HasTitle=True;ch.ChartTitle.Text=title;ch.HasLegend=False
        su.Activate();xl.Calculate();target=ROOT/'excel'/f'olist_audit_{mode}_windows.xlsx';wb.SaveAs(str(target),FileFormat=51);print(target)
    finally:wb.Close(False);xl.Quit()
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--mode',choices=['demo','real'],default='demo');build(a.parse_args().mode)
