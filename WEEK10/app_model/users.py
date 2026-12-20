
"""
users.py - Week 10: user management using SQLite.

Passwords are hashed with bcrypt.
"""

import sqlite3
import bcrypt


# PASSWORD HASHING

def generate_hash(password):
    """Generate a bcrypt password hash."""

    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)

    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """Check whether the password matches the stored hash."""

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# CREATE USER

def add_user(conn, username, password_hash, role="user"):
    """Insert a new user into the database."""

    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role)
    )

    conn.commit()


# FIND ONE USER

def get_user(conn, username):
    """Retrieve one user by username."""

    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    return cur.fetchone()


# FIND ALL USERS

def get_all_users(conn):
    """Retrieve all users."""

    cur = conn.cursor()

    cur.execute("SELECT * FROM users")

    return cur.fetchall()


# UPDATE USER ROLE

def update_role(conn, username, new_role):
    """Change a user's role."""

    cur = conn.cursor()

    cur.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (new_role, username)
    )

    conn.commit()


# DELETE USER

def delete_user(conn, username):
    """Delete a user by username."""

    cur = conn.cursor()

    cur.execute(
        "DELETE FROM users WHERE username = ?",
        (username,)
    )

    conn.commit()


# REGISTER USER

def register_user(conn, username, password):
    """Register a new user."""

    username = username.strip()

    if username == "":
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    try:
        add_user(conn, username, generate_hash(password))

    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registered. You can log in now."


# LOGIN USER

def login_user(conn, username, password):
    """Check username and password."""

    user = get_user(conn, username.strip())

    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


# MIGRATE WEEK 9 USERS

def migrate_users_file(conn, path):
    """Copy existing users from users.txt into the database."""

    if not path.exists():
        return 0

    added = 0

    with open(path, "r") as file:

        for line in file:

            name, password_hash = line.strip().split(",", 1)

            if get_user(conn, name) is None:

                add_user(conn, name, password_hash)

                added += 1

    return added
