# C:\Users\leogu\OneDrive\Bureau\cours\Semestre 5\SAE\Api\models.py

from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class Series(Base):
    __tablename__ = "series"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False)
    original_name = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    episodes = relationship(
        "Episode",
        back_populates="series",
        cascade="all, delete-orphan",
    )
    ratings = relationship(
        "Rating",
        back_populates="series",
        cascade="all, delete-orphan",
    )


class Episode(Base):
    __tablename__ = "episodes"

    id = Column(Integer, primary_key=True, index=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    season = Column(Integer, nullable=True)
    episode_number = Column(Integer, nullable=True)
    title = Column(String(500), nullable=True)
    language = Column(String(10), nullable=True)
    file_path = Column(Text, nullable=False)
    cleaned_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    series = relationship("Series", back_populates="episodes")


class AppUser(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)   # <<< NOUVEAU
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    ratings = relationship(
        "Rating",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("AppUser", back_populates="ratings")
    series = relationship("Series", back_populates="ratings")
