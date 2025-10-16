import json
from sqlalchemy.future import select
from app.db.database import get_db
from app.db.models import MainProduct

async def export_products_to_json(json_path: str):
    async for session in get_db():
        result = await session.execute(
            select(
                MainProduct.product_id,
                MainProduct.product_name,
                MainProduct.company_id
            )
        )
        rows = result.all()

    # JSON formatına dönüştür
    products = [
        {
            "product_id": str(row.product_id),
            "name": row.product_name,
            "company_id": row.company_id
        }
        for row in rows
    ]

    data = {"products": products}

    # JSON dosyasına yaz
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ JSON dosyası kaydedildi: {json_path}")

import asyncio
asyncio.run(export_products_to_json("products1.json"))
