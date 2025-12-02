# C:\Users\leogu\OneDrive\Bureau\cours\Semestre 5\SAE\Api\crud.py

from typing import List, Optional

from sqlalchemy.orm import Session
from passlib.hash import pbkdf2_sha256  # <<< AU LIEU DE bcrypt

import models


# -------- Utils mot de passe --------

def hash_password(plain_password: str) -> str:
    """
    Hash du mot de passe avec pbkdf2_sha256 (pas de limite 72 bytes,
    et pas besoin du module 'bcrypt').
    """
    return pbkdf2_sha256.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """
    Vérifie le mot de passe en clair contre le hash stocké.
    """
    return pbkdf2_sha256.verify(plain_password, password_hash)


# -------- SERIES --------

def get_series_list(
    db: Session,
    q: Optional[str] = None,
    limit: int = 50,
) -> List[models.Series]:
    query = db.query(models.Series)

    if q:
        like = f"%{q}%"
        query = query.filter(models.Series.name.ilike(like))

    return (
        query
        .order_by(models.Series.name.asc())
        .limit(limit)
        .all()
    )


def get_series_by_id(db: Session, series_id: int) -> Optional[models.Series]:
    return db.query(models.Series).filter(models.Series.id == series_id).first()


# -------- EPISODES --------

def get_episodes_for_series(
    db: Session,
    series_id: int,
    season: Optional[int] = None,
    language: Optional[str] = None,
) -> List[models.Episode]:
    query = db.query(models.Episode).filter(models.Episode.series_id == series_id)

    if season is not None:
        query = query.filter(models.Episode.season == season)

    if language:
        query = query.filter(models.Episode.language == language)

    return (
        query
        .order_by(models.Episode.season.asc().nullsfirst(),
                  models.Episode.episode_number.asc().nullsfirst())
        .all()
    )


def get_episode_by_id(db: Session, episode_id: int) -> Optional[models.Episode]:
    return db.query(models.Episode).filter(models.Episode.id == episode_id).first()


# -------- USERS / RATINGS --------

def get_user_by_id(db: Session, user_id: int) -> Optional[models.AppUser]:
    return db.query(models.AppUser).filter(models.AppUser.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.AppUser]:
    return (
        db.query(models.AppUser)
        .filter(models.AppUser.username == username)
        .first()
    )


def create_user(db: Session, username: str, password: str) -> models.AppUser:
    """
    Crée un utilisateur avec hash du mot de passe.
    """
    pwd_hash = hash_password(password)
    user = models.AppUser(username=username, password_hash=pwd_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_or_update_rating(
    db: Session,
    user_id: int,
    series_id: int,
    rating_value: int,
) -> models.Rating:
    """
    Crée ou met à jour une note pour (user_id, series_id).
    """
    rating = (
        db.query(models.Rating)
        .filter(
            models.Rating.user_id == user_id,
            models.Rating.series_id == series_id,
        )
        .first()
    )

    if rating is None:
        rating = models.Rating(
            user_id=user_id,
            series_id=series_id,
            rating=rating_value,
        )
        db.add(rating)
    else:
        rating.rating = rating_value

    db.commit()
    db.refresh(rating)
    return rating
