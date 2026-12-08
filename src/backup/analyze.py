from backup.models import FileInfo


def taille_lisible(octets: int) -> str:
    """Transforme des octets en texte lisible (ex : 1.5 Mo)."""
    taille = float(octets)
    unites = ["o", "Ko", "Mo", "Go"]
    # on divise par 1024 tant que c'est trop grand et on s'arrete a la bonne unite
    for unite in unites:
        if taille <= 1023:
            return f"{taille:.1f} {unite}"
        taille = taille / 1024
    # au dela des Go on finit en To
    return f"{taille:.1f} To"


def taille_totale(fichiers: list[FileInfo]) -> int:
    total = 0
    for fichier in fichiers:
        total = total + fichier.size
    return total


def trier_par_taille(fichier: FileInfo) -> int:
    return fichier.size


def top_fichiers(fichiers: list[FileInfo], n: int = 10) -> list[FileInfo]:
    """Renvoie les n plus gros fichiers, du plus gros au plus petit."""
    tries = sorted(fichiers, key=trier_par_taille, reverse=True)
    return tries[:n]


def par_extension(fichiers: list[FileInfo]) -> dict[str, dict[str, int]]:
    """Compte le nombre de fichiers et la taille pour chaque extension."""
    resultat: dict[str, dict[str, int]] = {}
    for fichier in fichiers:
        extension = fichier.extension
        # pas d'extension, on la range quand meme pour la compter
        if extension == "":
            extension = "(aucune)"

        if extension not in resultat:
            resultat[extension] = {"nombre": 0, "taille": 0}

        resultat[extension]["nombre"] = resultat[extension]["nombre"] + 1
        resultat[extension]["taille"] = resultat[extension]["taille"] + fichier.size

    # la plus grosse extension en premier
    trie = sorted(resultat.items(), key=lambda e: e[1]["taille"], reverse=True)
    # print(trie)  # debug
    resultat_trie = dict(trie)
    return resultat_trie
