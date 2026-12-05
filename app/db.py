import sqlite3
from datetime import datetime

import pandas as pd

from config import DB_PATH

COLUMNS = ["Time", "User", "Chance of leaving", "Risk band"]


def run(sql, params=()):
    """Run one SQL statement and return its rows. The table is created if missing."""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS checks (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "created TEXT, username TEXT, probability REAL, band TEXT)")
        rows = conn.execute(sql, params).fetchall()
    conn.close()
    return rows


def add_check(username, probability, band):
    """Save one check. Only the score and band are stored, never the customer's details."""
    run("INSERT INTO checks (created, username, probability, band) VALUES (?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username, probability, band))


def get_checks(username=None):
    """Newest first. Pass a username for one user's checks, or None for everyone's."""
    sql = "SELECT created, username, probability, band FROM checks"
    params = ()
    if username:
        sql += " WHERE username = ?"
        params = (username,)
    rows = run(sql + " ORDER BY id DESC", params)
    return pd.DataFrame(rows, columns=COLUMNS)


def clear_checks(username=None):
    if username:
        run("DELETE FROM checks WHERE username = ?", (username,))
    else:
        run("DELETE FROM checks")
