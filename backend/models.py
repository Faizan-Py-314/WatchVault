from datetime import datetime, UTC
from typing import Literal, List
from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship
from database import Base

RatingOption = Literal["skip", "timepass", "go_for_it", "perfection"]
contentCategories = Literal["movie", "series", "anime", "animated"]
protagonistRoles = Literal["main", "supporting", "side", "villain"]


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)

    content: Mapped[List[Content]] = relationship(back_populates='user', cascade='all, delete-orphan')


class Content(Base):
    __tablename__ = 'content'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    image_file: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    categories: Mapped[contentCategories] = mapped_column(String(20), nullable=False)
    rating: Mapped[RatingOption] = mapped_column(String(20), nullable=False)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=True, index=True)

    user: Mapped[User] = relationship(back_populates='content')
    characters: Mapped[List[Characters]] = relationship(back_populates='content', cascade='all, delete-orphan')

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f'media/posters/{self.image_file}'
        return "/static/poster/default.png"

class Characters(Base):
    __tablename__ = 'characters'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    image_file: Mapped[str | None] = mapped_column(String, nullable=True, default=None)
    protagonist: Mapped[protagonistRoles] = mapped_column(String(20), nullable=False)

    content_id = Mapped[int] = mapped_column(ForeignKey('content.id', ondelete='CASCADE'),nullable=False, index=True)

    content: Mapped[Content] = relationship(back_populates='characters')

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f'media/characters/{self.image_file}'
        return "/static/characters/default.png"

