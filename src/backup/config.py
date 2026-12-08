import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")
KNOWN_KEYS = {"sources", "destination", "exclude", "database", "log_file", "log_level"}


DEFAULT_CONFIG = """\
# Dossiers à sauvegarder (obligatoire)
sources:
  - ~/Documents

# Où copier les fichiers
destination: backups

# Fichiers ignorés (patterns de type *.tmp)
exclude:
  - "*.tmp"
  - "__pycache__"
  - ".git"

database: backup.db
log_file: logs/backup.log
log_level: INFO  # DEBUG, INFO, WARNING ou ERROR
"""


class ConfigError(Exception):
    """Configuration absente, illisible ou invalide."""


@dataclass(frozen=True)
class Config:
    sources: tuple[Path, ...]
    destination: Path = Path("backups")
    exclude: tuple[str, ...] = ()
    database: Path = Path("backup.db")
    log_file: Path = Path("logs/backup.log")
    log_level: str = "INFO"


def _read(path: Path) -> object:
    suffix = path.suffix.lower()
    if suffix not in {".json", ".yml", ".yaml"}:
        raise ConfigError(
            f"Format non supporté : {path.suffix!r} (attendu : .yml, .yaml ou .json)"
        )
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"Impossible de lire {path} : {exc.strerror}") from exc
    try:
        return json.loads(text) if suffix == ".json" else yaml.safe_load(text)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise ConfigError(f"{path} n'est pas un fichier valide : {exc}") from exc


def _str_list(data: dict[Any, Any], key: str) -> tuple[str, ...]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ConfigError(f"'{key}' doit être une liste de textes")
    return tuple(value)


def _path(data: dict[Any, Any], key: str, default: Path) -> Path:
    value = data.get(key, default)
    if not isinstance(value, str | Path):
        raise ConfigError(f"'{key}' doit être un chemin (texte)")
    return Path(value).expanduser()


def load_config(path: Path) -> Config:
    """Charge et valide le fichier de configuration. Lève ConfigError sinon."""
    data = _read(path)
    if not isinstance(data, dict):
        raise ConfigError(f"{path} doit contenir des paires clé: valeur")

    unknown = set(data) - KNOWN_KEYS
    if unknown:
        raise ConfigError(f"Clés inconnues : {', '.join(sorted(map(str, unknown)))}")

    sources = _str_list(data, "sources")
    if not sources:
        raise ConfigError("'sources' est obligatoire et ne peut pas être vide")

    level = str(data.get("log_level", Config.log_level)).upper()
    if level not in LOG_LEVELS:
        raise ConfigError(f"'log_level' doit être l'un de : {', '.join(LOG_LEVELS)}")

    return Config(
        sources=tuple(Path(s).expanduser() for s in sources),
        destination=_path(data, "destination", Config.destination),
        exclude=_str_list(data, "exclude"),
        database=_path(data, "database", Config.database),
        log_file=_path(data, "log_file", Config.log_file),
        log_level=level,
    )


def write_default_config(path: Path, *, force: bool = False) -> None:
    """Crée un fichier de configuration par défaut. N'écrase pas sans ``force``."""
    if path.suffix.lower() not in {".yml", ".yaml"}:
        raise ConfigError("Le modèle est en YAML : utilisez .yml ou .yaml")
    try:
        with path.open("w" if force else "x", encoding="utf-8") as file:
            file.write(DEFAULT_CONFIG)
    except FileExistsError as exc:
        raise ConfigError(f"{path} existe déjà (--force pour l'écraser)") from exc
    except OSError as exc:
        raise ConfigError(f"Impossible d'écrire {path} : {exc.strerror}") from exc
