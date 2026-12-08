from backup.models import FileInfo


def taille_lisible(octets: int) -> str:
    """Transforme un nombre d'octets en texte lisible (ex: 1.5 Mo)."""
    taille = float(octets)
    for unite in ["o", "Ko", "Mo", "Go"]:
        if taille < 1024:
            return f"{taille:.1f} {unite}"
        taille = taille / 1024
    return f"{taille:.1f} To"


def taille_totale(fichiers: list[FileInfo]) -> int:
    total = 0
    for fichier in fichiers:
        total += fichier.size
    return total


def top_fichiers(fichiers: list[FileInfo], n: int = 10) -> list[FileInfo]:
    """Renvoie les n plus gros fichiers, du plus gros au plus petit."""
    tries = sorted(fichiers, key=lambda f: f.size, reverse=True)
    return tries[:n]


def par_extension(fichiers: list[FileInfo]) -> dict[str, dict[str, int]]:
    """Compte le nombre de fichiers et la taille totale pour chaque extension."""
    resultat: dict[str, dict[str, int]] = {}
    for fichier in fichiers:
        extension = fichier.extension
        if extension == "":
            extension = "(aucune)"

        if extension not in resultat:
            resultat[extension] = {"nombre": 0, "taille": 0}

        resultat[extension]["nombre"] += 1
        resultat[extension]["taille"] += fichier.size

    # tri par taille totale, la plus grosse extension en premier
    trie = sorted(resultat.items(), key=lambda e: e[1]["taille"], reverse=True)
    return dict(trie)
