from dataclasses import dataclass, fields
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.markup import escape
from rich.table import Table

from backup.analyze import par_extension, taille_lisible, taille_totale, top_fichiers
from backup.backup import faire_backup
from backup.config import Config, ConfigError, load_config, write_default_config
from backup.db import init_db, save_files
from backup.display import duplicates_table, extensions_table, files_table
from backup.dupes import place_perdue, trouver_doublons
from backup.logger import setup_logging
from backup.models import FileInfo
from backup.scanner import scan

DEFAULT_CONFIG_FILE = Path("config.yml")

app = typer.Typer(
    help="Outil de sauvegarde : indexe, copie et analyse vos fichiers.",
    no_args_is_help=True,
)
console = Console()
err_console = Console(stderr=True)


@dataclass(frozen=True)
class State:
    """Options globales, partagées par toutes les commandes."""

    config_path: Path
    verbose: bool


@app.callback()
def main(
    ctx: typer.Context,
    config: Annotated[
        Path,
        typer.Option("--config", "-c", help="Fichier de configuration (YAML ou JSON)."),
    ] = DEFAULT_CONFIG_FILE,
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Affiche les messages de débogage.")
    ] = False,
) -> None:
    ctx.obj = State(config, verbose)


def fail(message: str, code: int) -> typer.Exit:
    """Affiche une erreur lisible (sans trace) et prépare la sortie."""
    err_console.print(f"[red]Erreur :[/red] {escape(message)}")
    return typer.Exit(code=code)


def load_runtime(ctx: typer.Context) -> Config:
    """Charge la configuration et active les logs. Code 2 si la config est invalide."""
    state: State = ctx.obj
    try:
        config = load_config(state.config_path)
    except ConfigError as exc:
        raise fail(str(exc), code=2) from exc
    setup_logging(config.log_file, "DEBUG" if state.verbose else config.log_level)
    return config


@app.command()
def init(
    ctx: typer.Context,
    force: Annotated[
        bool, typer.Option("--force", help="Écrase le fichier existant.")
    ] = False,
) -> None:
    """Crée un fichier de configuration par défaut."""
    path = ctx.obj.config_path
    try:
        write_default_config(path, force=force)
    except ConfigError as exc:
        raise fail(str(exc), code=1) from exc
    console.print(f"Configuration créée : {escape(str(path))}")


@app.command("config")
def show_config(ctx: typer.Context) -> None:
    """Affiche la configuration chargée."""
    config = load_runtime(ctx)
    table = Table("Clé", "Valeur")
    for field in fields(config):
        value = getattr(config, field.name)
        text = "\n".join(map(str, value)) if isinstance(value, tuple) else str(value)
        table.add_row(field.name, escape(text))
    console.print(table)


def fichiers_des_sources(config: Config) -> list[FileInfo]:
    """Scanne toutes les sources de la config et renvoie la liste des fichiers."""
    sources = [str(source) for source in config.sources]
    return list(scan(sources, list(config.exclude)))


@app.command("scan")
def scan_cmd(ctx: typer.Context) -> None:
    """Indexe les fichiers des sources dans la base SQLite."""
    config = load_runtime(ctx)
    fichiers = fichiers_des_sources(config)
    conn = init_db(str(config.database))
    try:
        nb = save_files(conn, fichiers)
    finally:
        conn.close()
    console.print(f"{nb} fichiers indexés dans {escape(str(config.database))}")


@app.command("backup")
def backup_cmd(
    ctx: typer.Context,
    incremental: Annotated[
        bool,
        typer.Option(
            "--incremental", "-i", help="Ne recopie pas les fichiers inchangés."
        ),
    ] = False,
    sans_date: Annotated[
        bool, typer.Option("--sans-date", help="Copie directement dans la destination.")
    ] = False,
) -> None:
    """Sauvegarde les sources dans le dossier de destination."""
    config = load_runtime(ctx)
    table = Table("Source", "Copiés", "Ignorés", "Erreurs", "Dossier")
    total_erreurs = 0
    for source in config.sources:
        fichiers = list(scan([str(source)], list(config.exclude)))
        resume = faire_backup(
            fichiers,
            source,
            config.destination / source.name,
            horodatage=not sans_date,
            incremental=incremental,
        )
        total_erreurs += resume["erreurs"]
        table.add_row(
            escape(str(source)),
            str(resume["copies"]),
            str(resume["ignores"]),
            str(resume["erreurs"]),
            escape(str(resume["dossier"])),
        )
    console.print(table)
    if total_erreurs:
        raise fail(f"{total_erreurs} fichier(s) n'ont pas pu être copiés", code=1)


@app.command("doublons")
def doublons_cmd(ctx: typer.Context) -> None:
    """Cherche les fichiers en double dans les sources."""
    config = load_runtime(ctx)
    groupes = trouver_doublons(fichiers_des_sources(config))
    if not groupes:
        console.print("Aucun doublon trouvé.")
        return
    console.print(duplicates_table(groupes))
    console.print(f"Place perdue : {taille_lisible(place_perdue(groupes))}")


@app.command("analyse")
def analyse_cmd(
    ctx: typer.Context,
    top: Annotated[
        int, typer.Option("--top", "-n", help="Nombre de gros fichiers à afficher.")
    ] = 10,
) -> None:
    """Affiche les plus gros fichiers et la répartition par extension."""
    config = load_runtime(ctx)
    fichiers = fichiers_des_sources(config)
    console.print(files_table(top_fichiers(fichiers, top), f"Top {top} des fichiers"))
    lignes = [(ext, infos["nombre"]) for ext, infos in par_extension(fichiers).items()]
    console.print(extensions_table(lignes))
    console.print(
        f"{len(fichiers)} fichiers, {taille_lisible(taille_totale(fichiers))} au total"
    )
