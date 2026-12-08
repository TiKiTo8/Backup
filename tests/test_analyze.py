from backup.analyze import par_extension, taille_lisible, taille_totale, top_fichiers


def creer(tmp_path, nom, taille):
    f = tmp_path / nom
    f.write_bytes(b"x" * taille)
    return f


def test_top_fichiers_ordre(tmp_path):
    petit = creer(tmp_path, "petit.txt", 10)
    gros = creer(tmp_path, "gros.iso", 500)
    moyen = creer(tmp_path, "moyen.pdf", 100)

    top = top_fichiers([petit, gros, moyen], n=2)

    assert top == [(gros, 500), (moyen, 100)]


def test_par_extension(tmp_path):
    fichiers = [
        creer(tmp_path, "a.py", 10),
        creer(tmp_path, "b.PY", 20),
        creer(tmp_path, "c.txt", 5),
        creer(tmp_path, "Makefile", 1),
    ]

    resultat = par_extension(fichiers)

    assert resultat[".py"] == {"nombre": 2, "taille": 30}
    assert resultat[".txt"] == {"nombre": 1, "taille": 5}
    assert resultat["(aucune)"]["nombre"] == 1
    assert list(resultat) == [".py", ".txt", "(aucune)"]


def test_taille_totale(tmp_path):
    fichiers = [creer(tmp_path, "a", 100), creer(tmp_path, "b", 50)]
    assert taille_totale(fichiers) == 150


def test_taille_lisible():
    assert taille_lisible(500) == "500.0 o"
    assert taille_lisible(2048) == "2.0 Ko"
    assert taille_lisible(5 * 1024 * 1024) == "5.0 Mo"
