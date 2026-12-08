from backup.backup import faire_backup
from backup.models import FileInfo
from backup.scanner import scan


def preparer_source(tmp_path):
    source = tmp_path / "source"
    (source / "cours").mkdir(parents=True)
    (source / "a.txt").write_text("fichier a")
    (source / "cours" / "b.txt").write_text("fichier b")
    return source, list(scan([str(source)]))


def test_arborescence_recreee(tmp_path):
    source, fichiers = preparer_source(tmp_path)
    destination = tmp_path / "dest"

    resume = faire_backup(fichiers, source, destination, horodatage=False)

    assert resume["copies"] == 2
    assert resume["erreurs"] == 0
    assert (destination / "a.txt").read_text() == "fichier a"
    assert (destination / "cours" / "b.txt").read_text() == "fichier b"


def test_dossier_horodate(tmp_path):
    source, fichiers = preparer_source(tmp_path)
    destination = tmp_path / "dest"

    resume = faire_backup(fichiers, source, destination)

    assert resume["dossier"].name.startswith("backup_")
    assert (resume["dossier"] / "cours" / "b.txt").exists()


def test_incremental_ignore_fichiers_inchanges(tmp_path):
    source, fichiers = preparer_source(tmp_path)
    destination = tmp_path / "dest"

    faire_backup(fichiers, source, destination, horodatage=False)
    resume = faire_backup(
        fichiers, source, destination, horodatage=False, incremental=True
    )

    assert resume["copies"] == 0
    assert resume["ignores"] == 2


def test_fichier_disparu_compte_en_erreur(tmp_path):
    source, fichiers = preparer_source(tmp_path)
    fantome = source / "nexiste_pas.txt"
    fichiers.append(FileInfo(str(fantome), 10, 0.0, ".txt", None, None))

    resume = faire_backup(fichiers, source, tmp_path / "dest", horodatage=False)

    assert resume["copies"] == 2
    assert resume["erreurs"] == 1
