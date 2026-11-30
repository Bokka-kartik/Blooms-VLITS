"""Admin-only pages: question banks, upload questions, add a question, upload history."""
import pandas as pd
import streamlit as st

from blooms import classifier, datasets, db, paths
from blooms.extract import SUPPORTED_TYPES, extract_questions
from ui.widgets import empty_state, format_timestamp, level_coverage_table, model_missing_notice, page_header

_FORMAT_HELP = """
One question per line (paragraph). Numbering such as `1.`, `2)` or `Q3.` is removed, and a difficulty at the
end of a line is picked up:

```text
1. Define Ohm's law. (Easy)
2. Explain the working of a transformer. [Medium]
Q3. Design a circuit that converts AC to DC. Hard
```
"""


def _subject_picker(key: str) -> str | None:
    subject = st.selectbox(
        "Question bank", datasets.list_subjects(), index=None, accept_new_options=True, key=key,
        placeholder="Choose a bank, or type a new subject name",
    )
    if not subject:
        return None
    try:
        return datasets.clean_subject(subject)
    except ValueError as err:
        st.error(str(err))
        return None


# --- Question banks ----------------------------------------------------------------

def banks() -> None:
    page_header("Question banks", "Browse each subject's questions, check Bloom coverage, and tidy up.",
                eyebrow="Admin")
    subjects = datasets.list_subjects()
    if not subjects:
        empty_state(":material/folder_open:", "No question banks yet",
                    "Use Upload questions to create the first one.")
        return

    total_questions = sum(len(datasets.load_subject(s)) for s in subjects)
    m1, m2, m3 = st.columns(3)
    m1.metric("Question banks", len(subjects), border=True)
    m2.metric("Questions in all banks", f"{total_questions:,}", border=True)
    m3.metric("Your uploads", len(db.list_uploads(st.session_state["username"])), border=True)

    subject = st.selectbox("Question bank", subjects)
    bank = datasets.load_subject(subject)

    st.markdown("**Bloom coverage**")
    level_coverage_table(datasets.level_counts(bank))

    head, csv = st.columns([3, 1], vertical_alignment="bottom")
    head.markdown(f"**Questions** · {len(bank):,}")
    csv.download_button("Download CSV", bank.to_csv(index=False).encode(), file_name=f"{subject}.csv",
                        mime="text/csv", width="stretch", icon=":material/download:", on_click="ignore")
    event = st.dataframe(
        bank.rename(columns={"question": "Question", "bloom_taxonomy_level": "Bloom level",
                             "difficulty": "Difficulty"}),
        width="stretch", height=380, on_select="rerun", selection_mode="multi-row", key=f"table_{subject}",
        column_config={"Question": st.column_config.TextColumn(width="large")},
    )
    selected = event.selection.rows
    if selected:
        with st.popover(f"Delete {len(selected)} selected", icon=":material/delete:"):
            st.markdown(f"Remove **{len(selected)}** question(s) from *{subject}*? This can't be undone.")
            if st.button("Yes, delete", type="primary"):
                removed = datasets.delete_rows(subject, [bank.index[i] for i in selected])
                st.toast(f"Deleted {removed} question(s).", icon=":material/delete:")
                st.rerun()
    else:
        st.caption("Tick rows in the table to delete them.")


# --- Upload questions --------------------------------------------------------------

