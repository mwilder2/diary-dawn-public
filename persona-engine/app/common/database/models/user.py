from __future__ import annotations
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.book import Book
    from app.common.database.models.profile import Profile


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(120), nullable=False)
    createdAt: Mapped[datetime] = mapped_column(
        "createdAt", DateTime, default=func.current_timestamp()
    )
    updatedAt: Mapped[datetime] = mapped_column(
        "updatedAt",
        DateTime,
        default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # relationships
    books: Mapped[List["Book"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )
    profile: Mapped[Optional["Profile"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
