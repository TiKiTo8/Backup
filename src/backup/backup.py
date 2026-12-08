import logging
import shutil
from datetime import datetime
from pathlib import Path

from tqdm import tqdm

from backup.models import FileInfo

logger = logging.getLogger(__name__)


def deja_sauvegarde(fichier: Path, copie: Path) -> bool:
    """Vrai si la copie est deja la avec la meme taille et la meme date."""
    # pas de copie, donc rien a comparer
    if not copie.exists():
        return False

    # on compare la taille
    taille1 = fichier.stat().st_size
    taille2 = copie.stat().st_size

    # puis la date de modif
    date1 = int(fichier.stat().st_mtime)
    date2 = int(copie.stat().st_mtime)

    # si tout est pareil on considere que c'est deja sauvegardé
    return taille1 == taille2 and date1 == date2


def faire_backup(
    fichiers: list[FileInfo],
    source: str | Path,
    destination: str | Path,
    horodatage: bool = True,
    incremental: bool = False,
) -> dict:
    """Copie les fichiers vers la destination en gardant l'arborescence."""
    source = Path(source)
    destination = Path(destination)

    if horodatage is True:
        date = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        dossier_backup = destination / ("backup_" + date)
    else:
        dossier_backup = destination

    dossier_backup.mkdir(parents=True, exist_ok=True)
    logger.info("Sauvegarde de %s vers %s", source, dossier_backup)

    nb_copies = 0
    nb_ignores = 0
    nb_erreurs = 0

    # TODO: gerer aussi les liens symboliques un jour
    for i in tqdm(range(len(fichiers)), desc="Sauvegarde", unit="fichier"):
        fichier = Path(fichiers[i].path)

        # atention, relative_to plante si le fichier est pas dans la source
        try:
            chemin_relatif = fichier.relative_to(source)
        except ValueError:
            logger.warning("%s est pas dans %s, on l'ignore", fichier, source)
            nb_erreurs = nb_erreurs + 1
            continue

        copie = dossier_backup / chemin_relatif

        try:
            if incremental is True and deja_sauvegarde(fichier, copie):
                logger.debug("deja sauvegarde : %s", chemin_relatif)
                nb_ignores = nb_ignores + 1
                continue
            # on cree les dossiers avant, sinon copy2 sait pas ou ecrire
            try:
                copie.parent.mkdir(parents=True, exist_ok=True)
            except OSError as erreur:
                logger.debug("mkdir a echoue sur %s : %s", copie.parent, erreur)
            shutil.copy2(fichier, copie)
            nb_copies = nb_copies + 1
        except PermissionError:
            logger.error("pas les droits pour copier %s", fichier)
            nb_erreurs = nb_erreurs + 1
        except FileNotFoundError:
            logger.error("%s a disparu pendant la sauvgarde", fichier)
            nb_erreurs = nb_erreurs + 1
        except OSError as erreur:
            logger.error("erreur sur %s : %s", fichier, erreur)
            nb_erreurs = nb_erreurs + 1

    logger.info(
        "Termine : %d copies, %d ignores, %d erreurs",
        nb_copies,
        nb_ignores,
        nb_erreurs,
    )
    return {
        "dossier": dossier_backup,
        "copies": nb_copies,
        "ignores": nb_ignores,
        "erreurs": nb_erreurs,
    }
