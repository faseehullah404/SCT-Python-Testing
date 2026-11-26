import re

from werkzeug.security import check_password_hash, generate_password_hash

from ..data import user_repository


EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def valid_email(email):
    return EMAIL.fullmatch(email) is not None


def authenticate(db, email, password):
    user = user_repository.find_account(db, email.strip())
    if user and user["password_hash"]:
        try:
            if check_password_hash(user["password_hash"], password):
                return user
        except ValueError:
            # Unsupported hashes from older data cannot authenticate.
            return None
    return None


def signup(db, name, email, phone, password):
    name, email, phone = name.strip(), email.strip(), phone.strip()
    if not name or not valid_email(email) or len(password) < 8:
        raise ValueError("Enter a name, valid email, and password of at least 8 characters.")
    if len(name) > 120 or len(email) > 180 or len(phone) > 30:
        raise ValueError("Use at most 120 characters for name, 180 for email, and 30 for phone.")
    with db:
        user_repository.add_account(db, name, email, phone, generate_password_hash(password))


def create_admin(db, email, password):
    email = email.strip()
    if not valid_email(email) or len(email) > 180:
        raise ValueError("Enter a valid admin email of at most 180 characters.")
    if len(password) < 8:
        raise ValueError("Use a password of at least 8 characters.")
    with db:
        user_repository.add_account(
            db, "System Admin", email, None, generate_password_hash(password), role="admin"
        )


def is_admin(db, user_id):
    return user_repository.find_user_role(db, user_id) == "admin"
