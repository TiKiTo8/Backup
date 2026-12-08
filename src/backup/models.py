from dataclasses import dataclass


@dataclass
class FileInfo:
    path: str
    size: int
    mtime: float
    extension: str
    sha256: str | None
    mime: str | None