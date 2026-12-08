import io
import logging
from dataclasses import dataclass
from pathlib import Path

import pytest
from rich.console import Console

from backup.display import (
    duplicates_table,
    extensions_table,
    files_table,
    format_size,
    progress,
    wasted_space,
)


@dataclass(frozen=True)
class Fake:
    path: Path
    size: int


def render(table) -> str:
    console = Console(file=io.StringIO(), width=120)
    console.print(table)
    return console.file.getvalue()


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        (0, "0 o"),
        (1023, "1023 o"),
        (1024, "1.0 Ko"),
        (1536, "1.5 Ko"),
        (1024**2, "1.0 Mo"),
        (5 * 1024**3, "5.0 Go"),
    ],
)
def test_format_size(size, expected):
    assert format_size(size) == expected


def test_tableau_des_plus_gros_fichiers():
    text = render(files_table([Fake(Path("a/b.txt"), 2048)], "Top"))
    assert "Top" in text
    assert "2.0 Ko" in text
    assert "b.txt" in text


def test_le_chemin_avec_crochets_n_est_pas_interprete():
    text = render(files_table([Fake(Path("[rouge]x.txt"), 1)], "Top"))
    assert "[rouge]x.txt" in text


def test_tableau_des_extensions():
    text = render(extensions_table([(".py", 3), ("", 1)]))
    assert ".py" in text
    assert "(aucune)" in text
    assert "75%" in text


def test_tableau_des_extensions_vide():
    assert "Répartition" in render(extensions_table([]))


def test_espace_gaspille():
    groupe = [Fake(Path(f"{i}.bin"), 100) for i in range(3)]
    assert wasted_space([groupe, [Fake(Path("x"), 7), Fake(Path("y"), 7)]]) == 207
    assert wasted_space([]) == 0


def test_tableau_des_doublons():
    groupe = [Fake(Path("a.bin"), 100), Fake(Path("b.bin"), 100)]
    text = render(duplicates_table([groupe]))
    assert "a.bin" in text
    assert "b.bin" in text


def test_progress_renvoie_les_elements_sans_casser_les_logs():
    log = logging.getLogger("backup.test")
    seen = []
    for item in progress([1, 2, 3], "Test"):
        log.info("élément %s", item)
        seen.append(item)
    assert seen == [1, 2, 3]
