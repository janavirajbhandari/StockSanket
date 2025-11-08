import unittest
import pandas as pd

class TestDataCleaning(unittest.TestCase):
    def test_data_cleaning_removes_bad_rows(self):
        # Simulate a DataFrame with missing and bad values
        df = pd.DataFrame({
            'date': ['2024-01-01', '2024-01-02', None],
            'open': [100, None, 120],
            'high': [120, 130, 140],
            'low': [90, 100, None],
            'close': [115, 125, 135]
        })

        # Simulate the cleaning logic from your view
        df.dropna(subset=["date", "open", "high", "low", "close"], inplace=True)
        df.sort_values("date", inplace=True)
        df.drop_duplicates(subset=["date"], keep="first", inplace=True)

        # Only the first row should remain
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['open'], 100)
        print('test_data_cleaning_removes_bad_rows ... PASS')

if __name__ == '__main__':
    unittest.main() 