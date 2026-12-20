
"""
load_data.py - Week 11: Load earthquake data
and migrate existing users into the database.

Run with:
python load_data.py
"""

import sqlite3
from pathlib import Path

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

# Week 11 data folder
DATA_FOLDER = Path(__file__).parent / "DATA"

# Earthquake CSV file
CSV_FILE = DATA_FOLDER / "raw.csv"

# Week 9 users file
USERS_FILE = (
    Path(__file__).parent.parent
    / "WEEK9"
    / "DATA"
    / "users.txt"
)


# --------------------------------------------------
# 2. MAIN DATABASE LOADING FUNCTION
# --------------------------------------------------

def main():

    print("=" * 50)
    print("EARTHQUAKE MONITORING SYSTEM")
    print("DATABASE SETUP")
    print("=" * 50)

    conn = None

    try:

        # Connect to SQLite database
        print("\nConnecting to database...")

        conn = connect_database()

        print("Database connection successful.")

        # ------------------------------------------
        # CREATE USERS TABLE
        # ------------------------------------------

        print("\nCreating users table...")

        create_user_table(conn)

        print("Users table ready.")

        # ------------------------------------------
        # LOAD EARTHQUAKE DATA
        # ------------------------------------------

        print("\nLoading earthquake records...")

        if CSV_FILE.exists():

            loaded = load_csv(conn, CSV_FILE)

            total = count_records(conn)

            print(f"Successfully loaded {loaded} records.")
            print(f"Total records in database: {total}")

        else:

            print(
                f"ERROR: {CSV_FILE} was not found."
            )

            print("Please run fetch_data.py first.")

        # ------------------------------------------
        # MIGRATE WEEK 9 USERS
        # ------------------------------------------

        print("\nMigrating existing user accounts...")

        if USERS_FILE.exists():

            moved = migrate_users_file(
                conn,
                USERS_FILE
            )

            print(f"Successfully migrated {moved} user(s).")

        else:

            print(
                f"Week 9 users file not found: {USERS_FILE}"
            )

            print("No user migration was performed.")

        # ------------------------------------------
        # FINAL DATABASE SUMMARY
        # ------------------------------------------

        print("\n" + "=" * 50)
        print("DATABASE SUMMARY")
        print("=" * 50)

        print(f"Earthquake records: {count_records(conn)}")

        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users")

        total_users = cur.fetchone()[0]

        print(f"Registered users: {total_users}")

        print("\nDatabase setup completed successfully.")

    except (sqlite3.Error, OSError, ValueError) as error:

        print(f"\nDatabase setup failed: {error}")

        if conn is not None:
            conn.rollback()

    except Exception as error:

        print(f"\nUnexpected error: {error}")

        if conn is not None:
            conn.rollback()

    finally:

        if conn is not None:
            conn.close()
            print("\nDatabase connection closed.")


# --------------------------------------------------
# 3. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    main()
