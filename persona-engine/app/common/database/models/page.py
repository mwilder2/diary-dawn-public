from __future__ import annotations
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.affirmation import Affirmation
    from app.common.database.models.book import Book
    from app.common.database.models.dream import Dream
    from app.common.database.models.emotion import Emotion
    from app.common.database.models.gratitude import Gratitude
    from app.common.database.models.journey import Journey
    from app.common.database.models.lesson import Lesson
    from app.common.database.models.limitless import Limitless


class Page(Base):
    __tablename__ = "page"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    entry_type: Mapped[str] = mapped_column(
        "entryType", String(120), nullable=False, default="limitless"
    )
    page_number: Mapped[int] = mapped_column(
        "pageNumber", Integer, nullable=False, default=0
    )
    date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.current_timestamp()
    )
    title: Mapped[Optional[str]] = mapped_column(String(120), nullable=True, default="")
    emotion_name: Mapped[Optional[str]] = mapped_column(
        "emotionName", String(120), nullable=True, default=""
    )
    emotion_value: Mapped[Optional[int]] = mapped_column(
        "emotionValue", Integer, nullable=True, default=0
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updatedAt",
        DateTime,
        default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )
    created_at: Mapped[datetime] = mapped_column(
        "createdAt", DateTime, default=func.current_timestamp()
    )

    # many-to-one Book
    book_id: Mapped[int] = mapped_column(
        "bookId", BigInteger, ForeignKey("book.id", ondelete="CASCADE")
    )
    book: Mapped["Book"] = relationship(back_populates="pages")

    # one-to-ones to entry types
    limitless: Mapped["Limitless"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    affirmation: Mapped["Affirmation"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    gratitude: Mapped["Gratitude"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    emotion: Mapped["Emotion"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    dream: Mapped["Dream"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    lesson: Mapped["Lesson"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )
    journey: Mapped["Journey"] = relationship(
        back_populates="page", cascade="all, delete-orphan", uselist=False
    )

    def __init__(
        self,
        entry_type: str,
        page_number: int,
        title: str = "",
        emotion_name: str = "",
        emotion_value: int = 0,
    ):
        self.entry_type = entry_type
        self.page_number = page_number
        self.title = title
        self.emotion_name = emotion_name
        self.emotion_value = emotion_value
