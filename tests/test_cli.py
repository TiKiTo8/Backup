from pathlib import Path

import pytest
from typer.testing import CliRunner

from backup.cli import app

runner = CliRunner()


@pytest.fixture
def config_file(tmp_path: Path) -> Path:
    path = tmp_path / "config.yml"
    path.write_text(
        f"sources: [docs]\nlog_file: {(tmp_path / 'logs' / 'b.log').as_posix()}\n",
        encoding="utf-8",
    )
    return path


def test_aide_liste_les_commandes():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "init" in result.output
    assert "config" in result.output


def test_init_cree_une_config_utilisable(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert runner.invoke(app, ["init"]).exit_code == 0
    assert (tmp_path / "config.yml").exists()
    assert runner.invoke(app, ["config"]).exit_code == 0


def test_init_refuse_decraser(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner.invoke(app, ["init"])
    result = runner.invoke(app, ["init"])
    assert result.exit_code == 1
    assert "existe déjà" in result.output
    assert runner.invoke(app, ["init", "--force"]).exit_code == 0


def test_config_affiche_les_valeurs(config_file):
    result = runner.invoke(app, ["-c", str(config_file), "config"])
    assert result.exit_code == 0
    assert "docs" in result.output
    assert "log_level" in result.output


def test_config_invalide_donne_une_erreur_propre(tmp_path):
    bad = tmp_path / "bad.yml"
    bad.write_text("sources: [a\n", encoding="utf-8")
    result = runner.invoke(app, ["-c", str(bad), "config"])
    assert result.exit_code == 2
    assert "Erreur" in result.output
    assert "Traceback" not in result.output


def test_config_absente_donne_une_erreur_propre(tmp_path):
    result = runner.invoke(app, ["-c", str(tmp_path / "absent.yml"), "config"])
    assert result.exit_code == 2
    assert "Impossible de lire" in result.output


def test_aide_d_une_commande_ne_demande_pas_de_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # aucun config.yml ici
    assert runner.invoke(app, ["config", "--help"]).exit_code == 0
