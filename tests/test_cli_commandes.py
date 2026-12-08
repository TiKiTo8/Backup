import sqlite3
from pathlib import Path

import pytest
from typer.testing import CliRunner

from backup.cli import app

runner = CliRunner()


@pytest.fixture
def projet(tmp_path: Path) -> Path:
    docs = tmp_path / "docs"
    (docs / "cours").mkdir(parents=True)
    (docs / "a.txt").write_text("bonjour")
    (docs / "cours" / "copie_a.txt").write_text("bonjour")
    (docs / "gros.iso").write_bytes(b"x" * 5000)
    config = tmp_path / "config.yml"
    config.write_text(
        f"sources: [{docs.as_posix()}]\n"
        f"destination: {(tmp_path / 'sauvegardes').as_posix()}\n"
        f"database: {(tmp_path / 'index.db').as_posix()}\n"
        f"log_file: {(tmp_path / 'logs' / 'b.log').as_posix()}\n",
        encoding="utf-8",
    )
    return tmp_path


def test_aide_liste_les_nouvelles_commandes():
    result = runner.invoke(app, ["--help"])
    for commande in ["scan", "backup", "doublons", "analyse"]:
        assert commande in result.output


def test_backup_copie_les_fichiers(projet):
    result = runner.invoke(
        app, ["-c", str(projet / "config.yml"), "backup", "--sans-date"]
    )
    assert result.exit_code == 0
    assert (projet / "sauvegardes" / "docs" / "cours" / "copie_a.txt").exists()


def test_backup_incremental_ignore_le_deuxieme_coup(projet):
    config = str(projet / "config.yml")
    runner.invoke(app, ["-c", config, "backup", "--sans-date"])
    result = runner.invoke(app, ["-c", config, "backup", "--sans-date", "-i"])
    assert result.exit_code == 0
    assert "3" in result.output  # les 3 fichiers sont ignorés


def test_doublons_trouve_la_copie(projet):
    result = runner.invoke(app, ["-c", str(projet / "config.yml"), "doublons"])
    assert result.exit_code == 0
    assert "copie_a.txt" in result.output
    assert "Place perdue" in result.output


def test_analyse_affiche_le_top(projet):
    result = runner.invoke(
        app, ["-c", str(projet / "config.yml"), "analyse", "-n", "1"]
    )
    assert result.exit_code == 0
    assert "gros.iso" in result.output
    assert ".txt" in result.output


def test_scan_remplit_la_base(projet):
    result = runner.invoke(app, ["-c", str(projet / "config.yml"), "scan"])
    assert result.exit_code == 0
    conn = sqlite3.connect(projet / "index.db")
    assert conn.execute("SELECT COUNT(*) FROM files").fetchone()[0] == 3
    conn.close()
