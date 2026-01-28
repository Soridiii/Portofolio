from utils.extract import scrape_fashion_data
from utils.transform import transform_to_dataframe, transform_data
from utils.load import save_to_csv, save_to_postgresql, save_to_google_sheets

def main():
    """Menjalankan proses ETL sederhana untuk data fashion dari Dicoding."""
    BASE_URL = 'https://fashion-studio.dicoding.dev/page{}'

    all_fashion_data = scrape_fashion_data(BASE_URL)

    if all_fashion_data:
        try:
            # Mengubah data menjadi DataFrame
            df= transform_to_dataframe(all_fashion_data)
            
            # Melakukan transformasi data
            exchange_rate = 16000
            clean_df = transform_data(df, exchange_rate)
            
            # Menyimpan data ke CSV
            save_to_csv(clean_df, "data/fashion_data.csv")
            
            # Menyimpan data ke PostgreSQL
            db_url = "postgresql://developer:supersecretpassword@localhost:5432/fashion_data"
            save_to_postgresql(clean_df, db_url)
            
            # Simpan ke Google Sheets
            save_to_google_sheets(
            clean_df,
            spreadsheet_name="Fashion Data",
            worksheet_name="Sheet1",
            credentials_path="google-sheets-api.json"
            )
            
            clean_df.info()
            print(clean_df)
            
            
        
        except Exception as e:
            print(f"[ERROR] Terjadi Kesalahan dalam Proses: {e}")

    else:
        print("Tidak ada data yang ditemukan.")
        
if __name__ == '__main__':
    main()