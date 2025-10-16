import os
from dotenv import load_dotenv
import openai
import faiss
import json

load_dotenv()

OPENAI_API_KEY = os.getenv("openai_api_key")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
SCRAPINGANT_API_KEY = os.getenv("SCRAPINGANT_API_KEY")
SERAPI_API_KEY = os.getenv("SERAPI_API_KEY")

print(f"API KEY: {OPENAI_API_KEY}")


DATABASE_URL = os.getenv("DATABASE_URL_local")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_DB = os.getenv("REDIS_DB", "0")

REDIS_URL = f"redis://localhost:{REDIS_PORT}/{REDIS_DB}"

openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
products_index = faiss.read_index("app/core/products/products.index")

with open("app/core/products/faiss_metadata.json", "r", encoding="utf-8") as f:
    products_faiss_metadata = json.load(f)


companies = {
    1: {
        "company_name": "TechNova",
        "contact_name": "Ayşe Yılmaz",
        "phone": "0531 111 2233",
        "email": "ayse@technova.com",
        "title": "Satın Alma Müdürü"
    },
    2: {
        "company_name": "EcoTrend",
        "contact_name": "Mehmet Demir",
        "phone": "0532 222 3344",
        "email": "mehmet@ecotrend.com",
        "title": "Pazarlama Uzmanı"
    },
    3: {
        "company_name": "ShopSphere",
        "contact_name": "Zeynep Kara",
        "phone": "0533 333 4455",
        "email": "zeynep@shopsphere.com",
        "title": "Operasyon Müdürü"
    },
    4: {
        "company_name": "NeoMart",
        "contact_name": "Ali Vural",
        "phone": "0534 444 5566",
        "email": "ali@neomart.com",
        "title": "CEO"
    },
    5: {
        "company_name": "UrbanCart",
        "contact_name": "Deniz Aslan",
        "phone": "0535 555 6677",
        "email": "deniz@urbancart.com",
        "title": "Ürün Yöneticisi"
    },
    6: {
        "company_name": "MaxBuy",
        "contact_name": "Elif Güneş",
        "phone": "0536 666 7788",
        "email": "elif@maxbuy.com",
        "title": "Finans Müdürü"
    },
    7: {
        "company_name": "DailyDeals",
        "contact_name": "Mert Yılmaz",
        "phone": "0537 777 8899",
        "email": "mert@dailydeals.com",
        "title": "Satış Müdürü"
    },
    8: {
        "company_name": "FastLane",
        "contact_name": "Nazlı Koç",
        "phone": "0538 888 9900",
        "email": "nazli@fastlane.com",
        "title": "İK Uzmanı"
    },
    9: {
        "company_name": "SmartRetail",
        "contact_name": "Barış Şahin",
        "phone": "0539 999 0011",
        "email": "baris@smartretail.com",
        "title": "Tedarik Zinciri Sorumlusu"
    },
    10: {
        "company_name": "QuickBazaar",
        "contact_name": "Duygu Aydın",
        "phone": "0540 000 1122",
        "email": "duygu@quickbazaar.com",
        "title": "Operasyon Direktörü"
    }
}
