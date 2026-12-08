from backup.dupes import hash_fichier, place_perdue, trouver_doublons


def test_meme_contenu_detecte(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "sous_dossier" / "b.txt"
    b.parent.mkdir()
    a.write_text("bonjour")
    b.write_text("bonjour")

    groupes = trouver_doublons([a, b])

    assert len(groupes) == 1
    assert set(groupes[0]) == {a, b}


def test_meme_taille_contenu_different(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("abc")
    b.write_text("xyz")

    assert trouver_doublons([a, b]) == []


def test_fichiers_vides_ignores(tmp_path):
    a = tmp_path / "vide1.txt"
    b = tmp_path / "vide2.txt"
    a.write_text("")
    b.write_text("")

    assert trouver_doublons([a, b]) == []


def test_hash_identique(tmp_path):
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    a.write_bytes(b"\x00\x01" * 50000)
    b.write_bytes(b"\x00\x01" * 50000)

    assert hash_fichier(a) == hash_fichier(b)


def test_place_perdue(tmp_path):
    fichiers = []
    for i in range(3):
        f = tmp_path / f"copie{i}.txt"
        f.write_text("1234567890")
        fichiers.append(f)

    groupes = trouver_doublons(fichiers)

    assert place_perdue(groupes) == 20
