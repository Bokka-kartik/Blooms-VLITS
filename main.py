"""Blooms-VLITS entry point:  streamlit run main.py"""
import streamlit as st

from blooms import db, paths
from ui import admin, login, user
from ui.tour import tour_button
from ui.widgets import apply_style

st.set_page_config(page_title="Blooms-VLITS", page_icon=":material/school:", layout="wide")


@st.cache_resource
def _setup() -> None:
    paths.ensure_dirs()
    db.init_db()


_setup()
apply_style()
st.logo(str(paths.ROOT / "assets" / "logo.svg"), size="large")

if "username" not in st.session_state:
    page = st.navigation([st.Page(login.render, title="Sign in", icon=":material/login:")], position="hidden")
else:
    role = st.session_state["role"]
    sections = {"Papers": user.PAGES}
    if role == "admin":
        sections = {"Question banks": admin.PAGES, **sections}
    page = st.navigation(sections)

    with st.sidebar:
        st.caption(f":material/person: Signed in as **{st.session_state['username']}** · {role}")
        tour_button(role, key="tour_sidebar")
        if st.button("Sign out", icon=":material/logout:", width="stretch"):
            st.session_state.clear()
            st.rerun()
        st.caption(":material/contrast: Light or dark: ⋮ menu, top right")

page.run()
