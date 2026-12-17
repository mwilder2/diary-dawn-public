from __future__ import annotations
from datetime import date, datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.common.database.models.user import User


class Profile(Base):
    __tablename__ = "profile"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    birthdate: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    pictureUrl: Mapped[Optional[str]] = mapped_column(
        "pictureUrl", String(255), nullable=True
    )
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    interests: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String), nullable=True
    )  # Postgres
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    socialLinks: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        "socialLinks", JSON, nullable=True
    )
    joinedAt: Mapped[datetime] = mapped_column(
        "joinedAt", DateTime, default=func.current_timestamp()
    )
    lastActive: Mapped[Optional[datetime]] = mapped_column(
        "lastActive", DateTime, nullable=True
    )
    theme: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    userId: Mapped[int] = mapped_column(
        "userId", BigInteger, ForeignKey("user.id", ondelete="CASCADE")
    )
    user: Mapped["User"] = relationship(back_populates="profile", uselist=False)

    def __init__(
        self,
        name: str,
        bio: Optional[str] = None,
        birthdate: Optional[date] = None,
        pictureUrl: Optional[str] = None,
        location: Optional[str] = None,
        interests: Optional[List[str]] = None,
        website: Optional[str] = None,
        socialLinks: Optional[Dict[str, Any]] = None,
        theme: Optional[str] = None,
    ):
        self.name = name
        self.bio = bio
        self.birthdate = birthdate
        self.pictureUrl = pictureUrl
        self.location = location
        self.interests = interests
        self.website = website
        self.socialLinks = socialLinks
        self.theme = theme
