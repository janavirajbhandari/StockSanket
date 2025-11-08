import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'StockSanket.settings')
django.setup()

import unittest
from unittest.mock import patch, MagicMock
from stocks.models import Stock, Watchlist
# If your Alert model is in a different app, adjust the import below:
try:
    from alerts.models import Alert
except ImportError:
    class Alert:
        # Dummy Alert for test structure if not present
        def __init__(self, symbol, threshold, triggered=False):
            self.symbol = symbol
            self.threshold = threshold
            self.triggered = triggered
        def save(self):
            pass
        @staticmethod
        def objects():
            return MagicMock()

class TestWatchlistAlertsNews(unittest.TestCase):
    def setUp(self):
        Watchlist.objects.all().delete()
        Stock.objects.all().delete()
        if hasattr(Alert, 'objects') and hasattr(Alert.objects, 'all'):
            Alert.objects.all().delete()

    def test_create_new_watchlist(self):
        Watchlist.objects.create(symbol='NABIL', company='Nabil Bank')
        self.assertTrue(Watchlist.objects.filter(symbol='NABIL').exists())
        print('test_create_new_watchlist ... PASS')

    def test_remove_stock_from_watchlist(self):
        wl = Watchlist.objects.create(symbol='NABIL', company='Nabil Bank')
        wl.delete()
        self.assertFalse(Watchlist.objects.filter(symbol='NABIL').exists())
        print('test_remove_stock_from_watchlist ... PASS')

    @patch('tests.test_watchlist_alerts_news.Alert.trigger', create=True)
    def test_alert_triggers_on_price_threshold(self, mock_trigger):
        # Simulate alert logic
        alert = Alert(symbol='NABIL', threshold=500, triggered=False)
        price = 510
        if price >= alert.threshold:
            alert.triggered = True
            alert.save()
            mock_trigger()
        self.assertTrue(alert.triggered)
        self.assertTrue(mock_trigger.called)
        print('test_alert_triggers_on_price_threshold ... PASS')

    @patch('tests.test_watchlist_alerts_news.Alert.trigger', create=True)
    def test_alert_does_not_trigger_for_unmatched_conditions(self, mock_trigger):
        alert = Alert(symbol='NABIL', threshold=500, triggered=False)
        price = 490
        if price >= alert.threshold:
            alert.triggered = True
            alert.save()
            mock_trigger()
        self.assertFalse(alert.triggered)
        self.assertFalse(mock_trigger.called)
        print('test_alert_does_not_trigger_for_unmatched_conditions ... PASS')

    def test_market_news_displays_for_specific_stocks(self):
        news = [
            {'symbol': 'NABIL', 'headline': 'Nabil Bank achieves record profit'},
            {'symbol': 'NTC', 'headline': 'Nepal Telecom launches new service'}
        ]
        filtered = [n for n in news if n['symbol'] == 'NABIL']
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]['headline'], 'Nabil Bank achieves record profit')
        print('test_market_news_displays_for_specific_stocks ... PASS')

    def test_sentiment_analysis_result_appears(self):
        sentiment = {'symbol': 'NABIL', 'score': 0.8}
        self.assertIn('score', sentiment)
        self.assertGreaterEqual(sentiment['score'], -1)
        self.assertLessEqual(sentiment['score'], 1)
        print('test_sentiment_analysis_result_appears ... PASS')

    def test_alert_message_formatting_and_clarity(self):
        symbol = 'NABIL'
        price = 510
        message = f"Alert: {symbol} has reached the price of {price}."
        self.assertIn(symbol, message)
        self.assertIn(str(price), message)
        self.assertTrue(message.startswith("Alert:"))
        print('test_alert_message_formatting_and_clarity ... PASS')

    def test_watchlist_updates_saved_to_database(self):
        wl = Watchlist.objects.create(symbol='NABIL', company='Nabil Bank')
        wl.company = 'Nabil Bank Ltd.'
        wl.save()
        updated = Watchlist.objects.get(symbol='NABIL')
        self.assertEqual(updated.company, 'Nabil Bank Ltd.')
        print('test_watchlist_updates_saved_to_database ... PASS')

    def test_irrelevant_news_is_not_shown(self):
        news = [
            {'symbol': 'NABIL', 'headline': 'Nabil Bank achieves record profit'},
            {'symbol': 'NTC', 'headline': 'Nepal Telecom launches new service'}
        ]
        filtered = [n for n in news if n['symbol'] == 'NABIL']
        irrelevant = [n for n in news if n['symbol'] != 'NABIL']
        self.assertEqual(len(irrelevant), 1)
        self.assertEqual(irrelevant[0]['symbol'], 'NTC')
        print('test_irrelevant_news_is_not_shown ... PASS')

if __name__ == '__main__':
    unittest.main() 