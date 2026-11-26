import os
import secrets
import sqlite3
from pathlib import Path

from flask import Flask, abort, render_template, request, session
from markupsafe import Markup
from werkzeug.exceptions import HTTPException

from .data.db import close_db
from .presentation import cli, views


def create_app(config=None):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder="presentation/templates",
        static_folder="presentation/static",
    )
    app.config.from_mapping(
        DATABASE=Path(app.instance_path) / "sct.sqlite3",
        SECRET_KEY=os.environ.get("SCT_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config:
        app.config.update(config)

    @app.errorhandler(sqlite3.OperationalError)
    def database_error(error):
        app.logger.exception("Database operation failed")
        message = str(error).lower()
        if "readonly" in message or "unable to open" in message:
            detail = "The database folder needs write permission. Restart Flask from your own PowerShell window in the project folder."
        elif "locked" in message:
            detail = "The database is busy. Please wait a moment and submit the form again."
        elif "no such table" in message:
            detail = "Initialize the database with the init-db command in the README, then reload this page."
        else:
            detail = "The database operation could not finish. Please check the server log and try again."
        return render_template("error.html", code=503, title="Database unavailable", detail=detail), 503

    @app.errorhandler(HTTPException)
    def request_error(error):
        return render_template(
            "error.html", code=error.code, title=error.name, detail=error.description
        ), error.code

    @app.before_request
    def validate_csrf():
        if request.method == "POST":
            token = session.get("csrf_token")
            submitted = request.form.get("csrf_token", "")
            if not token or not secrets.compare_digest(token.encode(), submitted.encode()):
                abort(400, "The form expired. Reload the page and try again.")

    @app.context_processor
    def form_helpers():
        def csrf_field():
            if "csrf_token" not in session:
                session["csrf_token"] = secrets.token_hex(32)
            return Markup('<input type="hidden" name="csrf_token" value="{}">').format(
                session["csrf_token"]
            )

        return {"csrf_field": csrf_field}

    app.register_blueprint(views.web)
    app.teardown_appcontext(close_db)
    cli.init_app(app)
    return app
