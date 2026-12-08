"""Affichage : tableaux Rich et barres de progression tqdm."""

from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path
from typing import Protocol

from rich.markup import escape
from rich.table import Table
from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

UNITS = ("o", "Ko", "Mo", "Go", "To")


class FileLike(Protocol):
    """Ce que l'affichage attend d'un fichier indexé (le FileInfo de B)."""

    @property
    def path(self) -> str | Path: ...

    @property
    def size(self) -> int: ...


def format_size(size: float) -> str:
    """1536 -> '1.5 Ko'."""
    for unit in UNITS[:-1]:
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "o" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} {UNITS[-1]}"


def files_table(files: Sequence[FileLike], title: str) -> Table:
    table = Table(title=title)
    table.add_column("#", justify="right")
    table.add_column("Taille", justify="right")
    table.add_column("Chemin", overflow="fold")
    for rank, file in enumerate(files, start=1):
        table.add_row(str(rank), format_size(file.size), escape(str(file.path)))
    return table


def extensions_table(rows: Sequence[tuple[str, int]]) -> Table:
    total = sum(count for _, count in rows)
    table = Table(title="Répartition par extension")
    table.add_column("Extension")
    table.add_column("Fichiers", justify="right")
    table.add_column("Part", justify="right")
    for extension, count in rows:
        share = f"{count / total:.0%}" if total else "-"
        table.add_row(escape(extension) or "(aucune)", str(count), share)
    return table


def wasted_space(groups: Sequence[Sequence[FileLike]]) -> int:
    """Octets récupérables : on garde une copie par groupe de doublons."""
    return sum(group[0].size * (len(group) - 1) for group in groups if group)


def duplicates_table(groups: Sequence[Sequence[FileLike]]) -> Table:
    table = Table(title="Doublons")
    table.add_column("Taille", justify="right")
    table.add_column("Copies", justify="right")
    table.add_column("Chemins", overflow="fold")
    for group in groups:
        paths = "\n".join(escape(str(file.path)) for file in group)
        table.add_row(format_size(group[0].size), str(len(group)), paths)
    return table


def progress[T](
    items: Iterable[T], description: str, total: int | None = None
) -> Iterator[T]:
    """Parcourt ``items`` avec une barre tqdm (muette hors terminal).

    Les logs passent au-dessus de la barre au lieu de la casser.
    """
    with logging_redirect_tqdm():
        yield from tqdm(
            items, desc=description, total=total, unit="fichier", disable=None
        )
