from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB_URL = "sqlite:///SavageHackMD.db"

engine = create_engine(
    DB_URL,
    connect_args={
        "check_same_thread": False
    }
)

Base = declarative_base()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

