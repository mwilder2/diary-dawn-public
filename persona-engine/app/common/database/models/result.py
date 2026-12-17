from __future__ import annotations
from typing import Optional, Dict, Any

from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.book import Book


class Result(Base):
    __tablename__ = "result"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    bookId: Mapped[int] = mapped_column(
        "bookId", BigInteger, ForeignKey("book.id", ondelete="CASCADE")
    )
    modelName: Mapped[str] = mapped_column("modelName", String(120), nullable=False)
    traitName: Mapped[str] = mapped_column("traitName", String(120), nullable=False)
    traitValue: Mapped[str] = mapped_column("traitValue", String(120), nullable=False)
    additionalInfo: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        "additionalInfo", JSON, nullable=True
    )

    book: Mapped["Book"] = relationship(back_populates="result", uselist=False)

    def __init__(
        self,
        bookId: int,
        modelName: str,
        traitName: str,
        traitValue: str,
        additionalInfo: Optional[Dict[str, Any]] = None,
    ):
        self.bookId = bookId
        self.modelName = modelName
        self.traitName = traitName
        self.traitValue = traitValue
        self.additionalInfo = additionalInfo