def upload() -> None:
    page_header("Upload questions", "Add a Word or PDF question bank. You'll review the questions before anything "
                "is saved.", eyebrow="Admin")
    model_ready = classifier.model_available()
    if not model_ready:
        model_missing_notice("Uploading")

    subject = _subject_picker("upload_subject")
    file = st.file_uploader("Question bank file", type=list(SUPPORTED_TYPES))
    with st.expander("How should the file be formatted?", icon=":material/help:"):
        st.markdown(_FORMAT_HELP)
    if not file:
        return

    target = paths.UPLOADS_DIR / file.name
    target.write_bytes(file.getbuffer())
    try:
        found = extract_questions(target)
    except Exception as err:  # corrupt or unreadable files
        st.error(f"Couldn't read that file: {err}")
        return
    if not found:
        st.warning("No questions found. Check the file follows the format above.")
        return

    st.markdown(f"**Found {len(found)} questions.** Untick anything that isn't a question (titles, instructions).")
    review = st.data_editor(
        pd.DataFrame([{"Keep": True, **q} for q in found]).rename(
            columns={"question": "Question", "difficulty": "Difficulty"}),
        hide_index=True, width="stretch", height=320, disabled=["Question", "Difficulty"],
        column_config={"Keep": st.column_config.CheckboxColumn(width="small"),
                       "Question": st.column_config.TextColumn(width="large")},
        key=f"review_{file.file_id}",
    )
    keep = review[review["Keep"]]
    if st.button(f"Classify and add {len(keep)} questions", type="primary", icon=":material/upload:",
                 disabled=not (model_ready and subject and len(keep))):
        progress = st.progress(0.0, text="Loading the model…")
        levels = classifier.classify_many(
            keep["Question"].tolist(),
            on_progress=lambda done, total: progress.progress(done / total, text=f"Classified {done} of {total}"),
        )
        rows = [{"question": q, "bloom_taxonomy_level": lvl, "difficulty": d}
                for q, lvl, d in zip(keep["Question"], levels, keep["Difficulty"])]
        dataset_path = datasets.append_questions(subject, rows)
        db.record_upload(st.session_state["username"], subject, file.name, dataset_path, len(rows))
        progress.empty()
        st.success(f"Added {len(rows)} questions to **{subject}**.", icon=":material/check_circle:")
    elif not subject:
        st.caption("Choose or name a question bank above to continue.")


# --- Add a question ----------------------------------------------------------------

def add_question() -> None:
    page_header("Add a question", "Type a single question. It's classified and saved to the bank you choose.",
                eyebrow="Admin")
    if not classifier.model_available():
        model_missing_notice()
        return

    subject = _subject_picker("add_subject")
    with st.form("add_question", clear_on_submit=True):
        question = st.text_area("Question")
        difficulty = st.segmented_control("Difficulty", ["Easy", "Medium", "Hard"], default="Medium")
        submitted = st.form_submit_button("Classify and save", type="primary", icon=":material/add:")
    if submitted:
        if not subject or not question.strip():
            st.warning("Choose a question bank and type a question.")
            return
        with st.spinner("Classifying…"):
            level = classifier.classify_question(question.strip())
        datasets.append_questions(subject, [{
            "question": question.strip(), "bloom_taxonomy_level": level, "difficulty": difficulty or "Unknown",
        }])
        st.success(f"Saved to **{subject}** as **{level}**.", icon=":material/check_circle:")


# --- Upload history ----------------------------------------------------------------

def history() -> None:
    page_header("Upload history", "Files you've uploaded, newest first.", eyebrow="Admin")
    uploads = db.list_uploads(st.session_state["username"])
    if not uploads:
        empty_state(":material/history:", "Nothing uploaded yet", "Your uploads will be listed here.")
        return

    for item in uploads:
        source = paths.UPLOADS_DIR / item["file_name"]
        with st.container(border=True):
            info, dl = st.columns([3, 1], vertical_alignment="center")
            info.markdown(f"**{item['subject']}** · {item['file_name']}")
            info.caption(f"{item['question_count'] or 0} questions · {format_timestamp(item['uploaded_at'])}")
            if source.exists():
                dl.download_button("Original file", source.read_bytes(), file_name=item["file_name"],
                                   key=f"up_{item['id']}", width="stretch", icon=":material/download:",
                                   on_click="ignore")


PAGES = [
    st.Page(banks, title="Question banks", icon=":material/library_books:", url_path="banks"),
    st.Page(upload, title="Upload questions", icon=":material/upload_file:", url_path="upload"),
    st.Page(add_question, title="Add a question", icon=":material/add_circle:", url_path="add"),
    st.Page(history, title="Upload history", icon=":material/history:", url_path="history"),
]
