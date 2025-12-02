# C:\Users\leogu\OneDrive\Bureau\cours\Semestre 5\SAE\Api\recommendation.py

from __future__ import annotations

from collections import Counter, defaultdict
from math import sqrt
from typing import Dict, Any, List, Tuple

from sqlalchemy.orm import Session

import models


# Quelques mots peu informatifs en plus, au cas où
STOPWORDS_EXTRA = {
    "oui", "non", "genre", "truc", "machin", "chose",
    "faire", "aller", "peux", "peut", "suis", "sait", "sais",
    "fais", "fait", "avais", "avait", "avoir",
    "etre", "être", "donc", "alors"
}


def _tokenize(text: str) -> List[str]:
    """
    Découpe un cleaned_text en mots.
    On suppose que le nettoyage a déjà retiré la ponctuation et mis en minuscule.
    """
    if not text:
        return []
    return [w for w in text.split() if w not in STOPWORDS_EXTRA]


def _cosine_similarity(c1: Counter, c2: Counter) -> float:
    """
    Similarité cosinus entre deux sacs de mots.
    """
    if not c1 or not c2:
        return 0.0

    # Produit scalaire
    dot = 0.0
    # On parcourt le plus petit pour optimiser un peu
    if len(c1) > len(c2):
        c1, c2 = c2, c1
    for w, v in c1.items():
        if w in c2:
            dot += v * c2[w]

    # Normes
    n1 = sqrt(sum(v * v for v in c1.values()))
    n2 = sqrt(sum(v * v for v in c2.values()))
    if n1 == 0 or n2 == 0:
        return 0.0

    return dot / (n1 * n2)


def build_series_word_index(
    db: Session,
    series_ids: List[int] | None = None,
) -> Dict[int, Counter]:
    """
    Construit un index :
        series_id -> Counter(mots) sur TOUS les épisodes de la série.

    Si series_ids est None -> on prend toutes les séries.
    """

    if series_ids is None:
        series_ids = [sid for (sid,) in db.query(models.Series.id).all()]

    # Récupérer tous les épisodes de ces séries
    episodes = (
        db.query(models.Episode)
        .filter(models.Episode.series_id.in_(series_ids))
        .all()
    )

    index: Dict[int, Counter] = defaultdict(Counter)

    return index


def build_user_profile(
    db: Session,
    user_id: int,
    min_rating: int = 4,
) -> Tuple[Counter, List[int]]:
    """
    Construit un profil utilisateur :
      - Counter global de mots (profil)
      - liste des series_id déjà notées (pour ne pas les recommander)

    On utilise toutes les séries notées >= min_rating.
    """

    ratings = (
        db.query(models.Rating)
        .filter(models.Rating.user_id == user_id)
        .all()
    )

    if not ratings:
        return Counter(), []

    # séries aimées (rating >= min_rating)
    liked = [r for r in ratings if r.rating >= min_rating]
    already_rated_ids = [r.series_id for r in ratings]

    if not liked:
        # l'utilisateur a des notes mais aucune >= min_rating
        return Counter(), already_rated_ids

    # On construit l'index de mots pour les séries aimées
    liked_series_ids = [r.series_id for r in liked]
    index_liked = build_series_word_index(db, liked_series_ids)

    profile = Counter()

    # On pondère par la note (rating 5 compte plus que 4)
    for r in liked:
        serie_counter = index_liked.get(r.series_id)
        if not serie_counter:
            continue
        weight = float(r.rating)  # plus la note est haute, plus cette série pèse
        for w, c in serie_counter.items():
            profile[w] += c * weight

    return profile, already_rated_ids


def recommend_for_user(
    db: Session,
    user_id: int,
    min_rating: int = 4,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Fonction principale à utiliser dans l'API :
    - construit le profil utilisateur
    - calcule une similarité avec chaque autre série
    - renvoie les `limit` meilleures séries non encore notées
    """

    profile, already_rated_ids = build_user_profile(
        db=db,
        user_id=user_id,
        min_rating=min_rating,
    )

    if not profile:
        # Pas assez d'infos pour recommander (pas de notes)
        return []

    # Toutes les séries candidates = toutes les séries sauf celles déjà notées
    series_query = db.query(models.Series)
    if already_rated_ids:
        series_query = series_query.filter(~models.Series.id.in_(already_rated_ids))

    candidates = series_query.all()
    if not candidates:
        return []

    candidate_ids = [s.id for s in candidates]
    index_candidates = build_series_word_index(db, candidate_ids)

    scored: List[Tuple[models.Series, float]] = []

    for serie in candidates:
        serie_counter = index_candidates.get(serie.id)
        if not serie_counter:
            continue
        score = _cosine_similarity(profile, serie_counter)
        if score > 0:
            scored.append((serie, score))

    # Tri décroissant par score
    scored.sort(key=lambda pair: pair[1], reverse=True)

    # Formatage du résultat
    reco: List[Dict[str, Any]] = []
    for serie, score in scored[:limit]:
        reco.append(
            {
                "series_id": serie.id,
                "series_name": serie.name,
                "original_name": serie.original_name,
                "description": serie.description,
                "score": float(score),
            }
        )

    return reco


# Petit test manuel si tu veux lancer ce fichier seul
if __name__ == "__main__":
    from database import SessionLocal

    db = SessionLocal()
    try:
        user_id = 1  # change pour tester un autre user
        recos = recommend_for_user(db, user_id=user_id, limit=10)
        print(f"Recommandations pour l'utilisateur {user_id}:")
        for r in recos:
            print(f"- {r['series_name']} (score={r['score']:.4f})")
    finally:
        db.close()
