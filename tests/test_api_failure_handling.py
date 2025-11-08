import unittest
from unittest.mock import patch
import requests

class TestAPIFailureHandling(unittest.TestCase):
    @patch('stocks.views.requests.get')
    def test_handle_broken_api(self, mock_get):
        # Simulate a RequestException (API unreachable)
        mock_get.side_effect = requests.exceptions.RequestException("API unreachable")

        from stocks.views import fetch_live_data_from_nepseapi
        result = fetch_live_data_from_nepseapi("NABIL")
        # Should return an empty dict or handle gracefully
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {})
        print('test_handle_broken_api ... PASS')

if __name__ == '__main__':
    unittest.main() 