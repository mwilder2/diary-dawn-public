from __future__ import annotations
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    Result,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from app.common.database.models.user import User
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.page import Page


class Book(Base):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    userId: Mapped[int] = mapped_column(
        "userId", BigInteger, ForeignKey("user.id", ondelete="CASCADE")
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    heroImageUrl: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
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
    user: Mapped["User"] = relationship(back_populates="books")
    pages: Mapped[List["Page"]] = relationship(
        back_populates="book", cascade="all, delete-orphan", lazy="selectin"
    )
    result: Mapped[Optional["Result"]] = relationship(
        back_populates="book", uselist=False
    )

    def __init__(self, userId: int, title: str, description: Optional[str] = None):
        self.userId = userId
        self.title = title
        self.description = description
