import unittest
import pandas as pd
import numpy as np
from datetime import datetime
from pandas.testing import assert_frame_equal
import sys
import os

# Tambahkan parent directory ke sys.path agar dapat import utils
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import fungsi-fungsi yang akan diuji
from utils.transform import transform_to_dataframe, transform_data

class TestTransform(unittest.TestCase):
    
    def setUp(self):
        # Buat data untuk pengujian
        self.test_data = [
            {
                'Title': 'Product A',
                'Price': '$100.00',
                'Rating': '4.5 / 5',
                'Colors': '3',
                'Size': 'M',
                'Gender': 'Men',
                'Timestamp': '2023-01-01T12:00:00'
            },
            {
                'Title': 'Product B',
                'Price': '$200.00',
                'Rating': '4.0 / 5',
                'Colors': '2',
                'Size': 'L',
                'Gender': 'Women',
                'Timestamp': '2023-01-02T12:00:00'
            }
        ]
        
        # Data dengan nilai-nilai yang tidak valid
        self.invalid_data = pd.DataFrame({
            'Title': ['Unknown Product', 'Product C', 'Product D'],
            'Price': ['Price Unavailable', '$300.00', ''],
            'Rating': ['Invalid Rating / 5', '4.2 / 5', 'Not Rated'],
            'Colors': ['0', '1', '2'],
            'Size': ['XS', 'S', 'M'],
            'Gender': ['Unknown', 'Men', 'Women'],
            'Timestamp': ['2023-01-03T12:00:00', '2023-01-04T12:00:00', '2023-01-05T12:00:00']
        })
    
    def test_transform_to_dataframe(self):
        # Panggil fungsi yang diuji
        result = transform_to_dataframe(self.test_data)
        
        # Verifikasi hasil (tipe dan isi)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 2)
        self.assertEqual(list(result.columns), ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'Timestamp'])
        self.assertEqual(result.iloc[0]['Title'], 'Product A')
        self.assertEqual(result.iloc[1]['Price'], '$200.00')
    
    def test_transform_to_dataframe_empty(self):
        # Panggil fungsi dengan data kosong
        result = transform_to_dataframe([])
        
        # Verifikasi hasil
        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 0)
    
    def test_transform_to_dataframe_error(self):
        # Panggil fungsi dengan data yang akan menyebabkan error
        result = transform_to_dataframe(None)
        
        # Verifikasi hasil (DataFrame kosong dikembalikan untuk kasus error)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 0)
    
    def test_transform_data(self):
        # Setup data pengujian
        data = pd.DataFrame(self.test_data)
        exchange_rate = 15000  # 1 USD = 15000 IDR
        
        # Panggil fungsi yang diuji
        result = transform_data(data, exchange_rate)
        
        # Verifikasi hasil
        self.assertEqual(len(result), 2)
        
        # Verifikasi konversi harga
        self.assertEqual(result.iloc[0]['Price'], 100.00 * exchange_rate)
        self.assertEqual(result.iloc[1]['Price'], 200.00 * exchange_rate)
        
        # Verifikasi konversi rating
        self.assertEqual(result.iloc[0]['Rating'], 4.5)
        self.assertEqual(result.iloc[1]['Rating'], 4.0)
        
        # Verifikasi tipe data - menerima np.int64 atau int biasa
        self.assertTrue(isinstance(result.iloc[0]['Price'], (float, np.float64)))
        self.assertTrue(isinstance(result.iloc[0]['Rating'], (float, np.float64)))
        self.assertTrue(isinstance(result.iloc[0]['Colors'], (int, np.int64)))
        self.assertIsInstance(result.iloc[0]['Size'], str)
        self.assertTrue(isinstance(result.iloc[0]['Timestamp'], (pd.Timestamp, datetime)))
    
    def test_transform_data_filter_invalid(self):
        # Panggil fungsi dengan data yang mengandung nilai tidak valid
        result = transform_data(self.invalid_data, 15000)
        
        # Verifikasi hasil (semua baris tidak valid harus difilter)
        self.assertEqual(len(result), 1)  # Hanya Product C yang valid
        
        # Verifikasi data yang tersisa
        self.assertEqual(result.iloc[0]['Title'], 'Product C')
        self.assertEqual(result.iloc[0]['Price'], 300.00 * 15000)
        self.assertEqual(result.iloc[0]['Rating'], 4.2)
    
    def test_transform_data_duplicate_removal(self):
        # Buat DataFrame dengan duplikat
        data = pd.DataFrame(self.test_data * 2)  # Duplikasi data
        
        # Panggil fungsi yang diuji
        result = transform_data(data, 15000)
        
        # Verifikasi hasil (duplikat harus dihapus)
        self.assertEqual(len(result), 2)
    
    def test_transform_data_error_handling(self):
        # Panggil fungsi dengan data yang akan menyebabkan error
        result = transform_data(None, 15000)
        
        # Verifikasi hasil (DataFrame kosong untuk kasus error)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 0)
    
    def test_transform_data_timestamp_conversion(self):
        # Buat DataFrame dengan format timestamp yang berbeda
        data = pd.DataFrame({
            'Title': ['Product A', 'Product B', 'Product C'],
            'Price': ['$100.00', '$200.00', '$300.00'],
            'Rating': ['4.5 / 5', '4.0 / 5', '3.5 / 5'],
            'Colors': ['3', '2', '1'],
            'Size': ['M', 'L', 'S'],
            'Gender': ['Men', 'Women', 'Unisex'],
            'Timestamp': ['2023-01-01T12:00:00', '2023-01-02 12:00:00', 'invalid_date']
        })
        
        # Panggil fungsi yang diuji
        result = transform_data(data, 15000)
        
        # Verifikasi hasil (baris dengan timestamp tidak valid bisa dibuang atau tidak)
        # Kita focus pada verifikasi format timestamp saja
        self.assertGreaterEqual(len(result), 1)
        
        for i in range(len(result)):
            self.assertTrue(isinstance(result.iloc[i]['Timestamp'], (pd.Timestamp, datetime)))
            
        # Jika implementasi memang menjaga hanya 2 baris
        if len(result) == 2:
            self.assertTrue(pd.Timestamp('2023-01-01') <= result.iloc[0]['Timestamp'] <= pd.Timestamp('2023-01-02'))
            self.assertTrue(pd.Timestamp('2023-01-01') <= result.iloc[1]['Timestamp'] <= pd.Timestamp('2023-01-03'))

if __name__ == '__main__':
    unittest.main()