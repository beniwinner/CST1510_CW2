
"""
promote_admin.py - Initial administrator account setup.
Run once to promote an existing account.
"""

from app_model.db import connect_database


USERNAME = "63wnr"


def main():

    conn = connect_database()

    try:

        cur = conn.cursor()

        cur.execute(
            "SELECT username FROM users WHERE username = ? COLLATE NOCASE",
            (USERNAME,)
        )

        user = cur.fetchone()

        if user is None:
            print(f"User '{USERNAME}' was not found.")
            return

        cur.execute(
            """
            UPDATE users
            SET role = ?
            WHERE username = ? COLLATE NOCASE
            """,
            ("admin", USERNAME)
        )

        conn.commit()

        cur.execute(
            "SELECT username, role FROM users WHERE username = ? COLLATE NOCASE",
            (USERNAME,)
        )

        updated_user = cur.fetchone()

        print("Administrator account updated successfully.")
        print(f"Username: {updated_user[0]}")
        print(f"Role: {updated_user[1]}")

    except Exception as error:

        conn.rollback()
        print(f"Could not update administrator account: {error}")

    finally:

        conn.close()


if __name__ == "__main__":
    main()
