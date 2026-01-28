import pandas as pd
from datetime import datetime
 
def transform_to_dataframe(data):
    """Mengubah data menjadi DataFrame."""

    try:
        df = pd.DataFrame(data)
        return df

    except Exception as e:
        print(f"[ERROR] Gagal mengubah data menjadi DataFrame: {e}")
        return pd.DataFrame()  # Return DataFrame kosong jika gagal
    
def transform_data(data, exchange_rate):
    """
    Menggabungkan semua transformasi data menjadi satu fungsi:
    - Membersihkan dan mentransformasi data:
    - Hapus data tidak valid
    - Konversi harga ke rupiah
    - Ubah rating ke float
    - Hapus data redundan
    - Pastikan tipe data sesuai
    """
    try:
        print(f"[DEBUG] Jumlah data awal: {len(data)}")

        # Filter data tidak valid
        data = data[~data['Title'].isin(["Unknown Product"])]
        data = data[~data['Price'].isin(["Price Unavailable", ""])]
        data = data[~data['Rating'].isin(["Invalid Rating / 5", "Not Rated"])]

        print(f"[DEBUG] Jumlah setelah filter invalid: {len(data)}")

        # Konversi kolom harga ke float, lalu ke Rupiah
        data['Price'] = (
            data['Price']
            .str.replace('$', '', regex=False)
            .astype(float)
            .mul(exchange_rate)
            .astype(int)
        )

        # Ekstrak nilai float dari kolom Rating (misal '4.8 / 5')
        data['Rating'] = data['Rating'].str.extract(r'([\d.]+)').astype(float)

        # Konversi Timestamp
        data['Timestamp'] = pd.to_datetime(data['Timestamp'], errors='coerce')
        data = data.dropna(subset=['Timestamp'])  # buang yang gagal konversi

        # Drop nilai duplikat
        data = data.drop_duplicates()

        # Ubah tipe data
        data = data.astype({
            "Title": str,
            "Price": float,
            "Rating": float,
            "Colors": int,
            "Size": str,
            "Gender": str
        })

        print("[INFO] Data berhasil ditransformasi.")
        return data

    except Exception as e:
        print(f"[ERROR] Terjadi kesalahan saat transformasi data: {e}")
        return pd.DataFrame()