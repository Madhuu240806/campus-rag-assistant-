"""SQLite audit log: who asked what, and what happened."""
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).parent / "audit.db"


def _connect():
    con = sqlite3.connect(DB, timeout=30)
    con.execute("CREATE TABLE IF NOT EXISTS log (time TEXT DEFAULT CURRENT_TIMESTAMP,"
                " user TEXT, role TEXT, question TEXT, status TEXT)")
    return con


def log_query(user, role, question, status):
    with closing(_connect()) as con, con:
        con.execute("INSERT INTO log (user, role, question, status) VALUES (?, ?, ?, ?)",
                    (user, role, question[:500], status))


def recent(limit=20):
    with closing(_connect()) as con:
        return con.execute("SELECT time, user, role, question, status FROM log "
                           "ORDER BY rowid DESC LIMIT ?", (limit,)).fetchall()
