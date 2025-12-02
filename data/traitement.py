import re
import unicodedata
from pathlib import Path


# -----------------------------
# Fonction pour enlever les accents
# -----------------------------

def supprimer_accents(texte: str) -> str:
    """
    Transforme les lettres accentuées en lettres simples :
    é -> e, à -> a, ç -> c, etc.
    """
    texte_normalise = unicodedata.normalize("NFD", texte)
    texte_sans_accents = "".join(
        ch for ch in texte_normalise
        if unicodedata.category(ch) != "Mn"  # Mn = marque diacritique (accent)
    )
    return texte_sans_accents


# -----------------------------
# Stopwords français + anglais (sans accents)
# -----------------------------

STOPWORDS_FR = {
    "alors", "au", "aucuns", "aussi", "autre", "avant", "avec", "avoir", "bon",
    "car", "ce", "cela", "ces", "ceux", "chaque", "ci", "comme", "comment",
    "dans", "des", "du", "dedans", "dehors", "depuis", "devrait", "doit",
    "donc", "dos", "droite", "debut", "elle", "elles", "en", "encore", "essai",
    "est", "et", "eu", "fait", "faites", "fois", "font", "force",
    "haut", "hors", "ici", "il", "ils", "je", "juste",
    "la", "le", "les", "leur", "ma", "maintenant", "mais", "mes", "mine",
    "moins", "mon", "mot",
    "ni", "nommes", "notre", "nous", "nouveaux",
    "ou",
    "par", "parce", "parole", "pas", "personnes", "peut", "peu", "piece",
    "plupart", "pour", "pourquoi",
    "quand", "que", "quel", "quelle", "quelles", "quels", "qui", "quoi",
    "sans", "ses", "seulement", "si", "sien", "son", "sont", "sous", "soyez",
    "sujet", "sur",
    "ta", "tandis", "tellement", "tels", "tes", "ton", "tous", "tout", "trop",
    "tres", "tu",
    "valeur", "voie", "voient", "vont", "votre", "vous", "vu",
    "y", "a", "etaient", "etat", "etions", "ete", "etre",
    # oral courant
    "ouais", "ouai", "ouaip", "hein", "bah", "ben",
    "euh", "mmh", "hum"
}

STOPWORDS_EN = {
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "but", "by",
    "can", "could",
    "did", "do", "does",
    "for", "from",
    "had", "has", "have", "he", "her", "here", "hers", "him", "his", "how",
    "i", "if", "in", "into", "is", "it", "its", "itself",
    "just",
    "me", "more", "most", "my", "myself",
    "no", "nor", "not",
    "of", "off", "on", "once", "only", "or", "other", "our", "ours", "ourselves",
    "out", "over", "own",
    "same", "she", "should", "so", "some", "such",
    "than", "that", "the", "their", "theirs", "them", "themselves",
    "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up",
    "very",
    "was", "we", "were", "what", "when", "where", "which", "while", "who",
    "whom", "why", "will", "with",
    "you", "your", "yours", "yourself", "yourselves",
    # dialogue
    "yeah", "yep", "nope", "uh", "uhh", "uhm", "hmm"
}

ALL_STOPWORDS = STOPWORDS_FR | STOPWORDS_EN


# -----------------------------
# Fonction de nettoyage d'un texte SRT
# -----------------------------

def nettoyer_texte_srt(texte: str) -> str:
    # Normalisation des retours à la ligne
    texte = texte.replace("\r\n", "\n").replace("\r", "\n")

    # Suppression des balises HTML simples type <i>...</i>
    texte = re.sub(r"<[^>]+>", " ", texte)

    lignes_nettoyees = []

    for ligne in texte.split("\n"):
        l = ligne.strip()

        # Ligne vide
        if not l:
            continue

        # Numéro de réplique (ligne composée uniquement de chiffres)
        if re.fullmatch(r"\d+", l):
            continue

        # Timestamps du style 00:01:23,456 --> 00:01:25,678
        if "-->" in l:
            continue

        lignes_nettoyees.append(l)

    # Texte concaténé
    texte = " ".join(lignes_nettoyees)

    # Passage en minuscule
    texte = texte.lower()

    # *** ICI on enlève les accents (événements -> evenements, téléphone -> telephone) ***
    texte = supprimer_accents(texte)

    # On garde les lettres a-z et l'apostrophe, le reste devient espace
    texte = re.sub(r"[^a-z']+", " ", texte)

    # Tokenisation
    tokens = texte.split()

    # Suppression des stopwords et des tokens trop courts
    tokens_filtres = [
        tok for tok in tokens
        if tok not in ALL_STOPWORDS and len(tok) > 1
    ]

    # Nettoyage des apostrophes en début/fin de mot
    tokens_filtres = [tok.strip("'") for tok in tokens_filtres if tok.strip("'")]

    return " ".join(tokens_filtres)


# -----------------------------
# Parcours des dossiers
# -----------------------------

def lire_fichier_texte(path: Path) -> str:
    """
    Lit un fichier texte en essayant d'abord utf-8, puis latin-1 si besoin.
    Ça évite de perdre les caractères accentués.
    """
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")


def nettoyer_dossier_sous_titres(dossier_entree: str, dossier_sortie: str) -> None:
    dossier_entree = Path(dossier_entree)
    dossier_sortie = Path(dossier_sortie)

    for chemin_srt in dossier_entree.rglob("*.srt"):
        # chemin relatif par rapport au dossier d'entrée
        relatif = chemin_srt.relative_to(dossier_entree)
        chemin_sortie = dossier_sortie / relatif

        # Création des sous-dossiers si besoin
        chemin_sortie.parent.mkdir(parents=True, exist_ok=True)

        # Lecture du fichier d'entrée (en gardant les accents)
        contenu = lire_fichier_texte(chemin_srt)

        # Nettoyage
        texte_nettoye = nettoyer_texte_srt(contenu)

        # Écriture du fichier nettoyé
        chemin_sortie.write_text(texte_nettoye, encoding="utf-8")

        print(f"Nettoye : {chemin_srt} -> {chemin_sortie}")


if __name__ == "__main__":
    # Chemins que tu m'as donnés
    DOSSIER_ENTREE = r"C:\Users\leogu\Desktop\SAE\data\sous-titres"        # .srt bruts
    DOSSIER_SORTIE = r"C:\Users\leogu\Desktop\SAE\data\sous-titre-cleaned"  # .srt nettoyés

    nettoyer_dossier_sous_titres(DOSSIER_ENTREE, DOSSIER_SORTIE)
