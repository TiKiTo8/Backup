from backup.analyze import par_extension, taille_lisible, taille_totale, top_fichiers
from backup.scanner import scan


def creer(tmp_path, nom, taille):
    (tmp_path / nom).write_bytes(b"x" * taille)


def test_top_fichiers_ordre(tmp_path):
    creer(tmp_path, "petit.txt", 10)
    creer(tmp_path, "gros.iso", 500)
    creer(tmp_path, "moyen.pdf", 100)

    top = top_fichiers(list(scan([str(tmp_path)])), n=2)

    assert [f.size for f in top] == [500, 100]
    assert top[0].path.endswith("gros.iso")


def test_par_extension(tmp_path):
    creer(tmp_path, "a.py", 10)
    creer(tmp_path, "b.PY", 20)
    creer(tmp_path, "c.txt", 5)
    creer(tmp_path, "Makefile", 1)

    resultat = par_extension(list(scan([str(tmp_path)])))

    assert resultat[".py"] == {"nombre": 2, "taille": 30}
    assert resultat[".txt"] == {"nombre": 1, "taille": 5}
    assert resultat["(aucune)"]["nombre"] == 1
    assert list(resultat) == [".py", ".txt", "(aucune)"]


def test_taille_totale(tmp_path):
    creer(tmp_path, "a", 100)
    creer(tmp_path, "b", 50)
    assert taille_totale(list(scan([str(tmp_path)]))) == 150


def test_taille_lisible():
    assert taille_lisible(500) == "500.0 o"
    assert taille_lisible(2048) == "2.0 Ko"
    assert taille_lisible(5 * 1024 * 1024) == "5.0 Mo"
