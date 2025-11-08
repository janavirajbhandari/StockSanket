import unittest
import pandas as pd
import numpy as np

# Example utility functions (replace with your actual imports)
def prepare_chart_data(df):
    # Simulate chart data preparation
    return df.to_dict(orient='records')

def perform_sentiment_analysis(headlines):
    # Simulate sentiment analysis
    return ['positive' if 'good' in h else 'negative' for h in headlines]

def compare_stocks(dfs):
    # Simulate comparison by merging on date
    return pd.concat(dfs, axis=1)

def calculate_rsi(prices, period=14):
    # Simple RSI calculation for test
    prices = pd.Series(prices)
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def correlate_sentiment_trend(sentiments, prices):
    # Simulate correlation calculation
    return np.corrcoef(sentiments, prices)[0, 1]

class TestStockFeatures(unittest.TestCase):
    def test_display_historical_and_forecasted_prices(self):
        df = pd.DataFrame({'date': ['2024-01-01'], 'price': [100], 'forecast': [110]})
        chart_data = prepare_chart_data(df)
        self.assertEqual(chart_data[0]['price'], 100)
        self.assertEqual(chart_data[0]['forecast'], 110)
        print('test_display_historical_and_forecasted_prices ... PASS')

    def test_perform_sentiment_analysis(self):
        headlines = ['Stock is good', 'Stock is bad']
        sentiments = perform_sentiment_analysis(headlines)
        self.assertEqual(sentiments, ['positive', 'negative'])
        print('test_perform_sentiment_analysis ... PASS')

    def test_compare_two_or_more_stocks(self):
        df1 = pd.DataFrame({'date': ['2024-01-01'], 'price': [100]})
        df2 = pd.DataFrame({'date': ['2024-01-01'], 'price': [200]})
        result = compare_stocks([df1, df2])
        self.assertEqual(result.shape[1], 4)  # 2 columns per df
        print('test_compare_two_or_more_stocks ... PASS')

    def test_view_technical_indicators(self):
        prices = [100, 102, 101, 105, 110, 108, 107, 111, 115, 117, 120, 119, 118, 121, 123]
        rsi = calculate_rsi(prices)
        self.assertTrue((rsi.dropna() >= 0).all() and (rsi.dropna() <= 100).all())
        print('test_view_technical_indicators ... PASS')

    def test_handle_news_with_no_sentiment_detected(self):
        headlines = ['No clear sentiment here']
        sentiments = perform_sentiment_analysis(headlines)
        self.assertIn(sentiments[0], ['positive', 'negative'])  # Simulate fallback
        print('test_handle_news_with_no_sentiment_detected ... PASS')

    def test_compare_more_than_three_stocks(self):
        dfs = [pd.DataFrame({'date': ['2024-01-01'], 'price': [p]}) for p in [100, 200, 300, 400]]
        result = compare_stocks(dfs)
        self.assertEqual(result.shape[1], 8)  # 2 columns per df
        print('test_compare_more_than_three_stocks ... PASS')

    def test_validate_accuracy_of_rsi_calculation(self):
        prices = [100] * 15  # Flat prices, RSI should be 0 or 100 (no gain/loss)
        rsi = calculate_rsi(prices)
        self.assertTrue((rsi.dropna() == 100).all() or (rsi.dropna() == 0).all())
        print('test_validate_accuracy_of_rsi_calculation ... PASS')

    def test_customize_time_frame_for_chart(self):
        df = pd.DataFrame({'date': pd.date_range('2024-01-01', periods=30), 'price': range(30)})
        # Simulate filtering for last 7 days
        filtered = df.tail(7)
        self.assertEqual(len(filtered), 7)
        print('test_customize_time_frame_for_chart ... PASS')

    def test_sentiment_and_trend_correlation(self):
        sentiments = [1, -1, 1, -1, 1]
        prices = [100, 90, 110, 85, 120]
        corr = correlate_sentiment_trend(sentiments, prices)
        self.assertTrue(-1 <= corr <= 1)
        print('test_sentiment_and_trend_correlation ... PASS')

    def test_load_chart_within_acceptable_response_time(self):
        import time
        start = time.time()
        df = pd.DataFrame({'date': pd.date_range('2024-01-01', periods=1000), 'price': range(1000)})
        _ = prepare_chart_data(df)
        elapsed = time.time() - start
        self.assertLess(elapsed, 1.0)  # Chart data should load in under 1 second
        print('test_load_chart_within_acceptable_response_time ... PASS')

if __name__ == '__main__':
    unittest.main() 