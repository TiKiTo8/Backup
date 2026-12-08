import hashlib
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def hash_fichier(chemin: Path) -> str:
    """Calcule le SHA-256 d'un fichier en le lisant par morceaux."""
    sha = hashlib.sha256()
    with open(chemin, "rb") as f:
        morceau = f.read(65536)
        while morceau:
            sha.update(morceau)
            morceau = f.read(65536)
    return sha.hexdigest()


def trouver_doublons(fichiers: list[Path]) -> list[list[Path]]:
    """Renvoie les groupes de fichiers qui ont exactement le même contenu.

    On regroupe d'abord par taille (rapide), puis on calcule le hash
    seulement pour les fichiers qui ont la même taille qu'un autre.
    """
    par_taille = {}
    for fichier in fichiers:
        taille = fichier.stat().st_size
        if taille == 0:
            continue  # on ignore les fichiers vides
        par_taille.setdefault(taille, []).append(fichier)

    par_hash = {}
    for groupe in par_taille.values():
        if len(groupe) < 2:
            continue
        for fichier in groupe:
            try:
                empreinte = hash_fichier(fichier)
            except OSError as erreur:
                logger.warning("Impossible de lire %s : %s", fichier, erreur)
                continue
            par_hash.setdefault(empreinte, []).append(fichier)

    return [groupe for groupe in par_hash.values() if len(groupe) > 1]


def place_perdue(groupes: list[list[Path]]) -> int:
    """Octets gaspillés par les doublons (on garde un exemplaire par groupe)."""
    total = 0
    for groupe in groupes:
        total += groupe[0].stat().st_size * (len(groupe) - 1)
    return total
