from __future__ import annotations
from typing import Optional

from sqlalchemy import BigInteger, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.page import Page


class Gratitude(Base):
    __tablename__ = "gratitude"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # one-to-one with Page
    pageId: Mapped[int] = mapped_column(
        "pageId", BigInteger, ForeignKey("page.id", ondelete="CASCADE"), unique=True
    )
    page: Mapped["Page"] = relationship(back_populates="gratitude", uselist=False)

    def __init__(self, content: str):
        self.content = content

    def serialize(self) -> dict:
        return {"id": self.id, "content": self.content}
