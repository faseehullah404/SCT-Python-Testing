import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from ..services import accounts, admin as management, bookings
from ..data.db import get_db

web = Blueprint("web", __name__)


def form_text(name):
    return request.form.get(name, "").strip()


def ticket_owner():
    return session.get("user_id") or session.get("guest_user_id")


@web.get("/")
def home():
    db = get_db()
    return render_template(
        "index.html", schedules=bookings.list_schedules(db, limit=6),
        recent_tickets=bookings.list_tickets(db, ticket_owner(), limit=6),
    )


@web.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = accounts.authenticate(get_db(), form_text("email"), request.form.get("password", ""))
        if user:
            session.clear()
            session.update(user_id=user["id"], user_name=user["full_name"], user_role=user["role"])
            return redirect(url_for("web.admin" if user["role"] == "admin" else "web.home"))
        flash("Invalid email or password.", "danger")
    return render_template("auth/login.html")


@web.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name, email, phone = (form_text(field) for field in ("full_name", "email", "phone"))
        password = request.form.get("password", "")
        try:
            accounts.signup(get_db(), name, email, phone, password)
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("An account already exists with that email.", "danger")
        else:
            flash("Account created. Please log in.", "success")
            return redirect(url_for("web.login"))
    return render_template("auth/signup.html")


@web.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.home"))


@web.get("/schedules")
def schedules():
    search = request.args.get("q", "").strip()
    vehicle_type = request.args.get("vehicle_type", "")
    if vehicle_type not in {"", "bus", "train"}:
        vehicle_type = ""
    return render_template(
        "schedules/index.html", search=search, vehicle_type=vehicle_type,
        schedules=bookings.list_schedules(get_db(), vehicle_type, search),
    )


@web.route("/book", methods=["GET", "POST"])
def book():
    db = get_db()
    selected = request.args.get("schedule_id", type=int)
    if request.method == "POST":
        selected = request.form.get("schedule_id", type=int)
        guest = tuple(form_text(field) for field in ("guest_name", "guest_phone", "guest_email"))
        try:
            if guest[2] and not accounts.valid_email(guest[2]):
                raise ValueError("Enter a valid guest email.")
            owner, code = bookings.book_ticket(
                db, selected, request.form.get("seats", type=int), ticket_owner(), guest
            )
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("Unable to book this ticket. Please try again.", "danger")
        else:
            if not session.get("user_id"):
                session["guest_user_id"] = owner
            flash(f"Ticket booked successfully. Ticket code: {code}", "success")
            return redirect(url_for("web.my_tickets"))
    return render_template(
        "tickets/book.html", schedules=bookings.list_schedules(db), selected_schedule=selected
    )


@web.route("/my-tickets", methods=["GET", "POST"])
def my_tickets():
    owner = ticket_owner()
    if owner is None:
        flash("Please log in to view your tickets.", "danger")
        return redirect(url_for("web.login"))
    db = get_db()
    if request.method == "POST":
        try:
            bookings.change_ticket(
                db, owner, request.form.get("id", type=int), form_text("action"),
                request.form.get("seats", type=int),
            )
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("Unable to change this ticket. Reload the page and try again.", "danger")
        else:
            flash("Ticket updated." if form_text("action") == "update_ticket" else "Ticket cancelled.",
                  "success")
        return redirect(url_for("web.my_tickets"))
    return render_template("tickets/index.html", tickets=bookings.list_tickets(db, owner))


@web.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("user_id"):
        flash("Please log in as an administrator.", "danger")
        return redirect(url_for("web.login"))
    db = get_db()
    if not accounts.is_admin(db, session["user_id"]):
        abort(403)
    if request.method == "POST":
        try:
            management.save_record(db, request.form)
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("The record conflicts with existing data or has invalid values.", "danger")
        else:
            flash("Action completed.", "success")
        return redirect(url_for("web.admin"))
    return render_template("admin/index.html", **management.dashboard_data(db))
