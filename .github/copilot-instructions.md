<!-- .github/copilot-instructions.md -->
# Copilot / AI agent instructions — SAE Series Search & Reco

Purpose: quickly bring an AI coding agent up to speed so it can make safe, precise edits.

**Big Picture**
- **Backend:** FastAPI app in `Api/` (entry: `Api/main.py`). It exposes search, series/episode listing, user management, ratings and recommendation endpoints.
- **Database:** PostgreSQL (connection configured in `Api/database.py`). Local dev Docker compose is available at `data/db/docker-compose.yml` (credentials: `sae_user` / `sae_password`, DB `sae`).
- **Data pipeline:** raw SRTs are cleaned by `data/traitement.py` (accent removal, stopword filtering) into `data/sous-titre-cleaned/`. Import into DB is done by `scripts/import_subtitles.py` (uses psycopg2 and `ON CONFLICT` upsert logic).
- **Frontend:** static site in `web/` (`index.php`, `app.js`, `style.css`) — it calls the FastAPI endpoints (API_BASE=`http://localhost:8000`).

**Core design & important patterns**
- `cleaned_text` field (in `Api/models.py` -> `Episode.cleaned_text`) stores preprocessed subtitle text. The cleaning pipeline removes accents, lowercases, keeps `a-z` and apostrophes and strips stopwords (see `data/traitement.py`). Keep the cleaning and search tokenization aligned.
- Search (`/search` in `Api/main.py`) is NOT full-text: it builds query tokens, uses SQL `ILIKE "%token%"` against `Episode.cleaned_text`, then aggregates results per **series** (distinct token count and total occurrences) to compute a score. Changes to tokenization or the DB column contents must be reflected in both cleaning and search.
- Recommendation (`Api/recommendation.py`) builds a word-frequency `Counter` per series (aggregating all episodes) and a weighted user profile (weights = rating value), then computes cosine similarity between profile and series counters. Ratings are integers 1–5 and are stored in the `ratings` table.
- There are two DB access styles: SQLAlchemy ORM in the API (`Api/*`) and raw psycopg2 in `scripts/*`. Maintain schema and credentials consistency across both.

**Key files to inspect when changing behavior**
- `Api/main.py` — routes and high-level behaviors (search aggregation, recommendation wiring).
- `Api/models.py` — DB schema (Series, Episode, AppUser, Rating).
- `Api/database.py` — DB connection string (hardcoded credentials for dev). Update carefully.
- `data/traitement.py` — subtitle cleaning/tokenization rules (stopwords, accent removal, allowed characters).
- `scripts/import_subtitles.py` — import/upsert logic for cleaned SRTs into DB; watch `parse_filename()` for filename parsing assumptions.
- `web/app.js` — exactly which endpoints the frontend calls and expected response shapes.

**API endpoints (examples & expectations)**
- `GET /health` — simple health check.
- `GET /series?q=<name>&limit=50` — list series (response model `SeriesOut`).
- `GET /series/{id}` — series details (`SeriesOut`).
- `GET /series/{id}/episodes?season=&language=` — episodes for a series (`EpisodeOut`).
- `GET /episodes/{id}` — episode detail.
- `GET /search?query=<text>&language=<fr|en>&limit=30` — returns aggregated series search results (`SearchResult`). The query tokenization in `Api/main.py` strips non-[a-z] chars before searching.
- `POST /ratings` — body `{ user_id, series_id, rating }` (1–5). Creates or updates rating.
- `GET /users/{user_id}/recommendations?min_rating=4&limit=10` — returns recommendation list (score is cosine similarity).
- `POST /users` — create user `{ username }` ; `POST /users/login` — simple login by username.

**Common developer workflows (commands)**
- Start local Postgres (from repo root):
```powershell
cd data/db
docker-compose up -d
```
- Create DB tables from SQLAlchemy models (run from project root):
```powershell
python -c "from Api.database import engine; from Api.models import Base; Base.metadata.create_all(bind=engine)"
```
- Run the API (from project root):
```powershell
uvicorn Api.main:app --reload --port 8000
```
- Import cleaned subtitle files into the DB:
```powershell
python scripts/import_subtitles.py
```
Ensure `DOSSIER_CLEAN` in that script points to your cleaned `.srt` folder.
- Run the subtitle cleaning locally (adjust paths inside `data/traitement.py` or call its functions programmatically):
```powershell
python data/traitement.py
```
Note: `data/traitement.py` contains a `__main__` section with hardcoded paths — edit paths before running or import the functions from another script.

**Gotchas / TODOs an agent should not assume**
- DB credentials are hardcoded in multiple places: `Api/database.py`, `scripts/import_subtitles.py`, `scripts/init_series_descriptions.py`. Keep them in sync or refactor to env vars before large changes.
- `scripts/import_subtitles.py` uses `ON CONFLICT (series_id, season, episode_number, language)` — that requires a unique index/constraint on those columns in the DB. If `ON CONFLICT` errors occur, add the appropriate unique constraint or change the upsert logic.
- There is no migration framework (no Alembic). Schema changes should be applied carefully — prefer adding a small helper script to run `Base.metadata.create_all` in dev or create SQL migration scripts for production.
- Search relies on simple substring matching and on the cleaning pipeline to normalize text. If you switch to Postgres full-text search or a different tokenizer, update both `data/traitement.py` and `Api/main.py` tokenization logic.

**Testing / manual checks**
- To manually test recommendation logic: run `python Api/recommendation.py` (it contains a small `__main__` demo that uses `SessionLocal`).
- Frontend expectations: `web/app.js` expects JSON responses matching the Pydantic models in `Api/schemas.py`. When modifying response shapes, update `web/app.js` accordingly.

If something here is missing or unclear (eg. local dev ports, alternate DB instances, or desired CI checks), tell me which area to expand and I will update this file.
