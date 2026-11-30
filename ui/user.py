"""Pages every signed-in user gets: generate a paper, classify a question, my papers."""
import re
from pathlib import Path

import streamlit as st

from blooms import classifier, datasets, db, paths
from blooms.bloom_levels import DESCRIPTIONS, LEVELS
from blooms.paper import calculate_questions_per_bloom, generate_question_paper, read_paper
from ui.widgets import empty_state, format_timestamp, level_coverage_table, model_missing_notice, page_header

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

PRESETS = {
    "Balanced": (20, 20, 20, 15, 15, 10),
    "Foundational": (30, 30, 20, 10, 5, 5),
    "Higher-order": (10, 10, 20, 20, 20, 20),
}


def _apply_preset() -> None:
    preset = st.session_state.get("preset")
    if preset in PRESETS:
        for level, value in zip(LEVELS, PRESETS[preset]):
            st.session_state[f"pct_{level}"] = value


def _mark_custom() -> None:
    st.session_state["preset"] = None


def _paper_preview(path: Path) -> None:
    lines = read_paper(path)
    with st.container(border=True, height=360):
        for line in lines:
            if line.startswith("Question Paper:"):
                st.markdown(f"#### {line}")
            else:
                # "1. Question" would otherwise render as a one-item Markdown list numbered 1
                st.markdown(re.sub(r"^(\d+)\.", r"**\1.**", line))


# --- Generate paper ----------------------------------------------------------------

def generate() -> None:
    page_header(
        "Generate a question paper",
        "Pick a question bank, choose how much of each Bloom level you want, and download a ready-to-print paper.",
        eyebrow="Papers",
    )
    subjects = datasets.list_subjects()
    if not subjects:
        empty_state(":material/folder_open:", "No question banks yet",
                    "An admin needs to upload a question bank first (Upload questions).")
        return

    if "pct_Remember" not in st.session_state:
        st.session_state["preset"] = "Balanced"
        _apply_preset()

    setup, plan = st.columns([1.35, 1], gap="large")

    with setup:
        with st.container(border=True):
            st.markdown("**1 · Paper details**")
            subject = st.selectbox("Question bank", subjects)
            bank = datasets.load_subject(subject)
            counts = datasets.level_counts(bank)
            c1, c2 = st.columns(2)
            num_questions = c1.number_input("Number of questions", 1, 50, min(10, max(1, len(bank))))
            total_marks = c2.number_input("Total marks", 10, 200, 50, step=5)
            marks_each, leftover = divmod(total_marks, num_questions)
            if leftover:
                st.caption(f":material/warning: Each question gets {marks_each} marks, so the paper adds up to "
                           f"{marks_each * num_questions}, not {total_marks}. Pick numbers that divide evenly.")
            else:
                st.caption(f"Each question carries **{marks_each} marks**.")

        with st.container(border=True):
            st.markdown("**2 · Bloom's mix (%)**")
            st.segmented_control("Start from a preset", list(PRESETS), key="preset", on_change=_apply_preset)
            grid = st.columns(3)
            for i, level in enumerate(LEVELS):
                grid[i % 3].number_input(level, 0, 100, step=5, key=f"pct_{level}",
                                         help=DESCRIPTIONS[level], on_change=_mark_custom)
            distribution = {level: st.session_state[f"pct_{level}"] for level in LEVELS}
            total_pct = sum(distribution.values())
            if total_pct == 100:
                st.caption(":material/check: Adds up to 100%.")
            else:
                st.caption(f":material/warning: Adds up to **{total_pct}%**. It needs to be exactly 100%.")

    with plan:
        st.markdown("**3 · Plan**")
        requested = calculate_questions_per_bloom(num_questions, distribution)
        level_coverage_table(counts, requested)
        short = [lvl for lvl in LEVELS if requested[lvl] > counts[lvl]]
        if short:
            st.caption(f"Not enough **{', '.join(short)}** questions in *{subject}*. "
                       "Lower those percentages or the number of questions.")
        ready = total_pct == 100 and not short
        if st.button("Generate paper", type="primary", width="stretch", disabled=not ready,
                     icon=":material/description:"):
            try:
                path = generate_question_paper(subject, num_questions, total_marks, distribution)
                db.record_paper(st.session_state["username"], subject, path)
                st.session_state["last_paper"] = str(path)
            except ValueError as err:
                st.error(str(err))

    last = st.session_state.get("last_paper")
    if last and Path(last).exists():
        st.html('<hr class="bv-rule">')
        head, dl = st.columns([3, 1], vertical_alignment="bottom")
        head.subheader("Your paper is ready", anchor=False)
        dl.download_button("Download .docx", Path(last).read_bytes(), file_name=Path(last).name,
                           mime=DOCX_MIME, type="primary", width="stretch", icon=":material/download:",
                           on_click="ignore")
        _paper_preview(Path(last))


