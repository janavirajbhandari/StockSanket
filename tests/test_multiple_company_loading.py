import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'StockSanket.settings')
django.setup()

import unittest
from stocks.models import Stock, HistoricalStockData

class TestMultipleCompanyLoading(unittest.TestCase):
    def setUp(self):
        HistoricalStockData.objects.all().delete()
        Stock.objects.all().delete()

    def test_multiple_company_data_loading(self):
        # Create multiple Stock instances
        stocks = [
            Stock.objects.create(
                company_id=1,
                company_name='Nepal Telecom',
                symbol='NTC',
                security_name='Nepal Telecom',
                status='Active',
                company_email='ntc@example.com',
                website='https://ntc.example.com',
                sector_name='Telecom',
                regulatory_body='NTA',
                instrument_type='Equity'
            ),
            Stock.objects.create(
                company_id=2,
                company_name='Nabil Bank',
                symbol='NABIL',
                security_name='Nabil Bank',
                status='Active',
                company_email='nabil@example.com',
                website='https://nabil.example.com',
                sector_name='Banking',
                regulatory_body='NRB',
                instrument_type='Equity'
            )
        ]

        # Insert historical data for each company
        HistoricalStockData.objects.create(
            stock=stocks[0], date='2024-01-01', open_price=100, high_price=120, low_price=90, close_price=115, adj_close_price=115, volume=10000
        )
        HistoricalStockData.objects.create(
            stock=stocks[1], date='2024-01-01', open_price=200, high_price=220, low_price=180, close_price=215, adj_close_price=215, volume=20000
        )

        # Query and check
        ntc_data = HistoricalStockData.objects.filter(stock=stocks[0])
        nabil_data = HistoricalStockData.objects.filter(stock=stocks[1])
        self.assertEqual(ntc_data.count(), 1)
        self.assertEqual(nabil_data.count(), 1)
        self.assertEqual(ntc_data[0].open_price, 100)
        self.assertEqual(nabil_data[0].open_price, 200)
        print('test_multiple_company_data_loading ... PASS')

if __name__ == '__main__':
    unittest.main() 