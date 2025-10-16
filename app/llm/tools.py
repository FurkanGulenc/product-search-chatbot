from sqlalchemy import text
from app.db.database import get_db
from app.config import SERAPI_API_KEY, openai_client,products_faiss_metadata,products_index, companies
from typing import Tuple, Dict
from app.db.models import MainProduct
import httpx, asyncio
from langchain_core.tools import tool

### --------------------------- OWN BRAND TOOLS ------------------------------------------------------
@tool
async def get_product_by_product_id(product_id: int, company_id: int) -> Tuple[str, Dict]:
    """
    Verilen product_id ve company_id ile eşleşen ürün bilgilerini döndürür.

    Bu fonksiyon yalnızca kullanıcının kendi şirketine ait ürünlerde çalışır.
    """
    try:
        async for session in get_db():
            result = await session.execute(
                text("""
                    SELECT * FROM main_products 
                    WHERE product_id = :product_id AND company_id = :company_id
                """),
                {"product_id": product_id, "company_id": company_id}
            )
            row = result.fetchone()

        if row is None:
            return "[NOT_FOUND] Bu ID'ye sahip ürün sizin şirketinize ait değil veya bulunamadı.", {}

        keys = [
            "product_id", "brand", "description", "product_name", "retail_price",
            "product_specifications", "product_category_tree", "stock_quantity", "company_id"
        ]
        product_dict = dict(zip(keys, row))
        return "\n".join(f"{k}: {v}" for k, v in product_dict.items()), product_dict

    except Exception as e:
        return f"Hata oluştu: {str(e)}", {}


from sqlalchemy import inspect
from sqlalchemy import Integer, Float, String, Text


@tool
async def update_product_field(product_id: str, field: str, new_value: str, company_id: int) -> str:
    """
    Belirli bir ürün alanını verilen yeni değerle günceller.
    Sadece MainProduct modelinde tanımlı ve güncellenebilir alanlar için çalışır.
    Tip dönüşümünü otomatik olarak yapar.
    """

    allowed_fields = {
        "product_name", "brand", "description", "retail_price",
        "product_specifications", "product_category_tree", "stock_quantity"
    }

    if field not in allowed_fields:
        return f"Hata: '{field}' alanı güncellenemez."

    # 🧠 Modelden alan tipi otomatik tespiti
    mapper = inspect(MainProduct)
    column_type = mapper.columns.get(field).type

    try:
        if isinstance(column_type, Integer):
            new_value = int(new_value)
        elif isinstance(column_type, Float):
            new_value = float(new_value)
        elif isinstance(column_type, String) or isinstance(column_type, Text):
            new_value = str(new_value)
        else:
            return f"Hata: '{field}' alanı desteklenmeyen bir türde."
    except Exception:
        return f"Hata: '{field}' alanı için geçersiz değer girdiniz."

    try:
        async for session in get_db():
            query = text(f"""
                UPDATE main_products
                SET {field} = :new_value
                WHERE product_id = :product_id AND company_id = :company_id
            """)
            result = await session.execute(query, {
                "new_value": new_value,
                "product_id": int(product_id),
                "company_id": int(company_id)
            })

            if result.rowcount == 0:
                return f"Hata: Bu ID'deki ürün sizin şirketinize ait değil veya bulunamadı."

            await session.commit()

        return f"✅ '{product_id}' ID'li ürünün '{field}' alanı başarıyla '{new_value}' olarak güncellendi."

    except Exception as e:
        return f"Hata oluştu: {str(e)}"



### --------------------------- SEARCH IN WEB TOOLS ------------------------------------------------------

