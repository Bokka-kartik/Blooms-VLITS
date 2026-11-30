"""SQLite storage: users (bcrypt-hashed passwords), upload history and paper history."""
import sqlite3
from contextlib import closing
from pathlib import Path

import bcrypt

from blooms import paths

ROLES = ("user", "admin")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT CHECK(role IN ('admin', 'user')));
CREATE TABLE IF NOT EXISTS uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admin TEXT,
    subject TEXT,
    file_name TEXT,
    dataset_path TEXT,
    question_count INTEGER DEFAULT 0,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS generated_papers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    subject TEXT,
    file_path TEXT,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
"""


def _connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = Path(db_path or paths.DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | None = None) -> None:
    with closing(_connect(db_path)) as conn, conn:
        conn.executescript(_SCHEMA)


# --- users ------------------------------------------------------------------------

def register_user(username: str, password: str, role: str, db_path: Path | None = None) -> bool:
    """False if the username is taken or the role is invalid."""
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        with closing(_connect(db_path)) as conn, conn:
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, hashed, role))
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_user(username: str, password: str, db_path: Path | None = None) -> str | None:
    """The user's role if the credentials are right, else None."""
    with closing(_connect(db_path)) as conn:
        row = conn.execute("SELECT password, role FROM users WHERE username = ?", (username,)).fetchone()
    if row and bcrypt.checkpw(password.encode("utf-8"), row["password"]):
        return row["role"]
    return None


# --- history ----------------------------------------------------------------------

def record_upload(admin: str, subject: str, file_name: str, dataset_path: Path, question_count: int,
                  db_path: Path | None = None) -> None:
    with closing(_connect(db_path)) as conn, conn:
        conn.execute(
            "INSERT INTO uploads (admin, subject, file_name, dataset_path, question_count) VALUES (?, ?, ?, ?, ?)",
            (admin, subject, file_name, paths.to_relative(dataset_path), question_count),
        )


def list_uploads(admin: str, db_path: Path | None = None) -> list[dict]:
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            "SELECT * FROM uploads WHERE admin = ? ORDER BY uploaded_at DESC, id DESC", (admin,)
        ).fetchall()
    return [dict(r) for r in rows]


def record_paper(username: str, subject: str, file_path: Path, db_path: Path | None = None) -> None:
    with closing(_connect(db_path)) as conn, conn:
        conn.execute(
            "INSERT INTO generated_papers (username, subject, file_path) VALUES (?, ?, ?)",
            (username, subject, paths.to_relative(file_path)),
        )


def list_papers(username: str, db_path: Path | None = None) -> list[dict]:
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            "SELECT * FROM generated_papers WHERE username = ? ORDER BY generated_at DESC, id DESC", (username,)
        ).fetchall()
    return [dict(r) for r in rows]
