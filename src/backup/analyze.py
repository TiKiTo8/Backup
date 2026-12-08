from pathlib import Path


def taille_lisible(octets: int) -> str:
    """Transforme un nombre d'octets en texte lisible (ex: 1.5 Mo)."""
    taille = float(octets)
    for unite in ["o", "Ko", "Mo", "Go"]:
        if taille < 1024:
            return f"{taille:.1f} {unite}"
        taille = taille / 1024
    return f"{taille:.1f} To"


def taille_totale(fichiers: list[Path]) -> int:
    total = 0
    for fichier in fichiers:
        total += fichier.stat().st_size
    return total


def top_fichiers(fichiers: list[Path], n: int = 10) -> list[tuple[Path, int]]:
    """Renvoie les n plus gros fichiers avec leur taille, du plus gros au plus petit."""
    avec_taille = [(fichier, fichier.stat().st_size) for fichier in fichiers]
    avec_taille.sort(key=lambda element: element[1], reverse=True)
    return avec_taille[:n]


def par_extension(fichiers: list[Path]) -> dict[str, dict[str, int]]:
    """Compte le nombre de fichiers et la taille totale pour chaque extension."""
    resultat = {}
    for fichier in fichiers:
        extension = fichier.suffix.lower()
        if extension == "":
            extension = "(aucune)"

        if extension not in resultat:
            resultat[extension] = {"nombre": 0, "taille": 0}

        resultat[extension]["nombre"] += 1
        resultat[extension]["taille"] += fichier.stat().st_size

    # tri par taille totale, la plus grosse extension en premier
    trie = sorted(resultat.items(), key=lambda e: e[1]["taille"], reverse=True)
    return dict(trie)