async def fetch_general_sites(client: httpx.AsyncClient, params: dict, limit: int = 2) -> list[dict]:
    """
    Google sonuçlarından akakce hariç farklı 2 siteden ürün bilgisi döndürür (JSON formatında).
    """
    try:
        response = await client.get("https://serpapi.com/search", params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
    except httpx.RequestError:
        raise RuntimeError("❌ Google araması başarısız: Ağa ulaşılamıyor.")
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"❌ Google araması başarısız: HTTP {e.response.status_code}")

    results = data.get("organic_results", [])
    if not results:
        return []

    seen_domains = set()
    filtered = []

    for r in results:
        link = r.get("link")
        if not link:
            continue

        domain = link.split("/")[2]
        if "akakce.com" in domain or domain in seen_domains:
            continue

        rich = r.get("rich_snippet", {})
        bottom = rich.get("bottom", {})
        detected = bottom.get("detected_extensions", {})

        # Detected veriler
        price_from = detected.get("price_from")
        price_to = detected.get("price_to")
        currency = detected.get("currency")
        rating = detected.get("rating")
        reviews = detected.get("reviews")

        # Diğer veriler
        extensions = bottom.get("extensions", [])
        stock_status = next((ext for ext in extensions if "stok" in ext.lower()), None)

        filtered.append({
            "title": r.get("title", ""),
            "description": r.get("snippet", ""),
            "product_name_highlighted": r.get("snippet_highlighted_words", []),
            "link": link,
            "redirect_link": r.get("redirect_link", ""),
            "displayed_link": r.get("displayed_link", ""),
            "favicon": r.get("favicon", ""),
            "price_from": price_from,
            "price_to": price_to,
            "currency": currency,
            "rating": rating,
            "reviews": reviews,
            "stock_status": stock_status,
            "source": domain,
            "thumbnail": r.get("thumbnail", "")
        })

        seen_domains.add(domain)

        if len(filtered) >= limit:
            break

    return filtered




