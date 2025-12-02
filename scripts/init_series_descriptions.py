# C:\Users\leogu\OneDrive\Bureau\cours\Semestre 5\SAE\scripts\init_series_descriptions.py

import psycopg2

DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "sae"
DB_USER = "sae_user"
DB_PASSWORD = "sae_password"

# Dictionnaire de descriptions par nom EXACT de série (tel qu'enregistré en base)
# (d’après tes dossiers : 24, 90210, battlestargalactica, betteroffted, etc.)
DESCRIPTIONS_SERIES = {
    "24": "Chaque saison suit 24 heures de la vie de Jack Bauer, agent antiterroriste, plongé dans complots, attentats et décisions impossibles en temps quasi réel.",
    "90210": "La vie de lycéens fortunés de Beverly Hills entre histoires de cœur, drames familiaux et soirées démesurées sur la côte californienne.",
    "battlestargalactica": "Les derniers survivants de l’humanité fuient à bord du vaisseau Battlestar Galactica, traqués par les Cylons, à la recherche d'une planète mythique : la Terre.",
    "betteroffted": "Comédie satirique sur Ted, cadre dans une énorme multinationale qui produit à peu près tout et surtout n’importe quoi, sans jamais se soucier de la morale.",
    "bionicwoman": "Après un terrible accident, Jaime Sommers est sauvée par des implants bioniques qui font d’elle une agente aux capacités surhumaines.",
    "bloodties": "Une ex-flic devenue détective privée s'allie à un vampire plusieurs fois centenaire pour résoudre des affaires où le surnaturel n’est jamais loin.",
    "bones": "Une anthropologue brillante et un agent du FBI unissent leurs forces pour résoudre des crimes à partir de restes humains, avec humour noir et tension permanente.",
    "breakingbad": "Un prof de chimie sans histoire se lance dans la production de méthamphétamine pour assurer l’avenir de sa famille, sombrant peu à peu dans la criminalité.",
    "burnnotice": "Viré de la CIA, l'espion Michael Westen utilise ses compétences pour aider les gens dans le besoin pendant qu’il cherche à comprendre pourquoi il a été grillé.",
    "californication": "Hank Moody, écrivain talentueux mais auto-destructeur, tente de jongler entre alcool, sexe, carrière en ruine et famille compliquée à Los Angeles.",
    "caprica": "Préquelle de Battlestar Galactica : deux familles assistent à la naissance des Cylons et aux premières dérives de l’intelligence artificielle.",
    "chuck": "Geek d’un magasin d’informatique, Chuck devient espion malgré lui lorsqu'une base de données secrète se retrouve téléchargée dans son cerveau.",
    "coldcase": "Une enquêtrice rouvre d’anciennes affaires non résolues pour tenter de rendre justice aux victimes en confrontant le passé au présent.",
    "community": "Un avocat déchu rejoint un community college et se retrouve au cœur d’un groupe d’étude délirant dans une parodie permanente de la pop culture.",
    "criminalminds": "Une équipe de profilers du FBI analyse les esprits des criminels pour anticiper leurs actes et arrêter des tueurs en série.",
    "cupid": "Un homme convaincu d’être Cupidon est chargé de réunir des couples pour regagner sa place parmi les dieux, sous la surveillance d’une psy sceptique.",
    "daybreak": "Un policier revit sans cesse la même journée, accusé de meurtre, et doit comprendre qui le piége et comment briser ce cycle temporel.",
    "demons": "À Londres, un adolescent découvre qu'il descend d’une lignée de chasseurs de démons et qu’il doit reprendre le flambeau pour protéger le monde.",
    "desperatehousewives": "Derrière les façades parfaites de Wisteria Lane, quatre voisines cachent secrets, drames et complots dans une banlieue américaine bien moins calme qu’elle n’y paraît.",
    "dexter": "Expert médico-légal le jour et tueur en série la nuit, Dexter canalise ses pulsions meurtrières en ne visant que d’autres criminels.",
    "dirt": "Lucy Spiller dirige un magazine people sans pitié et manipule célébrités et paparazzis pour obtenir les scoops les plus sales d’Hollywood.",
    "dirtysexymoney": "Un avocat idéaliste se retrouve à gérer les problèmes d'une famille extrêmement riche et scandaleuse, les Darling, à New York.",
    "doctorwho": "Un Seigneur du Temps excentrique voyage dans l’espace et le temps à bord du TARDIS, sauvant des civilisations et affrontant des monstres aussi étranges que variés.",
    "dollhouse": "Des agents programmés pour devenir n’importe qui accomplissent des missions secrètes, jusqu’au jour où l’une d’elles commence à se souvenir.",
    "eleventhhour": "Un scientifique brillant enquête pour le gouvernement sur des dérives scientifiques, des manipulations génétiques aux catastrophes technologiques.",
    "entourage": "Un jeune acteur hollywoodien vit la célébrité entouré de sa bande de potes et de son agent déchaîné, entre succès, égo et deals ratés.",
    "eureka": "Un shérif débarque dans une petite ville habitée uniquement par des génies, où chaque invention incontrôlée risque de détruire le monde.",
    "extras": "Deux figurants rêvent de devenir de vrais acteurs et enchaînent des petits rôles humiliants aux côtés de stars qui ne sont pas toujours sous leur meilleur jour.",
    "fearitself": "Série d’anthologie horrifique où chaque épisode propose une nouvelle histoire effrayante jouant avec les peurs modernes.",
    "flashforward": "Toute l’humanité s’évanouit pendant 137 secondes et voit un fragment de son futur. Une équipe d’agents enquête pour comprendre ce qui a provoqué ce phénomène.",
    "flashpoint": "Une unité d’élite de la police canadienne gère les crises extrêmes : prises d’otages, menaces de bombes, négociations impossibles.",
    "flightoftheconchords": "Deux musiciens néo-zélandais tentent de percer à New York, entre concerts foireux et chansons absurdes.",
    "fridaynightlights": "Dans une petite ville du Texas, l'équipe de football américain du lycée cristallise tous les espoirs, les tensions et les drames des habitants.",
    "fringe": "Une équipe spéciale du FBI enquête sur des phénomènes inexpliqués mêlant science de pointe, univers parallèles et complots massifs.",
    "futurama": "Un livreur de pizzas cryogénisé se réveille mille ans plus tard et part en livraison intergalactique avec un robot alcoolique et une cyclope.",
    "garyunmarried": "Gary, fraîchement divorcé, essaye de gérer ses enfants, son ex-femme envahissante et une nouvelle vie amoureuse qu’il ne maîtrise pas du tout.",
    "ghostwhisperer": "Melinda voit et entend les esprits. Elle les aide à résoudre leurs problèmes pour qu’ils puissent enfin reposer en paix.",
    "gossipgirl": "Dans l’Upper East Side de New York, la vie de lycéens richissimes est dévoilée par un blog anonyme : Gossip Girl.",
    "greek": "Dans une université américaine, les fraternités et sororités dictent la vie sociale, entre fêtes, rivalités et histoires de cœur.",
    "greysanatomy": "Des internes, résidents et chirurgiens vivent leurs histoires professionnelles et amoureuses dans un grand hôpital de Seattle.",
    "heroes": "Des personnes ordinaires découvrent qu’elles possèdent des pouvoirs extraordinaires et que leurs destins sont liés.",
    "house": "Le Dr Gregory House, médecin brillant et cynique, résout des cas médicaux mystérieux avec une équipe qu’il malmène autant qu’il admire.",
    "howimetyourmother": "Ted raconte à ses enfants comment il a rencontré leur mère, à travers les souvenirs de sa bande d'amis à New York.",
    "intreatment": "Un psychologue reçoit ses patients en séance, et livre ensuite ses propres doutes et fragilités à sa thérapeute.",
    "jekyll": "Un scientifique londonien découvre qu’il est l’héritier du Dr Jekyll et lutte contre une personnalité monstrueuse qui prend parfois le contrôle.",
    "jericho": "Une petite ville du Kansas tente de survivre et de comprendre ce qui se passe après une série d’explosions nucléaires aux États-Unis.",
    "johnfromcincinnati": "Une famille de surfeurs en crise voit sa vie bouleversée par l’arrivée d’un étranger mystérieux aux pouvoirs énigmatiques.",
    "knightrider": "Un justicier solitaire lutte contre le crime au volant de KITT, une voiture intelligente bourrée de gadgets.",
    "kylexy": "Un adolescent sans nombril, amnésique, doté d’aptitudes exceptionnelles, est recueilli par une famille et cherche à découvrir qui il est.",
    "legendoftheseeker": "Un jeune forestier découvre qu’il est l’Élu destiné à vaincre un tyran maléfique dans un monde de magie et de prophéties.",
    "leverage": "Une équipe d’anciens arnaqueurs utilise ses talents pour faire tomber des puissants corrompus, en montant des coups élaborés.",
    "lietome": "Spécialiste du langage corporel, le Dr Cal Lightman détecte les mensonges pour aider la police et le gouvernement.",
    "life": "Un policier injustement emprisonné pendant des années est innocenté et retourne au travail, habité par une philosophie zen et un désir de vérité.",
    "lost": "Les survivants d’un crash d’avion tentent de s’organiser sur une île remplie de mystères, de dangers et de secrets temporels.",
    "madmen": "Dans le New York des années 60, des publicitaires charismatiques naviguent entre ambition, sexisme et grandes campagnes créatives.",
    "mastersofscifi": "Série d’anthologie de science-fiction adaptant des nouvelles d’auteurs célèbres, chaque épisode explorant un futur possible.",
    "medium": "Allison DuBois, mère de famille, voit les morts en rêve et aide le procureur à résoudre des enquêtes criminelles.",
    "melroseplace": "Dans un immeuble branché de Los Angeles, les romances, trahisons et drames s’enchaînent entre voisins.",
    "mental": "Un psychiatre peu conventionnel utilise des méthodes originales pour atteindre ses patients dans un hôpital spécialisé.",
    "merlin": "Dans un Camelot où la magie est interdite, le jeune Merlin doit protéger Arthur tout en cachant ses pouvoirs.",
    "moonlight": "Un détective privé vampire enquête à Los Angeles tout en luttant contre sa nature et ses sentiments pour une journaliste humaine.",
    "mynameisearl": "Après un déclic karmique, Earl décide de réparer toutes les mauvaises actions qu’il a commises dans sa vie, une liste à la main.",
    "ncis": "Une équipe d’agents spéciaux enquête sur les crimes liés à la marine et aux marines américains.",
    "ncislosangeles": "Branche de NCIS basée à Los Angeles, où une unité d’infiltration traque terroristes et criminels internationaux sur la côte Ouest.",
}


