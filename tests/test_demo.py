from pathlib import Path
import unittest,sqlite3,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
class AuditTests(unittest.TestCase):
    def setUp(self): self.db=sqlite3.connect(ROOT/'outputs/demo/olist.sqlite')
    def tearDown(self):self.db.close()
    def test_kpis(self):
        k=pd.read_sql_query((ROOT/'sql/05_delivery_kpis.sql').read_text(),self.db).iloc[0];self.assertEqual(k.delivered_orders,1177);self.assertEqual(k.known_orders,1174);self.assertEqual(k.late_orders,127);self.assertAlmostEqual(k.revenue,301750.34,places=2);self.assertAlmostEqual(k.revenue_at_risk,15714.36,places=2);self.assertAlmostEqual(k.on_time_rate+k.late_rate,1)
    def test_grains(self):
        for table,keys in [('fact_orders','order_id'),('seller_orders','seller_id,order_id'),('category_orders','category,order_id')]:self.assertEqual(self.db.execute(f'SELECT COUNT(*) FROM (SELECT {keys},COUNT(*) n FROM {table} GROUP BY {keys} HAVING n>1)').fetchone()[0],0)
    def test_exposure_reconciles(self):
        for t in ['fact_items','seller_orders','category_orders']:
            self.assertAlmostEqual(self.db.execute(f'SELECT SUM(revenue_at_risk) FROM {t}').fetchone()[0],self.db.execute('SELECT SUM(revenue_at_risk) FROM fact_orders').fetchone()[0],places=2)
    def test_unknown_not_ontime(self):self.assertEqual(self.db.execute("SELECT COUNT(*) FROM fact_orders WHERE is_late IS NULL AND delay_bucket='Unknown'").fetchone()[0],3)
    def test_timestamp_sensitivity(self):self.assertGreater(self.db.execute('SELECT SUM(is_late)-SUM(calendar_late) FROM fact_orders').fetchone()[0],0)
    def test_output_count(self):self.assertEqual(len(list((ROOT/'outputs/demo/queries').glob('*.csv'))),18)
if __name__=='__main__':unittest.main()
