
"""
records.py - Week 10: API data stored in the 'records' table.

The table is created from raw.csv.
Each row can be identified by SQLite's built-in rowid.
"""

import pandas as pd
import sqlite3
from pathlib import Path

TABLE = "records"


def load_csv(conn, csv_path):
    """Load CSV data into the records table."""

    csv_path = Path(csv_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)

    if df.empty:
        raise ValueError("The CSV file contains no records.")

    if df.columns.duplicated().any():
        raise ValueError("The CSV contains duplicate column names.")

    df.to_sql(TABLE, conn, if_exists="replace", index=False)

    return len(df)


def get_columns(conn):
    """Return the column names of the records table."""

    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")

    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Return all records, including their row IDs."""

    return pd.read_sql(
        f"SELECT rowid AS row_id, * FROM {TABLE}",
        conn
    )


def count_records(conn):
    """Return the total number of records."""

    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")

    return cur.fetchone()[0]


def _check_column(conn, column):
    """Check that a column exists in the records table."""

    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text):
    """Search for text within a selected column."""

    _check_column(conn, column)

    if not str(text).strip():
        return get_all_records(conn).iloc[0:0]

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
    """Insert one new record."""

    if not values:
        raise ValueError("No record values were provided.")

    for column in values:
        _check_column(conn, column)

    names = ", ".join(values.keys())
    marks = ", ".join("?" for _ in values)

    sql = f"INSERT INTO {TABLE} ({names}) VALUES ({marks})"

    try:
        cur = conn.cursor()
        cur.execute(sql, tuple(values.values()))
        conn.commit()

    except sqlite3.Error:
        conn.rollback()
        raise


def update_record(conn, row_id, column, value):
    """Update one value in a selected record."""

    _check_column(conn, column)

    if not isinstance(row_id, int) or row_id <= 0:
        raise ValueError("Record ID must be a positive integer.")

    try:
        cur = conn.cursor()

        cur.execute(
            f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?",
            (value, row_id)
        )

        conn.commit()
        return cur.rowcount

    except sqlite3.Error:
        conn.rollback()
        raise


def delete_record(conn, row_id):
    """Delete one record using its row ID."""

    if not isinstance(row_id, int) or row_id <= 0:
        raise ValueError("Record ID must be a positive integer.")

    try:
        cur = conn.cursor()
        cur.execute(
            f"DELETE FROM {TABLE} WHERE rowid = ?",
            (row_id,)
        )

        conn.commit()
        return cur.rowcount

    except sqlite3.Error:
        conn.rollback()
        raise
