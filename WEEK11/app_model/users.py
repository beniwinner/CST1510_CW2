
"""
users.py - Week 10: User authentication and management
using the SQLite database.
"""

import sqlite3
import re
from pathlib import Path

import bcrypt


# ---- Password security -----------------------------------------------------


def generate_hash(password):
    """Convert a password into a secure bcrypt hash."""

    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)

    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """Check whether a password matches its stored hash."""

    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


# ---- SQL: create, read, update, delete ------------------------------------


def add_user(conn, username, password_hash, role="user"):
    """Insert a new user into the database."""

    if role not in ("user", "admin"):
        raise ValueError("Invalid user role.")

    try:
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            (username, password_hash, role)
        )

        conn.commit()

    except sqlite3.Error:
        conn.rollback()
        raise


def get_user(conn, username):
    """Retrieve one user by username."""

    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, username, password_hash, role
        FROM users
        WHERE username = ? COLLATE NOCASE
        """,
        (username.strip(),)
    )

    return cur.fetchone()


def get_all_users(conn):
    """Retrieve users without exposing password hashes."""

    cur = conn.cursor()

    cur.execute(
        "SELECT id, username, role FROM users ORDER BY username"
    )

    return cur.fetchall()


def update_role(conn, username, new_role):
    """Change a user's role."""

    if new_role not in ("user", "admin"):
        raise ValueError("Role must be user or admin.")

    try:
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE users
            SET role = ?
            WHERE username = ?
            """,
            (new_role, username.strip())
        )

        conn.commit()
        return cur.rowcount

    except sqlite3.Error:
        conn.rollback()
        raise


def delete_user(conn, username):
    """Delete one user by username."""

    try:
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM users WHERE username = ?",
            (username.strip(),)
        )

        conn.commit()
        return cur.rowcount

    except sqlite3.Error:
        conn.rollback()
        raise


# ---- Registration and login -----------------------------------------------


def register_user(conn, username, password):
    """Register a new user."""

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    if len(username) < 3 or len(username) > 30:
        return False, "Username must contain 3 to 30 characters."

    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        return False, "Username can only contain letters, numbers and underscores."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    try:
        password_hash = generate_hash(password)
        add_user(conn, username, password_hash)

        return True, "Registration successful. You can now log in."

    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    except sqlite3.Error:
        return False, "A database error occurred during registration."


def login_user(conn, username, password):
    """Authenticate a user."""

    user = get_user(conn, username)

    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


# ---- Migration from Week 9 -------------------------------------------------


def migrate_users_file(conn, path):
    """Migrate Week 9 users into the SQLite database."""

    path = Path(path)

    if not path.exists():
        return 0

    added = 0

    with open(path, "r", encoding="utf-8") as file:

        for line in file:

            line = line.strip()

            if not line or "," not in line:
                continue

            name, password_hash = line.split(",", 1)

            name = name.strip()

            if not name or not password_hash.startswith("$2"):
                continue

            if get_user(conn, name) is None:

                try:
                    add_user(conn, name, password_hash)
                    added += 1

                except sqlite3.IntegrityError:
                    continue

    return added
