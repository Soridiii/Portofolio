import time
 
import requests
from bs4 import BeautifulSoup
from datetime import datetime

 
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
    )
}
 
 
def fetching_content(url):
    """Mengambil konten HTML dari URL yang diberikan."""
    try:
        session = requests.Session()
        response = session.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Gagal mengambil konten dari {url}: {e}")
        return None


def extract_product_data(card):
    """Mengambil data produk fashion dari elemen HTML .collection-card."""
    try:
        title = card.select_one('.product-title').text.strip() if card.select_one('.product-title') else None
        price = card.select_one('.price').text.strip() if card.select_one('.price') else None

        details = card.find_all('p')
        rating = None
        colors = None
        size = None
        gender = None

        for p in details:
            text = p.get_text(strip=True)
            if "Rating" in text:
                rating = text.split("Rating:")[1].strip()
            elif "Colors" in text:
                colors = text.split("Colors")[0].strip()
            elif "Size:" in text:
                size = text.split("Size:")[1].strip()
            elif "Gender:" in text:
                gender = text.split("Gender:")[1].strip()

        article = {
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Colors": colors,
            "Size": size,
            "Gender": gender,
            "Timestamp": datetime.now().isoformat()
        }
        
        return article
    
    except Exception as e:
        print(f"[ERROR] Gagal mengekstrak data produk: {e}")
        return None


def scrape_fashion_data(base_url, start_page=1, delay=2):
    """Scraping data produk fashion dari website dengan navigasi tombol next."""
    data = []
    page_number = start_page

    try:
        while True:
            url = base_url.format(page_number) if page_number > 1 else base_url.rstrip("/page{}")
            print(f"[INFO] Scraping halaman: {url}")

            content = fetching_content(url)
            if not content:
                print("[WARNING] Tidak ada konten yang diambil. Menghentikan scraping.")
                break

            soup = BeautifulSoup(content, "html.parser")
            cards = soup.find_all('div', class_='collection-card')

            if not cards:
                print("[INFO] Tidak ada produk ditemukan pada halaman ini.")
                break

            for card in cards:
                product = extract_product_data(card)
                if product:
                    data.append(product)

            # Cek tombol next
            next_button = soup.find('li', class_='page-item next')
            if next_button:
                page_number += 1
                time.sleep(delay)
            else:
                print("[INFO] Halaman terakhir tercapai.")
                break
    except Exception as e:
        print(f"[ERROR] Terjadi kesalahan saat scraping: {e}")

    return data