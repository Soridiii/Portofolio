import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
import io
import sys
import os

# Tambahkan parent directory ke sys.path agar dapat import utils
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import fungsi-fungsi yang akan diuji
from utils.load import save_to_csv, save_to_postgresql, save_to_google_sheets

class TestLoad(unittest.TestCase):
    
    def setUp(self):
        # Buat DataFrame untuk pengujian
        self.test_data = pd.DataFrame({
            'Title': ['Product A', 'Product B'],
            'Price': [100000, 200000],
            'Rating': [4.5, 4.0],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Men', 'Women'],
            'Timestamp': pd.to_datetime(['2023-01-01', '2023-01-02'])
        })
    
    @patch('utils.load.pd.DataFrame.to_csv')
    def test_save_to_csv(self, mock_to_csv):
        # Panggil fungsi yang diuji
        save_to_csv(self.test_data, 'test_output.csv')
        
        # Verifikasi to_csv dipanggil dengan parameter yang benar
        mock_to_csv.assert_called_once_with('test_output.csv', index=False)
    
    @patch('utils.load.pd.DataFrame.to_csv')
    def test_save_to_csv_error(self, mock_to_csv):
        # Setup mock untuk error
        mock_to_csv.side_effect = Exception('Write error')
        
        # Panggil fungsi yang diuji (tidak akan melempar exception)
        save_to_csv(self.test_data, 'test_output.csv')
        
        # Verifikasi to_csv dipanggil
        mock_to_csv.assert_called_once()
    
    @patch('utils.load.create_engine')
    def test_save_to_postgresql(self, mock_create_engine):
        # Setup mock engine dan connection
        mock_engine = MagicMock()
        mock_connection = MagicMock()
        mock_create_engine.return_value = mock_engine
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        
        # Setup mock to_sql
        mock_to_sql = MagicMock()
        self.test_data.to_sql = mock_to_sql
        
        # Panggil fungsi yang diuji
        save_to_postgresql(self.test_data, 'postgresql://user:pass@localhost:5432/db')
        
        # Verifikasi engine dibuat dengan URL yang benar
        mock_create_engine.assert_called_once_with('postgresql://user:pass@localhost:5432/db')
        
        # Verifikasi to_sql dipanggil dengan parameter yang benar
        mock_to_sql.assert_called_once_with(
            'fashion_article', 
            con=mock_connection, 
            if_exists='replace', 
            index=False
        )
    
    @patch('utils.load.create_engine')
    def test_save_to_postgresql_error(self, mock_create_engine):
        # Setup mock untuk error
        mock_create_engine.side_effect = Exception('Database error')
        
        # Panggil fungsi yang diuji (tidak akan melempar exception)
        save_to_postgresql(self.test_data, 'postgresql://user:pass@localhost:5432/db')
        
        # Verifikasi create_engine dipanggil
        mock_create_engine.assert_called_once()
    
    @patch('utils.load.ServiceAccountCredentials.from_json_keyfile_name')
    @patch('utils.load.gspread.authorize')
    def test_save_to_google_sheets_existing_worksheet(self, mock_authorize, mock_credentials):
        # Setup mocks untuk credentials dan client
        mock_creds = MagicMock()
        mock_credentials.return_value = mock_creds
        
        mock_client = MagicMock()
        mock_authorize.return_value = mock_client
        
        # Setup mock untuk spreadsheet dan worksheet
        mock_spreadsheet = MagicMock()
        mock_client.open.return_value = mock_spreadsheet
        
        mock_worksheet = MagicMock()
        mock_spreadsheet.worksheet.return_value = mock_worksheet
        
        # Mock untuk memastikan spreadsheet.add_worksheet tidak dipanggil
        mock_spreadsheet.add_worksheet = MagicMock()
        
        # Panggil fungsi yang diuji
        save_to_google_sheets(
            self.test_data, 
            'Test Spreadsheet', 
            'Test Worksheet', 
            'credentials.json'
        )
        
        # Verifikasi worksheet yang ada digunakan
        mock_spreadsheet.worksheet.assert_called_once_with('Test Worksheet')
        mock_worksheet.clear.assert_called_once()
        mock_spreadsheet.add_worksheet.assert_not_called()
        
        # Verifikasi update dipanggil (dengan data yang benar)
        mock_worksheet.update.assert_called_once()
    
    @patch('utils.load.ServiceAccountCredentials.from_json_keyfile_name')
    @patch('utils.load.gspread.authorize')
    def test_save_to_google_sheets_new_worksheet(self, mock_authorize, mock_credentials):
        # Setup mocks untuk credentials dan client
        mock_creds = MagicMock()
        mock_credentials.return_value = mock_creds
        
        mock_client = MagicMock()
        mock_authorize.return_value = mock_client
        
        # Setup mock untuk spreadsheet
        mock_spreadsheet = MagicMock()
        mock_client.open.return_value = mock_spreadsheet
        
        # Setup worksheet not found exception
        import gspread
        mock_spreadsheet.worksheet.side_effect = gspread.exceptions.WorksheetNotFound
        
        # Setup mock untuk new worksheet
        mock_new_worksheet = MagicMock()
        mock_spreadsheet.add_worksheet.return_value = mock_new_worksheet
        
        # Panggil fungsi yang diuji
        save_to_google_sheets(
            self.test_data, 
            'Test Spreadsheet', 
            'New Worksheet', 
            'credentials.json'
        )
        
        # Verifikasi worksheet baru dibuat
        mock_spreadsheet.add_worksheet.assert_called_once_with(
            title='New Worksheet', 
            rows='100', 
            cols='20'
        )
        
        # Verifikasi update dipanggil pada worksheet baru
        mock_spreadsheet.worksheet.assert_called_once()
        mock_new_worksheet.update.assert_called_once()
    
    @patch('utils.load.ServiceAccountCredentials.from_json_keyfile_name')
    @patch('utils.load.gspread.authorize')
    def test_save_to_google_sheets_error(self, mock_authorize, mock_credentials):
        # Setup mock untuk error
        mock_credentials.side_effect = Exception('Auth error')
        
        # Panggil fungsi yang diuji (tidak akan melempar exception)
        save_to_google_sheets(
            self.test_data, 
            'Test Spreadsheet', 
            'Test Worksheet', 
            'credentials.json'
        )
        
        # Verifikasi credentials dipanggil
        mock_credentials.assert_called_once()
        mock_authorize.assert_not_called()

if __name__ == '__main__':
    unittest.main()