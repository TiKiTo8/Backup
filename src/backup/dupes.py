import hashlib
import logging

from backup.models import FileInfo

logger = logging.getLogger(__name__)


def hash_fichier(chemin: str) -> str:
    """Calcule le SHA-256 d'un fichier en le lisant par morceaux."""
    sha = hashlib.sha256()
    with open(chemin, "rb") as f:
        morceau = f.read(65536)
        while morceau:
            sha.update(morceau)
            morceau = f.read(65536)
    return sha.hexdigest()


def trouver_doublons(fichiers: list[FileInfo]) -> list[list[FileInfo]]:
    """Renvoie les groupes de fichiers qui ont exactement le même contenu.

    On regroupe d'abord par taille (rapide), puis on calcule le hash
    seulement pour les fichiers qui ont la même taille qu'un autre.
    Le hash calculé est aussi rangé dans fichier.sha256.
    """
    par_taille: dict[int, list[FileInfo]] = {}
    for fichier in fichiers:
        if fichier.size == 0:
            continue  # on ignore les fichiers vides
        par_taille.setdefault(fichier.size, []).append(fichier)

    par_hash: dict[str, list[FileInfo]] = {}
    for groupe in par_taille.values():
        if len(groupe) < 2:
            continue
        for fichier in groupe:
            if fichier.sha256 is None:
                try:
                    fichier.sha256 = hash_fichier(fichier.path)
                except OSError as erreur:
                    logger.warning("Impossible de lire %s : %s", fichier.path, erreur)
                    continue
            par_hash.setdefault(fichier.sha256, []).append(fichier)

    return [groupe for groupe in par_hash.values() if len(groupe) > 1]


def place_perdue(groupes: list[list[FileInfo]]) -> int:
    """Octets gaspillés par les doublons (on garde un exemplaire par groupe)."""
    total = 0
    for groupe in groupes:
        total += groupe[0].size * (len(groupe) - 1)
    return total
