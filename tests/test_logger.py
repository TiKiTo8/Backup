import logging

from backup.logger import setup_logging


def test_ecrit_dans_le_fichier(tmp_path):
    log_file = tmp_path / "backup.log"
    setup_logging(log_file).info("bonjour")
    text = log_file.read_text(encoding="utf-8")
    assert "INFO" in text
    assert "bonjour" in text


def test_ecrit_aussi_dans_la_console(tmp_path, capsys):
    setup_logging(tmp_path / "backup.log").warning("attention")
    err = capsys.readouterr().err
    assert "WARNING" in err
    assert "attention" in err


def test_le_niveau_filtre_les_messages(tmp_path):
    log_file = tmp_path / "backup.log"
    logger = setup_logging(log_file, level="WARNING")
    logger.info("ignoré")
    logger.warning("gardé")
    text = log_file.read_text(encoding="utf-8")
    assert "ignoré" not in text
    assert "gardé" in text


def test_cree_le_dossier_des_logs(tmp_path):
    log_file = tmp_path / "logs" / "sous" / "backup.log"
    setup_logging(log_file).info("x")
    assert log_file.exists()


def test_appels_repetes_ne_dupliquent_pas(tmp_path):
    log_file = tmp_path / "backup.log"
    setup_logging(log_file)
    logger = setup_logging(log_file)
    logger.info("une seule fois")
    assert len(logger.handlers) == 2
    assert log_file.read_text(encoding="utf-8").count("une seule fois") == 1


def test_les_modules_du_paquet_utilisent_le_meme_logger(tmp_path):
    log_file = tmp_path / "backup.log"
    setup_logging(log_file)
    logging.getLogger("backup.scanner").info("depuis le scanner")
    assert "backup.scanner: depuis le scanner" in log_file.read_text(encoding="utf-8")
