import sqlite3

import pytest

from blooms import db, paths


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test.db"
    db.init_db(path)
    return path


def test_register_then_login_returns_role(db_path):
    assert db.register_user("alice", "s3cret", "admin", db_path) is True
    assert db.authenticate_user("alice", "s3cret", db_path) == "admin"


def test_duplicate_username_is_rejected(db_path):
    assert db.register_user("bob", "pw1", "user", db_path) is True
    assert db.register_user("bob", "pw2", "user", db_path) is False


def test_wrong_password_and_unknown_user_fail(db_path):
    db.register_user("carol", "right", "user", db_path)
    assert db.authenticate_user("carol", "wrong", db_path) is None
    assert db.authenticate_user("nobody", "right", db_path) is None


def test_password_is_not_stored_in_plain_text(db_path):
    db.register_user("dave", "plaintext-pw", "user", db_path)
    with sqlite3.connect(db_path) as conn:
        stored = conn.execute("SELECT password FROM users WHERE username='dave'").fetchone()[0]
    assert b"plaintext-pw" not in stored


def test_invalid_role_is_rejected_by_schema(db_path):
    assert db.register_user("eve", "pw", "superuser", db_path) is False
    assert db.authenticate_user("eve", "pw", db_path) is None


def test_creates_expected_tables(db_path):
    with sqlite3.connect(db_path) as conn:
        names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"users", "uploads", "generated_papers"} <= names


def test_init_is_idempotent(db_path):
    db.init_db(db_path)
    db.init_db(db_path)


def test_paper_history_is_per_user_and_newest_first(db_path):
    db.record_paper("ann", "Physics", paths.PAPERS_DIR / "a.docx", db_path)
    db.record_paper("ann", "Maths", paths.PAPERS_DIR / "b.docx", db_path)
    db.record_paper("ben", "Chem", paths.PAPERS_DIR / "c.docx", db_path)

    papers = db.list_papers("ann", db_path)
    assert [p["subject"] for p in papers] == ["Maths", "Physics"]
    assert papers[0]["file_path"] == "data/papers/b.docx"  # stored relative to the repo root
    assert paths.from_relative(papers[0]["file_path"]) == paths.PAPERS_DIR / "b.docx"


def test_upload_history(db_path):
    db.record_upload("root", "Physics", "physics.docx", paths.DATASET_DIR / "Physics.csv", 42, db_path)
    [upload] = db.list_uploads("root", db_path)
    assert upload["question_count"] == 42
    assert upload["dataset_path"] == "data/datasets/Physics.csv"
    assert db.list_uploads("someone-else", db_path) == []
