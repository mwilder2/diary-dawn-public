from __future__ import annotations
from typing import List, Optional
from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.page import Page


class Dream(Base):
    __tablename__ = "dream"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    symbols: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)

    pageId: Mapped[int] = mapped_column(
        "pageId", BigInteger, ForeignKey("page.id", ondelete="CASCADE"), unique=True
    )
    page: Mapped["Page"] = relationship(back_populates="dream", uselist=False)

    def __init__(self, symbols: Optional[List[str]] = None):
        self.symbols = symbols if symbols is not None else []

    def serialize(self) -> dict:
        return {"id": self.id, "symbols": self.symbols}
