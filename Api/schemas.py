from typing import Optional
from pydantic import BaseModel


class SeriesBase(BaseModel):
    name: str
    original_name: Optional[str] = None
    description: Optional[str] = None  # <--- AJOUT


class SeriesOut(SeriesBase):
    id: int

    class Config:
        from_attributes = True


class EpisodeOut(BaseModel):
    id: int
    series_id: int
    season: Optional[int] = None
    episode_number: Optional[int] = None
    title: Optional[str] = None
    language: str
    file_path: str

    class Config:
        from_attributes = True


class SearchResult(BaseModel):
    episode_id: int
    series_id: int
    series_name: str
    season: Optional[int]
    episode_number: Optional[int]
    language: str
    score: float
    excerpt: str
    description: Optional[str] = None  # <--- AJOUT


class RatingIn(BaseModel):
    user_id: int
    series_id: int
    rating: int  # 1 à 5


class RatingOut(BaseModel):
    user_id: int
    series_id: int
    rating: int

    class Config:
        from_attributes = True


class RecommendationOut(BaseModel):
    series_id: int
    series_name: str
    original_name: Optional[str] = None
    description: Optional[str] = None
    score: float


# ---------- USERS / AUTH ----------

class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str            # mot de passe en clair reçu à la création


class UserLogin(BaseModel):
    username: str
    password: str            # mot de passe pour la connexion


class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True
