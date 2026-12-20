
"""
records.py - Week 10: manage earthquake records.
"""

import pandas as pd

TABLE = "records"


def load_csv(conn, csv_path):
    """Load CSV data into the records table."""

    df = pd.read_csv(csv_path)

    df.to_sql(
        TABLE,
        conn,
        if_exists="replace",
        index=False
    )

    return len(df)


def get_columns(conn):
    """Return the column names of the records table."""

    cur = conn.cursor()

    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")

    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Retrieve all earthquake records as a DataFrame."""

    return pd.read_sql(
        f"SELECT rowid AS row_id, * FROM {TABLE}",
        conn
    )


def count_records(conn):
    """Count the earthquake records."""

    cur = conn.cursor()

    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")

    return cur.fetchone()[0]


def _check_column(conn, column):
    """Check that the requested column exists."""

    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text):
    """Search for text in a selected column."""

    _check_column(conn, column)

    sql = (
        f"SELECT rowid AS row_id, * FROM {TABLE} "
        f"WHERE {column} LIKE ?"
    )

    return pd.read_sql(
        sql,
        conn,
        params=(f"%{text}%",)
    )


def add_record(conn, values):
    """Add a new earthquake record."""

    for column in values:
        _check_column(conn, column)

    names = ", ".join(values)

    marks = ", ".join("?" for _ in values)

    cur = conn.cursor()

    cur.execute(
        f"INSERT INTO {TABLE} ({names}) VALUES ({marks})",
        tuple(values.values())
    )

    conn.commit()


def update_record(conn, row_id, column, value):
    """Update one field in an earthquake record."""

    _check_column(conn, column)

    cur = conn.cursor()

    cur.execute(
        f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?",
        (value, row_id)
    )

    conn.commit()

    return cur.rowcount


def delete_record(conn, row_id):
    """Delete an earthquake record."""

    cur = conn.cursor()

    cur.execute(
        f"DELETE FROM {TABLE} WHERE rowid = ?",
        (row_id,)
    )

    conn.commit()

    return cur.rowcount
