from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import Session

from src.models import *

sqlite_file_name = ":memory:"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(
    sqlite_url,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=True
)
Base.metadata.create_all(bind=engine)

def get_session() -> Session:
    return Session(engine)