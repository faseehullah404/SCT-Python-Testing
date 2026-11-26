def find_account(db, email):
    return db.execute(
        "SELECT * FROM users WHERE email = ? AND is_guest = 0", (email,)
    ).fetchone()


def find_user_role(db, user_id):
    row = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    return row["role"] if row else None


def add_account(db, name, email, phone, password_hash, role="user"):
    db.execute(
        """INSERT INTO users (full_name, email, phone, password_hash, role)
           VALUES (?, ?, ?, ?, ?)""",
        (name, email, phone, password_hash, role),
    )


def add_guest(db, name, phone, email):
    return db.execute(
        "INSERT INTO users (full_name, phone, guest_email, is_guest) VALUES (?, ?, ?, 1)",
        (name, phone, email),
    ).lastrowid
