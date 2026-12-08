import json
from pathlib import Path

import pytest

from backup.config import Config, ConfigError, load_config, write_default_config


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_yaml_complet(tmp_path):
    path = write(
        tmp_path,
        "c.yml",
        "sources: [a, b]\ndestination: out\nexclude: ['*.tmp']\n"
        "database: x.db\nlog_file: l.log\nlog_level: debug\n",
    )
    assert load_config(path) == Config(
        sources=(Path("a"), Path("b")),
        destination=Path("out"),
        exclude=("*.tmp",),
        database=Path("x.db"),
        log_file=Path("l.log"),
        log_level="DEBUG",
    )


def test_json_equivalent_au_yaml(tmp_path):
    path = write(tmp_path, "c.json", json.dumps({"sources": ["a"]}))
    assert load_config(path).sources == (Path("a"),)


def test_valeurs_par_defaut(tmp_path):
    config = load_config(write(tmp_path, "c.yml", "sources: [a]"))
    assert config.destination == Path("backups")
    assert config.exclude == ()
    assert config.log_level == "INFO"


def test_tilde_est_developpe(tmp_path):
    config = load_config(write(tmp_path, "c.yml", "sources: ['~/docs']"))
    assert "~" not in str(config.sources[0])


@pytest.mark.parametrize(
    ("name", "text", "message"),
    [
        ("c.yml", "destination: out", "obligatoire"),
        ("c.yml", "sources: []", "obligatoire"),
        ("c.yml", "sources: a", "liste de textes"),
        ("c.yml", "sources: [a]\nlog_level: LOUD", "log_level"),
        ("c.yml", "sources: [a]\nsourcess: [b]", "Clés inconnues"),
        ("c.yml", "- juste\n- une liste", "clé: valeur"),
        ("c.yml", "sources: [a\n", "valide"),
        ("c.json", "{pas du json", "valide"),
        ("c.txt", "sources: [a]", "Format non supporté"),
    ],
)
def test_configurations_invalides(tmp_path, name, text, message):
    with pytest.raises(ConfigError, match=message):
        load_config(write(tmp_path, name, text))


def test_fichier_introuvable(tmp_path):
    with pytest.raises(ConfigError, match="Impossible de lire"):
        load_config(tmp_path / "absent.yml")


def test_config_par_defaut_est_valide(tmp_path):
    path = tmp_path / "config.yml"
    write_default_config(path)
    assert load_config(path).sources


def test_ne_pas_ecraser_sans_force(tmp_path):
    path = write(tmp_path, "config.yml", "sources: [a]")
    with pytest.raises(ConfigError, match="existe déjà"):
        write_default_config(path)
    assert path.read_text(encoding="utf-8") == "sources: [a]"


def test_force_ecrase(tmp_path):
    path = write(tmp_path, "config.yml", "sources: [a]")
    write_default_config(path, force=True)
    assert "log_level" in path.read_text(encoding="utf-8")


def test_modele_uniquement_en_yaml(tmp_path):
    with pytest.raises(ConfigError, match="YAML"):
        write_default_config(tmp_path / "config.json")
