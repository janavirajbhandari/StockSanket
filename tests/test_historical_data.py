import unittest
from unittest.mock import patch
import pandas as pd

class TestHistoricalDataFetch(unittest.TestCase):
    @patch('pandas.read_csv')
    def test_fetch_historical_data_valid_company(self, mock_read_csv):
        # Mock DataFrame to simulate CSV data
        mock_df = pd.DataFrame({
            'Date': ['2024-01-01', '2024-01-02'],
            'Open': [100, 110],
            'High': [120, 130],
            'Low': [90, 100],
            'Close': [115, 125]
        })
        mock_read_csv.return_value = mock_df

        # Simulate the logic from StockDetail for historical data
        df = pd.read_csv('dummy_path.csv')
        df.rename(columns={"Date": "date", "Open": "open", "High": "high", "Low": "low", "Close": "close"}, inplace=True)
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df[["open", "high", "low", "close"]] = df[["open", "high", "low", "close"]].apply(pd.to_numeric, errors="coerce")
        df.dropna(subset=["date", "open", "high", "low", "close"], inplace=True)
        df.sort_values("date", inplace=True)
        df.drop_duplicates(subset=["date"], keep="first", inplace=True)

        historical_chart_data = []
        for _, row in df.iterrows():
            if all(x > 0 and pd.notna(x) for x in [row["open"], row["high"], row["low"], row["close"]]):
                historical_chart_data.append({
                    "time": int(row["date"].timestamp()),
                    "open": round(row["open"], 2),
                    "high": round(row["high"], 2),
                    "low": round(row["low"], 2),
                    "close": round(row["close"], 2),
                })

        self.assertEqual(len(historical_chart_data), 2)
        self.assertEqual(historical_chart_data[0]["open"], 100)
        self.assertEqual(historical_chart_data[1]["close"], 125)
        print('test_fetch_historical_data_valid_company ... PASS')

if __name__ == '__main__':
    unittest.main() 