import sqlite3

import click
from flask.cli import with_appcontext

from ..data.db import database_exists, get_db, init_database
from ..services import accounts


@click.command("init-db")
@click.option("--demo", is_flag=True, help="Add sample transport data.")
@with_appcontext
def init_db_command(demo):
    try:
        connection = get_db()
        if database_exists(connection):
            raise click.ClickException("The database already exists.")
        init_database(connection, demo=demo)
    except sqlite3.OperationalError as error:
        raise click.ClickException(f"Database initialization failed. {error}") from error
    click.echo("Database initialized.")


@click.command("create-admin")
@click.argument("email")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def create_admin_command(email, password):
    try:
        connection = get_db()
        if not database_exists(connection):
            raise click.ClickException("Initialize the database first with init-db --demo.")
        accounts.create_admin(connection, email, password)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    except sqlite3.IntegrityError as error:
        raise click.ClickException("An account already exists for that email.") from error
    except sqlite3.OperationalError as error:
        raise click.ClickException(f"Unable to save the admin account. {error}") from error
    click.echo("Admin account created.")


def init_app(app):
    app.cli.add_command(init_db_command)
    app.cli.add_command(create_admin_command)
