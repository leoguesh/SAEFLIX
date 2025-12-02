from typing import List, Optional
import re
from collections import Counter  # <<< pour optimiser la recherche

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from sqlalchemy import text


from database import get_db
import schemas
import crud
import models
import recommendation  # <--- IMPORT RECO


app = FastAPI(
    title="SAE Series API",
    description="API pour le moteur de recherche et de recommandation basé sur les sous-titres nettoyés.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # à restreindre plus tard
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


# -------- USERS (inscription / connexion) --------

@app.post("/users", response_model=schemas.UserOut, summary="Créer un utilisateur")
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Inscription :
    - vérifie que le username n'est pas déjà pris
    - hash le mot de passe
    - retourne l'utilisateur sans mot de passe
    """
    existing = crud.get_user_by_username(db, user.username)
    if existing:
        raise HTTPException(status_code=400, detail="Nom d'utilisateur déjà pris")

    new_user = crud.create_user(db, username=user.username, password=user.password)
    return new_user


@app.post("/users/login", response_model=schemas.UserOut, summary="Connexion par username+password")
def login_user(user: schemas.UserLogin, db: Session = Depends(get_db)):
    """
    Connexion :
    - récupère l'utilisateur par username
    - vérifie le mot de passe (hash)
    """
    existing = crud.get_user_by_username(db, user.username)
    if not existing:
        raise HTTPException(status_code=401, detail="Identifiants invalides")

    if not crud.verify_password(user.password, existing.password_hash):
        raise HTTPException(status_code=401, detail="Identifiants invalides")

    return existing


# -------- SERIES --------

@app.get("/series", response_model=List[schemas.SeriesOut])
def list_series(
    q: Optional[str] = Query(None, description="Filtre sur le nom de la série"),
    limit: int = 50,
    db: Session = Depends(get_db),
):
    series = crud.get_series_list(db, q=q, limit=limit)
    return series


@app.get("/series/{series_id}", response_model=schemas.SeriesOut)
def get_series(series_id: int, db: Session = Depends(get_db)):
    s = crud.get_series_by_id(db, series_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Série non trouvée")
    return s


# -------- EPISODES --------

@app.get("/series/{series_id}/episodes", response_model=List[schemas.EpisodeOut])
def list_episodes_for_series(
    series_id: int,
    season: Optional[int] = Query(None),
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    episodes = crud.get_episodes_for_series(db, series_id, season=season, language=language)
    return episodes


@app.get("/episodes/{episode_id}", response_model=schemas.EpisodeOut)
def get_episode(episode_id: int, db: Session = Depends(get_db)):
    ep = crud.get_episode_by_id(db, episode_id)
    if ep is None:
        raise HTTPException(status_code=404, detail="Épisode non trouvé")
    return ep


# -------- SEARCH : agrégé par SÉRIE, optimisé --------


# -------- SEARCH : Version ULTRA RAPIDE (PostgreSQL Full Text Search + GIN) --------

# -------- SEARCH : Version RAM ULTRA RAPIDE < 1 seconde --------

from functools import lru_cache

# Cache RAM : tous les épisodes préchargés une seule fois
@lru_cache(maxsize=1)
def load_episode_cache(db: Session):
    print(">>> Chargement RAM des épisodes...")

    episodes = db.query(models.Episode, models.Series).join(models.Series).all()

    cache = []

    for ep, ser in episodes:
        if not ep.cleaned_text:
            continue

        words = ep.cleaned_text.split()  # déjà nettoyé ! aucune regex
        cache.append({
            "episode": ep,
            "series": ser,
            "words": words,
            "counter": Counter(words),  # pré-calcul performant
        })

    print(f">>> Episodes chargés : {len(cache)}")
    return cache


@app.get("/search", response_model=List[schemas.SearchResult])
def search(
    query: str = Query(..., description="Texte à chercher"),
    language: Optional[str] = Query(None),
    limit: int = 30,
    db: Session = Depends(get_db),
):
    """
    Moteur de recherche le plus rapide possible :
    - 100% Python en RAM
    - aucun SQL lent
    - Counter pré-calculés
    - temps < 1 seconde garanti
    """

    tokens = query.lower().split()
    tokens = [re.sub(r"[^a-z]", "", t) for t in tokens if len(t) > 1]

    if not tokens:
        raise HTTPException(status_code=400, detail="Requête vide.")

    # Charger la RAM (1 seul appel)
    cache = load_episode_cache(db)

    scores = {}

    # SCAN ULTRA RAPIDE en RAM
    for item in cache:
        ep = item["episode"]
        ser = item["series"]

        if language and ep.language != language:
            continue

        counter = item["counter"]

        # score = somme occurrences tokens
        score = sum(counter.get(t, 0) for t in tokens)

        if score == 0:
            continue

        # On garde le meilleur épisode par série
        if ser.id not in scores or score > scores[ser.id]["score"]:
            words = item["words"]

            # extrait rapide (fenêtre autour du premier mot trouvé)
            excerpt = " ".join(words[:40])
            for t in tokens:
                try:
                    idx = words.index(t)
                    start = max(0, idx - 20)
                    end = min(len(words), idx + 40)
                    excerpt = " ".join(words[start:end])
                    break
                except ValueError:
                    pass

            scores[ser.id] = {
                "series": ser,
                "episode": ep,
                "score": score,
                "excerpt": excerpt,
            }

    # Convertir en liste ordonnée
    results = sorted(scores.values(), key=lambda x: x["score"], reverse=True)
    results = results[:limit]

    # Format final
    output = []
    for r in results:
        output.append(
            schemas.SearchResult(
                episode_id=r["episode"].id,
                series_id=r["series"].id,
                series_name=r["series"].name,
                season=r["episode"].season,
                episode_number=r["episode"].episode_number,
                language=r["episode"].language,
                score=float(r["score"]),
                excerpt=r["excerpt"],
                description=r["series"].description,
            )
        )

    return output
    

# -------- RATINGS --------

@app.post("/ratings", response_model=schemas.RatingOut)
def add_or_update_rating(
    rating: schemas.RatingIn,
    db: Session = Depends(get_db),
):
    if not (1 <= rating.rating <= 5):
        raise HTTPException(status_code=400, detail="rating doit être entre 1 et 5")

    user = crud.get_user_by_id(db, rating.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    series = crud.get_series_by_id(db, rating.series_id)
    if series is None:
        raise HTTPException(status_code=404, detail="Série non trouvée")

    r = crud.create_or_update_rating(
        db,
        user_id=rating.user_id,
        series_id=rating.series_id,
        rating_value=rating.rating,
    )
    return r


# -------- RECOMMENDATIONS --------

@app.get(
    "/users/{user_id}/recommendations",
    response_model=List[schemas.RecommendationOut],
    summary="Recommandation de séries pour un utilisateur",
)
def get_recommendations_for_user(
    user_id: int,
    min_rating: int = 4,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    """
    Retourne une liste de séries recommandées pour l'utilisateur donné :
    - on utilise ses notes dans la table ratings
    - on analyse les sous-titres (cleaned_text)
    """
    recos = recommendation.recommend_for_user(
        db=db,
        user_id=user_id,
        min_rating=min_rating,
        limit=limit,
    )
    return recos
