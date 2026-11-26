import sqlite3

import click

from ..data.db import database_exists, get_db, init_database
from ..services import accounts


@click.command("init-db")
@click.option("--demo", is_flag=True, help="Add sample transport data.")
def init_db_command(demo):
    connection = get_db()
    if database_exists(connection):
        raise click.ClickException("The database already exists.")
    init_database(connection, demo=demo)
    click.echo("Database initialized.")


@click.command("create-admin")
@click.argument("email")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin_command(email, password):
    try:
        accounts.create_admin(get_db(), email, password)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    except sqlite3.IntegrityError as error:
        raise click.ClickException("An account already exists for that email.") from error
    click.echo("Admin account created.")


def init_app(app):
    app.cli.add_command(init_db_command)
    app.cli.add_command(create_admin_command)
