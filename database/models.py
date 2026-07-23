from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import BigInteger, Integer, DateTime
from database.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)


    last_action: Mapped[DateTime] = mapped_column(DateTime)

