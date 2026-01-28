import pandas as pd
from sqlalchemy import create_engine
import gspread
from oauth2client.service_account import ServiceAccountCredentials

def save_to_csv(data, filepath="data/fashion_data.csv"):
    """Menyimpan DataFrame ke file CSV."""
    try:
        data.to_csv(filepath, index=False)
        print(f"[INFO] Data berhasil disimpan ke CSV: {filepath}")
    except Exception as e:
        print(f"[ERROR] Gagal menyimpan ke CSV: {e}")

def save_to_postgresql(data, db_url):
    """Menyimpan DataFrame ke database PostgreSQL."""
    try:
        # Membuat engine database
        engine = create_engine(db_url)
        
        # Menyimpan data ke tabel fashion_article
        table_name = "fashion_article"
        with engine.connect() as con:
            # Jika tabel sudah ada, data akan ditimpa (replace)
            data.to_sql(table_name, con=con, if_exists='replace', index=False)
            print(f"[INFO] Data berhasil disimpan ke PostgreSQL: {table_name}")
            
    except Exception as e:
        print(f"[ERROR] Gagal menyimpan ke PostgreSQL: {e}")

def save_to_google_sheets(data, spreadsheet_name, worksheet_name, credentials_path):
    """Menyimpan DataFrame ke Google Sheets menggunakan service account."""
    try:
        # Konversi kolom Timestamp ke format string
        data['Timestamp'] = data['Timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
         
        # Setup scope dan autentikasi
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scope)
        client = gspread.authorize(creds)

        # Akses spreadsheet dan worksheet
        spreadsheet = client.open(spreadsheet_name)
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            worksheet.clear() 
        except gspread.exceptions.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows="100", cols="20")

        # Konversi DataFrame ke format list
        worksheet.update([data.columns.values.tolist()] + data.values.tolist())
        print(f"[INFO] Data berhasil disimpan ke Google Sheets: {spreadsheet_name} [{worksheet_name}]")
    except Exception as e:
        print(f"[ERROR] Gagal menyimpan ke Google Sheets: {e}")