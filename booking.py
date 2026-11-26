"""Simulate lending shared equipment with a local SQLite database."""

import argparse
import sqlite3
from contextlib import closing
from datetime import date


def book(database, item, start, end):
    """Insert a non-overlapping loan for the half-open interval [start, end)."""
    if start >= end or not item.strip():
        raise ValueError("Provide an item and an end date after the start date.")

    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY,
                item TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                CHECK (start_date < end_date)
            )"""
        )
        item = item.strip().casefold()
        start, end = start.isoformat(), end.isoformat()
        conflict = connection.execute(
            """SELECT id FROM loans
               WHERE item = ? AND start_date < ? AND end_date > ?
               LIMIT 1""",
            (item, end, start),
        ).fetchone()
        if conflict:
            raise ValueError(f"Overlaps loan #{conflict[0]}.")

        cursor = connection.execute(
            "INSERT INTO loans (item, start_date, end_date) VALUES (?, ?, ?)",
            (item, start, end),
        )
        return cursor.lastrowid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item")
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("--db", default="loans.db")
    args = parser.parse_args()
    try:
        loan_id = book(args.db, args.item, args.start, args.end)
    except (ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Booking failed: {error}\n")
    print(f"Booked loan #{loan_id}.")


if __name__ == "__main__":
    main()
