import logging
import sqlite3
from collections.abc import Iterable

from backup.models import FileInfo

logger = logging.getLogger(__name__)


# Ouvre la bdd et renvoie la connexion.

def init_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL UNIQUE,
            size INTEGER NOT NULL,
            mtime REAL NOT NULL,
            extension TEXT,
            sha256 TEXT,
            mime TEXT
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_files_sha256 ON files(sha256)")
    conn.commit()
    return conn


# Enregistre les fichiers en base et renvoie combien il y en a.
def save_files(conn: sqlite3.Connection, files: Iterable[FileInfo]) -> int:
    rows = [(f.path, f.size, f.mtime, f.extension, f.sha256, f.mime) for f in files]
    conn.executemany(
        "INSERT OR REPLACE INTO files (path, size, mtime, extension, sha256, mime) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    logger.info("%d fichiers enregistrés en base", len(rows))
    return len(rows)
