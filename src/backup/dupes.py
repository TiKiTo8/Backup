import hashlib
import logging

from backup.models import FileInfo

logger = logging.getLogger(__name__)


def hash_fichier(chemin: str) -> str:
    """Renvoie le sha256 du fichier, lu par petits bouts."""
    sha = hashlib.sha256()
    with open(chemin, "rb") as f:
        # 65536 octets d'un coup, sinon un gros fichier rempli la ram
        morceau = f.read(65536)
        while morceau:
            sha.update(morceau)
            morceau = f.read(65536)
    return sha.hexdigest()


def trouver_doublons(fichiers: list[FileInfo]) -> list[list[FileInfo]]:
    """Renvoie les groupes de fichiers qui ont exactement le meme contenu."""
    # on regroupe d'abord par taille, c'est bien plus rapide que de hasher tout
    par_taille: dict[int, list[FileInfo]] = {}
    for fichier in fichiers:
        # un fichier vide ressemble a tous les autres vides, on le laisse de cote
        if fichier.size == 0:
            continue
        if fichier.size in par_taille:
            par_taille[fichier.size].append(fichier)
        else:
            par_taille[fichier.size] = [fichier]

    # ensuite on hash, mais seulement les tailles qui reviennent plusieurs fois
    par_hash: dict[str, list[FileInfo]] = {}
    for groupe in par_taille.values():
        # groupe tout seul, y a rien a comparer
        if len(groupe) < 2:
            continue
        for fichier in groupe:
            # si le hash est deja la on le refait pas
            if fichier.sha256 is None:
                try:
                    fichier.sha256 = hash_fichier(fichier.path)
                except OSError as erreur:
                    logger.warning("impossible de lire %s : %s", fichier.path, erreur)
                    continue
            if fichier.sha256 in par_hash:
                par_hash[fichier.sha256].append(fichier)
            else:
                par_hash[fichier.sha256] = [fichier]

    # on garde que les groupes avec au moins deux fichiers
    resultat: list[list[FileInfo]] = []
    for groupe in par_hash.values():
        if len(groupe) > 1:
            resultat.append(groupe)
    return resultat


def place_perdue(groupes: list[list[FileInfo]]) -> int:
    """Octets perdus par les doublons, on garde un exemplaire par groupe."""
    total = 0
    for groupe in groupes:
        # un exemplaire est gardé, donc on compte ceux en trop
        en_trop = len(groupe) - 1
        total += groupe[0].size * en_trop
    return total
