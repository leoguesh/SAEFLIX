import re
import psycopg2
from pathlib import Path

# ---- CONFIG ----

DOSSIER_CLEAN = Path(
    r"C:\Users\leogu\OneDrive\Bureau\cours\Semestre 5\SAE\data\sous-titre-cleaned"
)

DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "sae"
DB_USER = "sae_user"
DB_PASSWORD = "sae_password"


# ---- PARSING DES FICHIERS ----

def parse_filename(path: Path):
    """
    Essaie de deviner:
      - nom de la série
      - saison
      - numéro d'épisode
      - langue
    à partir du nom de fichier.

    Ex attendus:
      Lost_S01E01_fr.srt
      BreakingBad.s01e02.en.srt
    """
    name = path.stem  # sans extension
    parent_series = path.parent.name

    m = re.search(
        r"(?i)(?P<series>.+?)"
        r"[ ._-]+s(?P<season>\d{1,2})e(?P<episode>\d{1,2})"
        r"(?:[ ._-]+(?P<lang>[a-z]{2}))?",
        name,
    )

    if m:
        series = m.group("series")
        season = int(m.group("season"))
        episode = int(m.group("episode"))
        lang = m.group("lang") or "xx"
        return series.strip(), season, episode, lang.lower()

    # fallback : on ne trouve pas SxxExx -> on prend le nom du dossier comme série
    series = parent_series
    season = None
    episode = None

    name_lower = name.lower()
    if "fr" in name_lower:
        lang = "fr"
    elif "en" in name_lower:
        lang = "en"
    else:
        lang = "xx"

    return series.strip(), season, episode, lang


# ---- DB UTILS ----

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def get_or_create_series(cur, name: str):
    cur.execute("SELECT id FROM series WHERE name = %s", (name,))
    row = cur.fetchone()
    if row:
        return row[0]

    cur.execute(
        "INSERT INTO series (name) VALUES (%s) RETURNING id",
        (name,),
    )
    series_id = cur.fetchone()[0]
    return series_id


def insert_episode(cur, series_id, season, episode_number, lang, file_path, cleaned_text):
    cur.execute(
        """
        INSERT INTO episodes (
            series_id, season, episode_number, language, file_path, cleaned_text
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (series_id, season, episode_number, language)
        DO UPDATE SET
            file_path = EXCLUDED.file_path,
            cleaned_text = EXCLUDED.cleaned_text
        """,
        (series_id, season, episode_number, lang, str(file_path), cleaned_text),
    )


# ---- SCRIPT PRINCIPAL ----

def main():
    conn = get_connection()
    conn.autocommit = False
    cur = conn.cursor()

    try:
        count = 0
        for path in DOSSIER_CLEAN.rglob("*.srt"):
            with path.open("r", encoding="utf-8") as f:
                cleaned_text = f.read().strip()

            if not cleaned_text:
                continue

            series_name, season, episode_number, lang = parse_filename(path)
            series_id = get_or_create_series(cur, series_name)

            insert_episode(
                cur,
                series_id=series_id,
                season=season,
                episode_number=episode_number,
                lang=lang,
                file_path=path,
                cleaned_text=cleaned_text,
            )

            count += 1
            print(
                f"[OK] {path} -> serie='{series_name}', "
                f"S{season}E{episode_number}, lang={lang}"
            )

        conn.commit()
        print(f"\nImport terminé : {count} fichiers insérés/mis à jour.")

    except Exception as e:
        conn.rollback()
        print("ERREUR, rollback :", e)

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
