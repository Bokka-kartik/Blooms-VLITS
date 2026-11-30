"""Step-by-step walkthrough, opened from a 'Take the tour' button (never automatically)."""
import streamlit as st

from blooms.bloom_levels import DESCRIPTIONS, LEVELS

_LEVELS_MD = "\n".join(f"| **{lvl}** | {DESCRIPTIONS[lvl]} |" for lvl in LEVELS)

_STEPS = {
    "welcome": (
        ":material/waving_hand: Welcome to Blooms-VLITS",
        "Blooms-VLITS helps faculty build **balanced exam papers**. You keep question banks per subject, "
        "every question is tagged with a **Bloom's Taxonomy level**, and the app picks questions to match the "
        "mix of levels you ask for.\n\nThis tour takes about a minute.",
    ),
    "levels": (
        ":material/stairs: Bloom's six levels",
        "Questions are sorted from simple recall up to original work:\n\n| Level | What it tests |\n|---|---|\n"
        + _LEVELS_MD,
    ),
    "banks": (
        ":material/upload_file: Build question banks",
        "Admins open **Upload questions** and add a `.docx` or `.pdf`, with **one question per line**. "
        "Numbering like `1.` or `Q3)` is removed automatically, and a difficulty at the end of a line "
        "(`Easy`, `(Medium)`, `[Hard]`) is picked up too.\n\n"
        "You review what was found, untick anything that isn't a question, and every question is then "
        "classified by the model and added to the bank.",
    ),
    "classify": (
        ":material/psychology: Classify any question",
        "In **Classify a question**, paste a question to see which Bloom level it targets. If you like it, "
        "add it to one of the subject banks with one click.",
    ),
    "generate": (
        ":material/description: Generate a balanced paper",
        "In **Generate paper**:\n\n1. Pick a question bank, the number of questions and the total marks.\n"
        "2. Choose a Bloom mix. Start from a preset (*Balanced*, *Foundational*, *Higher-order*) or set your own "
        "percentages.\n3. The **plan** table shows, level by level, whether the bank has enough questions.\n"
        "4. Click **Generate** to preview the paper and download it as a Word document.",
    ),
    "finish": (
        ":material/check_circle: You're all set",
        "- **My papers** keeps every paper you've generated, ready to preview or download again.\n"
        "- **Light or dark?** Open the **⋮ menu** in the top-right corner and choose *Light*, *Dark* or "
        "*System*. Your choice is remembered.\n"
        "- You can reopen this tour any time from the sidebar.",
    ),
}

_FLOWS = {
    "admin": ["welcome", "levels", "banks", "generate", "finish"],
    "user": ["welcome", "levels", "classify", "generate", "finish"],
    "guest": ["welcome", "levels", "banks", "classify", "generate", "finish"],
}


@st.dialog("Quick tour", width="medium")
def _tour_dialog(role: str) -> None:
    flow = _FLOWS.get(role, _FLOWS["guest"])
    step = min(st.session_state.get("tour_step", 0), len(flow) - 1)
    title, body = _STEPS[flow[step]]

    st.progress((step + 1) / len(flow), text=f"Step {step + 1} of {len(flow)}")
    st.markdown(f"### {title}")
    st.markdown(body)
    st.write("")

    back, _, nxt = st.columns([1, 2, 1])
    if back.button("Back", disabled=step == 0, width="stretch"):
        st.session_state["tour_step"] = step - 1
        st.rerun(scope="fragment")
    if step < len(flow) - 1:
        if nxt.button("Next", type="primary", width="stretch"):
            st.session_state["tour_step"] = step + 1
            st.rerun(scope="fragment")
    elif nxt.button("Finish", type="primary", width="stretch"):
        st.session_state["tour_step"] = 0
        st.rerun()


def tour_button(role: str, *, key: str, width: str = "stretch") -> None:
    if st.button("Take the tour", icon=":material/explore:", key=key, width=width):
        st.session_state["tour_step"] = 0
        _tour_dialog(role)
