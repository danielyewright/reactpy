from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from config import settings

class Base(DeclarativeBase):
    pass

# Resolve relative SQLite paths against api/, independent of the launch directory.
url = make_url(settings.database_url)
options = {}
if url.get_backend_name() == "sqlite":
    options["connect_args"] = {"check_same_thread": False}
    if url.database and url.database != ":memory:" and not Path(url.database).is_absolute():
        url = url.set(database=str(Path(__file__).resolve().parent / url.database))
engine = create_engine(url, pool_pre_ping=True, **options)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    with SessionLocal() as session:
        yield session
