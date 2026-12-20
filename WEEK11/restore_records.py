
"""
restore_records.py - Restore original earthquake records
from the Week 11 raw.csv backup.
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import load_csv, count_records


def main():

    data_file = Path(__file__).parent / "DATA" / "raw.csv"

    if not data_file.exists():
        print("ERROR: Original raw.csv file was not found.")
        return

    conn = connect_database()

    try:
        print("Restoring original earthquake records...")

        restored = load_csv(conn, data_file)

        total = count_records(conn)

        print(f"Records restored: {restored}")
        print(f"Total records in database: {total}")

        print("Earthquake records restored successfully.")

    except Exception as error:

        conn.rollback()
        print(f"Restoration failed: {error}")

    finally:

        conn.close()


if __name__ == "__main__":
    main()
