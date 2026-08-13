import unittest #automated checks on  code, keeping track of what passes and fails, and reports in terminal.
from app import app #app.py file

class LibraryTests(unittest.TestCase):
    
    def setUp(self):
        app.testing = True
        self.client = app.test_client()

    def test_home_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_books_page(self):
        response = self.client.get('/books')
        self.assertEqual(response.status_code, 200)

    def test_search_books(self):
        response = self.client.get('/books?query=test')
        self.assertEqual(response.status_code, 200)

    def test_members_page(self):
        response = self.client.get('/members')
        self.assertEqual(response.status_code, 200)

    def test_loans_page(self):
        response = self.client.get('/loans')
        self.assertEqual(response.status_code, 200)

    def test_reports_page(self):
        response = self.client.get('/reports')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()