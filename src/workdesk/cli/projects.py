"""Comandos de los proyectos (solo desarrollo, por ahora)."""

import click
from flask import Flask, current_app

from ..seeds import DemoProjectsError, seed_demo_projects


def register(app: Flask) -> None:
    @app.cli.command("seed-demo-projects")
    def seed_demo_projects_command() -> None:
        """Carga cuatro proyectos de ejemplo, uno por cada forma de trabajo.

        Requiere seed-demo (las personas y los grupos). Si están los tickets y los equipos de
        demostración, vincula cada tarea con los suyos. No duplica los proyectos ya cargados: les
        agrega los vínculos y las dependencias que les falten. No se ejecuta con
        APP_ENV=production.
        """

        if current_app.config["APP_ENV"] == "production":
            raise click.ClickException(
                "Los datos de demostración no se cargan en producción."
            )

        try:
            result = seed_demo_projects()
        except DemoProjectsError as error:
            raise click.ClickException(str(error)) from error

        click.echo(
            f"Proyectos demo creados: {result.created} (con {result.tasks} tareas). "
            f"Omitidos (ya existían): {result.skipped}. "
            f"Vínculos con tickets y equipos demo: {result.linked}. "
            f"Dependencias entre tareas: {result.dependencies}. "
            f"Tareas de tickets: {result.ticket_tasks}."
        )

        for warning in result.warnings:
            click.echo(f"Aviso: {warning}")