def genere_description(nom: str) -> str:
    """
    Renvoie la description de la série si connue,
    sinon une description générique basée sur le nom.
    """
    key = nom.strip().lower().replace(" ", "").replace("-", "").replace("_", "")

    # Essayer de matcher dans le dictionnaire en normalisant un minimum
    for serie_name, desc in DESCRIPTIONS_SERIES.items():
        normalized = serie_name.strip().lower().replace(" ", "").replace("-", "").replace("_", "")
        if normalized == key:
            return desc

    # description générique
    return (
        f"\"{nom}\" est une série télévisée dont les intrigues et les thèmes sont "
        f"reconstitués à partir des dialogues présents dans les sous-titres. "
        f"Ce moteur de recherche utilise ces répliques pour retrouver les épisodes les plus pertinents."
    )


def main():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )
    conn.autocommit = False
    cur = conn.cursor()

    try:
        cur.execute("SELECT id, name, description FROM series ORDER BY id;")
        rows = cur.fetchall()

        for sid, name, desc in rows:
            if desc is not None and desc.strip() != "":
                print(f"[SKIP] {sid} - {name} (description déjà présente)")
                continue

            new_desc = genere_description(name)
            cur.execute(
                "UPDATE series SET description = %s WHERE id = %s;",
                (new_desc, sid),
            )
            print(f"[OK] {sid} - {name} : description mise à jour")

        conn.commit()
        print("\nMise à jour des descriptions terminée.")

    except Exception as e:
        conn.rollback()
        print("ERREUR, rollback :", e)

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
