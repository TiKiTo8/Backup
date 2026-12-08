import logging
import shutil
from datetime import datetime
from pathlib import Path

from tqdm import tqdm

from backup.models import FileInfo

logger = logging.getLogger(__name__)


def deja_sauvegarde(fichier: Path, copie: Path) -> bool:
    """Vrai si la copie existe déjà avec la même taille et la même date."""
    if not copie.exists():
        return False
    infos_source = fichier.stat()
    infos_copie = copie.stat()
    meme_taille = infos_source.st_size == infos_copie.st_size
    meme_date = int(infos_source.st_mtime) == int(infos_copie.st_mtime)
    return meme_taille and meme_date


def faire_backup(
    fichiers: list[FileInfo],
    source: str | Path,
    destination: str | Path,
    horodatage: bool = True,
    incremental: bool = False,
) -> dict:
    """Copie les fichiers de source vers destination en gardant l'arborescence.

    Renvoie un résumé : dossier créé, nombre de fichiers copiés, ignorés et en erreur.
    """
    source = Path(source)
    destination = Path(destination)

    if horodatage:
        nom = "backup_" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        dossier_backup = destination / nom
    else:
        dossier_backup = destination

    dossier_backup.mkdir(parents=True, exist_ok=True)
    logger.info("Sauvegarde de %s vers %s", source, dossier_backup)

    resume = {"dossier": dossier_backup, "copies": 0, "ignores": 0, "erreurs": 0}

    for info in tqdm(fichiers, desc="Sauvegarde", unit="fichier"):
        fichier = Path(info.path)
        try:
            chemin_relatif = fichier.relative_to(source)
        except ValueError:
            logger.warning("%s n'est pas dans %s, ignoré", fichier, source)
            resume["erreurs"] += 1
            continue

        copie = dossier_backup / chemin_relatif

        if incremental and deja_sauvegarde(fichier, copie):
            resume["ignores"] += 1
            continue

        try:
            copie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fichier, copie)
            resume["copies"] += 1
        except PermissionError:
            logger.error("Pas les droits pour copier %s", fichier)
            resume["erreurs"] += 1
        except FileNotFoundError:
            logger.error("%s a disparu pendant la sauvegarde", fichier)
            resume["erreurs"] += 1
        except OSError as erreur:
            logger.error("Erreur sur %s : %s", fichier, erreur)
            resume["erreurs"] += 1

    logger.info(
        "Terminé : %d copiés, %d ignorés, %d erreurs",
        resume["copies"],
        resume["ignores"],
        resume["erreurs"],
    )
    return resume
