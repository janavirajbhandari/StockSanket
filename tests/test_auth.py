import unittest
from authentication.auth import login, validate_password, logout

class TestAuth(unittest.TestCase):
    def test_login_valid_credentials(self):
        result = login('user@gmail.com', 'User@123')
        self.assertTrue(result['authenticated'])
        self.assertEqual(result['redirect'], 'homepage')

    def test_login_invalid_credentials(self):
        result = login('user@gmail.com', 'wrongpass')
        self.assertFalse(result['authenticated'])
        self.assertEqual(result['error'], 'Invalid credentials')

    def test_password_strength(self):
        result = validate_password('123')
        self.assertFalse(result['valid'])
        self.assertEqual(result['error'], 'Password not strong enough')

    def test_logout(self):
        session = {'user': 'user@gmail.com'}
        result = logout(session)
        self.assertTrue(result['logged_out'])
        self.assertEqual(result['redirect'], 'login')

if __name__ == '__main__':
    unittest.main() 