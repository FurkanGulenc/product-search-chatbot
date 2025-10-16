import numpy as np
from typing import List, Dict

def find_similar_products(
    product_name: str,
    client,
    index,
    metadata: List[Dict],
    model: str = "text-embedding-3-small",
    top_k: int = 5
) -> List[Dict]:
    """
    Verilen bir ürün ismine göre FAISS içinde en benzer ürünleri bulur.

    Args:
        product_name (str): Örn: 'Apple iPhone 14 Pro Max'
        client: OpenAI API istemcisi
        index: FAISS index nesnesi
        metadata (List[Dict]): FAISS metadata listesi (product_id ve product_name içerir)
        model (str): Kullanılacak embedding modeli
        top_k (int): Kaç sonuç döndürülecek

    Returns:
        List[Dict]: Benzer ürünler [{'product_id': ..., 'product_name': ...}]
    """
    try:
        # 1. Embedding al
        response = client.embeddings.create(
            model=model,
            input=[product_name]
        )
        query_embedding = np.array([response.data[0].embedding]).astype("float32")

        # 2. FAISS araması
        distances, indices = index.search(query_embedding, k=top_k)

        # 3. Sonuçları metadata ile eşleştir
        results = []
        for i in indices[0]:
            if i < len(metadata):
                result = metadata[i]
                results.append({
                    "product_id": result["product_id"],
                    "product_name": result["product_name"]
                })

        return results

    except Exception as e:
        print(f"❌ Hata oluştu: {str(e)}")
        return []