async def fetch_site_result(client: httpx.AsyncClient, params: dict) -> dict | None:
    """
    Sadece akakce.com'dan ürün bilgisi getirir (JSON formatında).
    """
    try:
        response = await client.get("https://serpapi.com/search", params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
    except httpx.RequestError:
        return {"error": "❌ Akakçe aramasına ulaşılamadı (ağ hatası)."}
    except httpx.HTTPStatusError as e:
        return {"error": f"❌ Akakçe araması başarısız: HTTP {e.response.status_code}"}

    results = data.get("organic_results", [])
    if not results:
        return None

    r = results[0]
    rich = r.get("rich_snippet", {})
    bottom = rich.get("bottom", {})
    detected = bottom.get("detected_extensions", {})

    # Fiyat aralığı
    price_from = detected.get("price_from")
    price_to = detected.get("price_to")
    currency = detected.get("currency")

    # Yorum ve puan
    rating = detected.get("rating")
    reviews = detected.get("reviews")

    # Diğer uzantılar
    extensions = bottom.get("extensions", [])
    stock_status = next((ext for ext in extensions if "stok" in ext.lower()), None)

    return {
        "title": r.get("title", ""),
        "description": r.get("snippet", ""),
        "product_name_highlighted": r.get("snippet_highlighted_words", []),
        "link": r.get("link", ""),
        "redirect_link": r.get("redirect_link", ""),
        "displayed_link": r.get("displayed_link", ""),
        "favicon": r.get("favicon", ""),
        "price_from": price_from,
        "price_to": price_to,
        "currency": currency,
        "rating": rating,
        "reviews": reviews,
        "stock_status": stock_status,
        "source": r.get("source", "akakce.com")
    }


@tool
async def search_product_by_name(product_name: str) -> list[dict]:
    """
    Ürün adından Google araması yapar. Tüm sitelerden gelen sonuçları JSON formatında döner.
    Akakce varsa her zaman ilk sırada yer alır.
    """
    params = {
        "engine": "google",
        "q": product_name,
        "hl": "tr",
        "gl":"tr",
        "api_key": SERAPI_API_KEY,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://serpapi.com/search", params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
    except httpx.RequestError:
        return [{"error": "❌ Google aramasına ulaşılamadı (ağ hatası)."}]
    except httpx.HTTPStatusError as e:
        return [{"error": f"❌ Google araması başarısız: HTTP {e.response.status_code}"}]

    results = data.get("organic_results", [])
    if not results:
        return [{"error": "🔴 Hiçbir sonuç bulunamadı."}]

    seen_domains = set()
    akakce = []
    others = []

    for r in results:
        link = r.get("link")
        if not link:
            continue

        domain = link.split("/")[2]
        if domain in seen_domains:
            continue

        seen_domains.add(domain)

        rich = r.get("rich_snippet", {})
        bottom = rich.get("bottom", {})
        detected = bottom.get("detected_extensions", {})

        item = {
            "title": r.get("title", ""),
            "description": r.get("snippet", ""),
            "product_name_highlighted": r.get("snippet_highlighted_words", []),
            "link": link,
            "redirect_link": r.get("redirect_link", ""),
            "displayed_link": r.get("displayed_link", ""),
            "favicon": r.get("favicon", ""),
            "price_from": detected.get("price_from"),
            "price_to": detected.get("price_to"),
            "currency": detected.get("currency"),
            "rating": detected.get("rating"),
            "reviews": detected.get("reviews"),
            "stock_status": next((ext for ext in bottom.get("extensions", []) if "stok" in ext.lower()), None),
            "source": domain,
            "thumbnail": r.get("thumbnail", "")
        }

        if "akakce.com" in domain:
            akakce.append(item)
        else:
            others.append(item)

    return akakce + others



### --------------------------- SEARCH IN APP TOOLS ------------------------------------------------------

from typing import Dict, List
import numpy as np
from langchain.tools import tool
from sqlalchemy import text
import asyncio

import asyncio

def run_async_safely(coro):
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:  # No running loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(coro)
    else:
        # Eğer zaten çalışan loop varsa, thread-safe şekilde future döndür
        future = asyncio.run_coroutine_threadsafe(coro, loop)
        return future.result()


@tool
def find_similar_product_name(product_name: str, company_id: int) -> List[Dict]:
    """
    Verilen ürün adına göre FAISS index'inde benzer ürünleri bulur.
    Belirtilen 'company_id'ye ait ürünler filtrelenerek hariç tutulur.
    Elde edilen ürünler veritabanından detaylıca çekilir.
    """
    try:
        print(f"🔍 Arama başlatıldı: '{product_name}' için benzer ürün aranıyor...")

        # 1. Embedding al
        response = openai_client.embeddings.create(
            model="text-embedding-3-small",
            input=[product_name]
        )
        query_embedding = np.array([response.data[0].embedding]).astype("float32")

        # 2. FAISS araması
        distances, indices = products_index.search(query_embedding, k=10)
        print(f"✅ FAISS arama sonuçları (top 10): {indices[0]}")

        product_ids = []
        for i in indices[0]:
            if i >= len(products_faiss_metadata):
                continue
            result = products_faiss_metadata[i]
            if result["company_id"] == company_id:
                continue
            product_ids.append(int(result["product_id"]))
            if len(product_ids) >= 3:
                break

        print(f"🎯 Filtrelenmiş ürün ID'leri: {product_ids}")

        # 3. DB'den detay çekme
        async def fetch_products():
            async for session in get_db():
                result = await session.execute(
                    text("SELECT * FROM main_products WHERE product_id = ANY(:product_ids)"),
                    {"product_ids": product_ids}
                )
                rows = result.fetchall()

                keys = [
                    "product_id", "brand", "description", "product_name", "retail_price",
                    "product_specifications", "product_category_tree", "stock_quantity", "company_id"
                ]
                product_list = []
                for row in rows:
                    product = dict(zip(keys, row))
                    company_info = companies.get(product["company_id"], {})
                    product["company_info"] = company_info
                    product_list.append(product)
                return product_list

        # ✅ ÇÖZÜM: Mevcut loop'a thread-safe coroutine gönder
        detailed_results = run_async_safely(fetch_products())
        print(f"🧾 DB'den çekilen ürün sayısı: {len(detailed_results)}")
        return detailed_results

    except Exception as e:
        print(f"❌ Hata oluştu: {e}")
        return [{"error": str(e)}]