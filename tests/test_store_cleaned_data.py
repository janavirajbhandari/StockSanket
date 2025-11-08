import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'StockSanket.settings')
django.setup()

import unittest
from stocks.models import Stock, HistoricalStockData

class TestStoreCleanedData(unittest.TestCase):
    def setUp(self):
        # Clean up the tables before each test
        HistoricalStockData.objects.all().delete()
        Stock.objects.all().delete()

    def test_store_cleaned_data(self):
        # Create a Stock instance first
        stock = Stock.objects.create(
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
        )

        # Simulate cleaned historical data
        HistoricalStockData.objects.create(
            stock=stock,
            date='2024-01-01',
            open_price=100,
            high_price=120,
            low_price=90,
            close_price=115,
            adj_close_price=115,
            volume=10000
        )

        # Query and check
        records = HistoricalStockData.objects.filter(stock=stock)
        self.assertEqual(records.count(), 1)
        self.assertEqual(records[0].open_price, 100)
        self.assertEqual(records[0].close_price, 115)
        print('test_store_cleaned_data ... PASS')

if __name__ == '__main__':
    unittest.main() 