# --- Classify a question -----------------------------------------------------------

def classify() -> None:
    page_header(
        "Classify a question",
        "See which Bloom's Taxonomy level a question targets, then add it to a question bank if you like.",
        eyebrow="Questions",
    )
    if not classifier.model_available():
        model_missing_notice()
        return

    with st.form("classify"):
        question = st.text_area("Question", placeholder="e.g. Compare TCP and UDP for real-time video streaming.")
        submitted = st.form_submit_button("Classify", type="primary", icon=":material/psychology:")
    if submitted:
        if question.strip():
            with st.spinner("Classifying… (the first run loads the model)"):
                st.session_state["classified"] = (question.strip(), classifier.classify_question(question.strip()))
        else:
            st.warning("Type a question first.")

    result = st.session_state.get("classified")
    if not result:
        return
    text, level = result
    with st.container(border=True):
        a, b = st.columns([1, 2.4], vertical_alignment="center")
        a.metric("Bloom level", level)
        b.markdown(f"**{DESCRIPTIONS[level]}**")
        b.caption(f"“{text}”")

    subjects = datasets.list_subjects()
    if subjects:
        with st.expander("Add this question to a question bank", icon=":material/library_add:"):
            c1, c2 = st.columns(2)
            subject = c1.selectbox("Question bank", subjects, key="classify_subject")
            difficulty = c2.segmented_control("Difficulty", ["Easy", "Medium", "Hard"], default="Medium")
            if st.button("Add question", type="primary"):
                datasets.append_questions(subject, [{
                    "question": text, "bloom_taxonomy_level": level, "difficulty": difficulty or "Unknown",
                }])
                st.session_state.pop("classified")
                st.toast(f"Added to {subject}.", icon=":material/check:")
                st.rerun()


# --- My papers ---------------------------------------------------------------------

def my_papers() -> None:
    page_header("My papers", "Every paper you've generated, newest first.", eyebrow="Papers")
    papers = db.list_papers(st.session_state["username"])
    if not papers:
        empty_state(":material/description:", "No papers yet", "Papers you generate will appear here.")
        return

    for paper in papers:
        path = paths.from_relative(paper["file_path"])
        with st.container(border=True):
            info, dl = st.columns([3, 1], vertical_alignment="center")
            info.markdown(f"**{paper['subject']}**")
            info.caption(f"Generated {format_timestamp(paper['generated_at'])}")
            if not path.exists():
                dl.caption("File no longer on disk")
                continue
            dl.download_button("Download", path.read_bytes(), file_name=path.name, mime=DOCX_MIME,
                               key=f"dl_{paper['id']}", width="stretch", icon=":material/download:",
                               on_click="ignore")
            with st.expander("Preview"):
                _paper_preview(path)


PAGES = [
    st.Page(generate, title="Generate paper", icon=":material/description:", url_path="generate"),
    st.Page(classify, title="Classify a question", icon=":material/psychology:", url_path="classify"),
    st.Page(my_papers, title="My papers", icon=":material/folder:", url_path="papers"),
]
