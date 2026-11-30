import streamlit as st

from blooms import db
from ui.tour import tour_button
from ui.widgets import numbered_steps

MIN_PASSWORD = 6


def _sign_in(username: str, role: str) -> None:
    st.session_state["username"] = username
    st.session_state["role"] = role
    st.rerun()


def render() -> None:
    # No navigation before sign-in; hide the (otherwise empty) sidebar left open after signing out.
    st.html("<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'] {display: none;}</style>")
    left, _, right = st.columns([1.15, 0.12, 1])

    with left:
        st.html('<div class="bv-eyebrow">Vignan · Bloom\'s Taxonomy toolkit</div>')
        st.title("Balanced exam papers, without the busywork.", anchor=False)
        st.markdown(
            "Blooms-VLITS tags every question in your bank with its Bloom's Taxonomy level, "
            "then builds question papers that match the mix of levels you want."
        )
        numbered_steps([
            ("Build a question bank", "Upload a Word or PDF question bank for each subject."),
            ("Every question is classified", "A fine-tuned BERT model tags each one, from Remember up to Create."),
            ("Generate a balanced paper", "Choose the Bloom mix and marks, preview, and download a .docx."),
        ])
        tour_button("guest", key="tour_login", width="content")

    with right, st.container(border=True):
        sign_in, sign_up = st.tabs(["Sign in", "Create account"])

        with sign_in, st.form("sign_in", border=False):
            username = st.text_input("Username", autocomplete="username")
            password = st.text_input("Password", type="password", autocomplete="current-password")
            if st.form_submit_button("Sign in", type="primary", width="stretch"):
                role = db.authenticate_user(username.strip(), password)
                if role:
                    _sign_in(username.strip(), role)
                else:
                    st.error("That username and password don't match.", icon=":material/error:")

        with sign_up, st.form("sign_up", border=False):
            new_username = st.text_input("Choose a username", autocomplete="username")
            new_password = st.text_input(
                "Password", type="password", autocomplete="new-password", help=f"At least {MIN_PASSWORD} characters."
            )
            confirm = st.text_input("Confirm password", type="password", autocomplete="new-password")
            role_label = st.radio(
                "I am", ["Faculty / student", "Admin"], horizontal=True,
                help="Admins can upload and manage question banks. Everyone can classify questions and generate papers.",
            )
            if st.form_submit_button("Create account", type="primary", width="stretch"):
                role = "admin" if role_label == "Admin" else "user"
                if not new_username.strip():
                    st.error("Please choose a username.")
                elif len(new_password) < MIN_PASSWORD:
                    st.error(f"Passwords need at least {MIN_PASSWORD} characters.")
                elif new_password != confirm:
                    st.error("The two passwords don't match.")
                elif db.register_user(new_username.strip(), new_password, role):
                    _sign_in(new_username.strip(), role)
                else:
                    st.error("That username is already taken.")
