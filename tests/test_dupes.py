from backup.dupes import hash_fichier, place_perdue, trouver_doublons
from backup.scanner import scan


def test_meme_contenu_detecte(tmp_path):
    (tmp_path / "sous_dossier").mkdir()
    (tmp_path / "a.txt").write_text("bonjour")
    (tmp_path / "sous_dossier" / "b.txt").write_text("bonjour")

    groupes = trouver_doublons(list(scan([str(tmp_path)])))

    assert len(groupes) == 1
    noms = {f.path.split("/")[-1] for f in groupes[0]}
    assert noms == {"a.txt", "b.txt"}
    assert groupes[0][0].sha256 is not None


def test_meme_taille_contenu_different(tmp_path):
    (tmp_path / "a.txt").write_text("abc")
    (tmp_path / "b.txt").write_text("xyz")

    assert trouver_doublons(list(scan([str(tmp_path)]))) == []


def test_fichiers_vides_ignores(tmp_path):
    (tmp_path / "vide1.txt").write_text("")
    (tmp_path / "vide2.txt").write_text("")

    assert trouver_doublons(list(scan([str(tmp_path)]))) == []


def test_hash_identique(tmp_path):
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    a.write_bytes(b"\x00\x01" * 50000)
    b.write_bytes(b"\x00\x01" * 50000)

    assert hash_fichier(str(a)) == hash_fichier(str(b))


def test_place_perdue(tmp_path):
    for i in range(3):
        (tmp_path / f"copie{i}.txt").write_text("1234567890")

    groupes = trouver_doublons(list(scan([str(tmp_path)])))

    assert place_perdue(groupes) == 20
