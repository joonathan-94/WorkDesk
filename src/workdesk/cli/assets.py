"""Comandos de los activos (solo desarrollo, por ahora)."""

import click
from flask import Flask, current_app

from ..seeds import DemoAssetsError, seed_demo_assets


def register(app: Flask) -> None:
    @app.cli.command("seed-demo-assets")
    def seed_demo_assets_command() -> None:
        """Carga un inventario de ejemplo, con su historia de entregas.

        Requiere seed-demo (las personas). Si están los tickets de seed-demo-tickets,
        vincula cada equipo con los suyos y usa sus ubicaciones. No duplica los activos
        ya cargados y no se ejecuta con APP_ENV=production.
        """

        if current_app.config["APP_ENV"] == "production":
            raise click.ClickException(
                "Los datos de demostración no se cargan en producción."
            )

        try:
            result = seed_demo_assets()
        except DemoAssetsError as error:
            raise click.ClickException(str(error)) from error

        click.echo(
            f"Activos demo creados: {result.created}. "
            f"Omitidos (ya existían): {result.skipped}. "
            f"Vínculos con tickets demo: {result.linked}."
        )

        for warning in result.warnings:
            click.echo(f"Aviso: {warning}")
