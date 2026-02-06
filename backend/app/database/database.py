from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import quote_plus
from sqlalchemy.orm import Session

DB_USER = "root"
RAW_PASSWORD = "Subham@0511"  # <-- put your REAL password here
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "ai_interview_helper"

DB_PASSWORD = quote_plus(RAW_PASSWORD)

DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(
    DATABASE_URL,
    echo=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()