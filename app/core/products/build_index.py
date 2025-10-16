
from app.utils.embeddings.index_builder import build_faiss_index_from_product_names
from app.config import OPENAI_API_KEY

if __name__ == "__main__":
    build_faiss_index_from_product_names(
        products_json_path="app/core/products/products.json",
        index_output_path="app/core/products/products.index",
        metadata_output_path="app/core/products/faiss_metadata.json",
        api_key=OPENAI_API_KEY
    )
