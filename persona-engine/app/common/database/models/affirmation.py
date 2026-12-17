from __future__ import annotations
from sqlalchemy import BigInteger, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.page import Page


class Affirmation(Base):
    __tablename__ = "affirmation"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    pageId: Mapped[int] = mapped_column(
        "pageId", BigInteger, ForeignKey("page.id", ondelete="CASCADE"), unique=True
    )
    page: Mapped["Page"] = relationship(back_populates="affirmation", uselist=False)

    def __init__(self, content: str):
        self.content = content

    def serialize(self) -> dict:
        return {"id": self.id, "content": self.content}
