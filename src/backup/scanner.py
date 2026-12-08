import fnmatch
import os
from collections.abc import Iterator
from pathlib import Path

from backup.models import FileInfo


def is_excluded(name: str, exclude: list[str]) -> bool:
    return any(fnmatch.fnmatch(name, pattern) for pattern in exclude)


def scan(sources: list[str], exclude: list[str] | None = None) -> Iterator[FileInfo]:
    exclude = exclude or []
    for source in sources:
        for root, dirs, files in os.walk(source):
            dirs[:] = [d for d in dirs if not is_excluded(d, exclude)]
            for name in files:
                if is_excluded(name, exclude):
                    continue
                path = Path(root) / name
                stat = path.stat()
                yield FileInfo(
                    path=str(path),
                    size=stat.st_size,
                    mtime=stat.st_mtime,
                    extension=path.suffix.lower(),
                    sha256=None,
                    mime=None,
                )