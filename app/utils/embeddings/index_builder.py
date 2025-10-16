import json
import faiss
import numpy as np
from tqdm import tqdm
import openai
from typing import List


def build_faiss_index_from_product_names(
    products_json_path: str,
    index_output_path: str,
    metadata_output_path: str,
    api_key: str,
    model: str = "text-embedding-3-small"
):
    """
    Ürün isimlerinden:
    - Embedding alır
    - FAISS index oluşturur
    - Metadata üretir
    - Hepsini kaydeder
    """

    # 1. JSON'dan ürün verisini yükle
    with open(products_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    products = data["products"]

    texts = [p["name"] for p in products]
    ids = [p["product_id"] for p in products]

    # 2. OpenAI istemcisi
    client = openai.OpenAI(api_key=api_key)

    # 3. Embedding al
    embeddings = []
    for i in tqdm(range(0, len(texts), 100), desc="Embedding alınıyor"):
        batch = texts[i:i + 100]
        response = client.embeddings.create(model=model, input=batch)
        batch_embeddings = [item.embedding for item in response.data]
        embeddings.extend(batch_embeddings)

    # 4. FAISS index oluştur
    dim = len(embeddings[0])
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embeddings).astype("float32"))

    # 5. FAISS index’i kaydet
    faiss.write_index(index, index_output_path)

    # 6. Metadata yaz
    metadata = [
    {
        "faiss_id": i,
        "product_id": p["product_id"],
        "product_name": p["name"],
        "company_id": p["company_id"]
    }
    for i, p in enumerate(products)
]

    with open(metadata_output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"✅ FAISS index kaydedildi: {index_output_path}")
    print(f"✅ Metadata kaydedildi: {metadata_output_path}")
