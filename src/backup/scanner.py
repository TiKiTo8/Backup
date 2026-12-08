import fnmatch
import logging
import mimetypes
import os
from collections.abc import Iterator
from pathlib import Path

from backup.dupes import hash_fichier
from backup.models import FileInfo

logger = logging.getLogger(__name__)


# Dit si un nom doit être ignoré
def is_excluded(name: str, exclude: list[str]) -> bool:
    return any(fnmatch.fnmatch(name, pattern) for pattern in exclude)


#c'est pour faire un avertissement lorsqu'un dossier est introuvable
def log_walk_error(erreur: OSError) -> None:
    logger.warning("Dossier illisible : %s", erreur)


# Parcourt les dossiers et donne un FileInfo par fichier trouvé un par un merci yield
def scan(
    sources: list[str],
    exclude: list[str] | None = None,
    with_hash: bool = False,
) -> Iterator[FileInfo]:
    exclude = exclude or []
    for source in sources:
        for root, dirs, files in os.walk(source, onerror=log_walk_error):
            dirs[:] = [d for d in dirs if not is_excluded(d, exclude)]
            for name in files:
                if is_excluded(name, exclude):
                    continue
                path = Path(root) / name
                try:
                    stat = path.stat()
                    sha256 = hash_fichier(str(path)) if with_hash else None
                except OSError as erreur:
                    logger.warning("Impossible de lire %s : %s", str(path), erreur)
                    continue
                mime, _ = mimetypes.guess_type(str(path))
                yield FileInfo(
                    path=str(path),
                    size=stat.st_size,
                    mtime=stat.st_mtime,
                    extension=path.suffix.lower(),
                    sha256=sha256,
                    mime=mime,
                )
