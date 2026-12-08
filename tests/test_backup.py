from backup.backup import faire_backup


def preparer_source(tmp_path):
    source = tmp_path / "source"
    (source / "cours").mkdir(parents=True)
    (source / "a.txt").write_text("fichier a")
    (source / "cours" / "b.txt").write_text("fichier b")
    return source, [source / "a.txt", source / "cours" / "b.txt"]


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
    fichiers.append(source / "nexiste_pas.txt")

    resume = faire_backup(fichiers, source, tmp_path / "dest", horodatage=False)

    assert resume["copies"] == 2
    assert resume["erreurs"] == 1
