import os
import secrets
from pathlib import Path

from flask import Flask, abort, request, session
from markupsafe import Markup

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
