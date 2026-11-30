"""Run the real Streamlit app headlessly and click through the main flows.

The model is never needed: these cover sign-in, navigation and paper generation."""
import shutil

import pytest
from streamlit.testing.v1 import AppTest

from blooms import db, paths

TIMEOUT = 30


@pytest.fixture
def app_env(tmp_path, monkeypatch):
    """Point every data path at a temp copy so tests never touch the real data/ folder."""
    (tmp_path / "datasets").mkdir()
    shutil.copy(paths.DATASET_DIR / "total.csv", tmp_path / "datasets" / "total.csv")
    monkeypatch.setattr(paths, "DB_PATH", tmp_path / "app.db")
    monkeypatch.setattr(paths, "UPLOADS_DIR", tmp_path / "uploads")
    monkeypatch.setattr(paths, "PAPERS_DIR", tmp_path / "papers")
    monkeypatch.setattr(paths, "DATASET_DIR", tmp_path / "datasets")
    db.init_db()
    return tmp_path


def signed_in(role):
    at = AppTest.from_file("../main.py", default_timeout=TIMEOUT)
    at.session_state["username"] = "tester"
    at.session_state["role"] = role
    return at.run()


def test_login_page_renders(app_env):
    at = AppTest.from_file("../main.py", default_timeout=TIMEOUT).run()
    assert not at.exception
    assert "Balanced exam papers" in at.title[0].value
    assert [t.label for t in at.tabs] == ["Sign in", "Create account"]


def test_sign_up_signs_you_in(app_env):
    at = AppTest.from_file("../main.py", default_timeout=TIMEOUT).run()
    at.text_input[2].input("newbie")
    at.text_input[3].input("secret123")
    at.text_input[4].input("secret123")
    at.button[2].click().run()  # "Create account" (after tour + sign in)
    assert not at.exception
    assert at.session_state["username"] == "newbie"
    assert at.session_state["role"] == "user"


def test_short_password_is_refused(app_env):
    at = AppTest.from_file("../main.py", default_timeout=TIMEOUT).run()
    at.text_input[2].input("newbie")
    at.text_input[3].input("123")
    at.text_input[4].input("123")
    at.button[2].click().run()
    assert "username" not in at.session_state
    assert any("at least" in e.value for e in at.error)


def test_wrong_password_shows_error(app_env):
    db.register_user("ann", "correct-horse", "user")
    at = AppTest.from_file("../main.py", default_timeout=TIMEOUT).run()
    at.text_input[0].input("ann")
    at.text_input[1].input("wrong")
    at.button[1].click().run()
    assert "username" not in at.session_state
    assert at.error


def test_user_generates_a_paper(app_env):
    at = signed_in("user")
    assert not at.exception
    assert at.title[0].value == "Generate a question paper"
    generate = next(b for b in at.button if b.label == "Generate paper")
    assert not generate.disabled
    generate.click().run()
    assert not at.exception
    assert at.session_state["last_paper"].endswith(".docx")
    assert len(db.list_papers("tester")) == 1


def test_generate_disabled_when_mix_is_not_100(app_env):
    at = signed_in("user")
    at.number_input(key="pct_Remember").set_value(90).run()
    assert next(b for b in at.button if b.label == "Generate paper").disabled


def _render(module_name: str, page_name: str) -> None:
    import importlib

    import streamlit as st

    from ui.widgets import apply_style

    st.session_state.setdefault("username", "tester")
    st.session_state.setdefault("role", "admin")
    apply_style()
    getattr(importlib.import_module(module_name), page_name)()


@pytest.mark.parametrize("module_name, page_name", [
    ("ui.user", "generate"), ("ui.user", "classify"), ("ui.user", "my_papers"),
    ("ui.admin", "banks"), ("ui.admin", "upload"), ("ui.admin", "add_question"), ("ui.admin", "history"),
])
def test_every_page_renders(app_env, module_name, page_name):
    at = AppTest.from_function(_render, args=(module_name, page_name), default_timeout=TIMEOUT).run()
    assert not at.exception, at.exception
    assert at.title, "page should render a title"


def test_admin_sidebar_has_both_sections(app_env):
    at = signed_in("admin")
    assert not at.exception
    assert any(b.label == "Take the tour" for b in at.sidebar.button)
    assert any(b.label == "Sign out" for b in at.sidebar.button)
