from app.db.models import Base
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://furkangulenc@localhost:5432/ProductSearch")
Base.metadata.create_all(bind=engine)
print("✅ Tablolar oluşturuldu.")