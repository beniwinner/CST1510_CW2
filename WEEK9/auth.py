
"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt.
Users are stored in DATA/users.txt, one per line: username,hash

Run it: python auth.py
"""

from pathlib import Path

import bcrypt


# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


# --------------------------------------------------
# 2. GENERATE PASSWORD HASH
# --------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""

    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)

    return hashed.decode("utf-8")


# --------------------------------------------------
# 3. VERIFY PASSWORD HASH
# --------------------------------------------------

def is_valid_hash(password, hashed):
    """Return True if the password matches the stored hash."""

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# --------------------------------------------------
# 4. CHECK IF USERNAME ALREADY EXISTS
# --------------------------------------------------

def user_exists(username, path=USERS_FILE):
    """Return True if this username is already registered."""

    if not path.exists():
        return False

    with open(path, "r", encoding="utf-8") as file:
        for line in file:

            if not line.strip():
                continue

            stored_name, _ = line.strip().split(",", 1)

            if stored_name.lower() == username.lower():
                return True

    return False


# --------------------------------------------------
# 5. REGISTER A NEW USER
# --------------------------------------------------

def register_user(username, password, path=USERS_FILE):
    """Register a new user. Returns (True or False, message)."""

    username = username.strip()

    # Check username
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."

    # Check password length
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    # Check for duplicate username
    if user_exists(username, path):
        return False, "That username is already taken."

    # Create DATA folder if it does not exist
    path.parent.mkdir(parents=True, exist_ok=True)

    # Hash password and save user
    with open(path, "a", encoding="utf-8") as file:
        file.write(f"{username},{generate_hash(password)}\n")

    return True, "Registered. You can log in now."


# --------------------------------------------------
# 6. LOG IN AN EXISTING USER
# --------------------------------------------------

def login_user(username, password, path=USERS_FILE):
    """Check username and password. Returns (True or False, message)."""

    if path.exists():

        with open(path, "r", encoding="utf-8") as file:

            for line in file:

                if not line.strip():
                    continue

                stored_name, stored_hash = line.strip().split(",", 1)

                if stored_name.lower() == username.strip().lower():

                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"

                    break

    return False, "Wrong username or password."


# --------------------------------------------------
# 7. MAIN MENU
# --------------------------------------------------

def main():
    """Display the registration and login menu."""

    while True:

        print("\n==============================")
        print("       EARTHQUAKE APP")
        print("==============================")
        print("1. Register")
        print("2. Log in")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "3":
            print("Goodbye!")
            break

        if choice in ("1", "2"):

            name = input("Username: ")
            password = input("Password: ")

            if choice == "1":
                ok, message = register_user(name, password)

            else:
                ok, message = login_user(name, password)

            if ok:
                print("OK:", message)
            else:
                print("NO:", message)

        else:
            print("Invalid choice. Please select 1, 2 or 3.")


# --------------------------------------------------
# 8. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    main()
