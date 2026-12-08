from dataclasses import dataclass, fields
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.markup import escape
from rich.table import Table

from backup.config import Config, ConfigError, load_config, write_default_config
from backup.logger import setup_logging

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
