from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# >>> ADAPTE CES INFOS SI BESOIN <<<
DB_USER = "sae_user"
DB_PASSWORD = "sae_password"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "sae"

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dépendance FastAPI : fournit une session DB par requête."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
