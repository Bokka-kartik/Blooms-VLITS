"""Small shared building blocks. Colours come from .streamlit/config.toml, never hard-coded,
so everything follows the Light / Dark switch."""
import html

import pandas as pd
import streamlit as st

from blooms.bloom_levels import DESCRIPTIONS, LEVELS
from blooms.paths import MODEL_DOWNLOAD_URL

_CSS = """
<style>
[data-testid="stMainBlockContainer"] { max-width: 1150px; padding-top: 5rem; }
h1, h2, h3 { letter-spacing: -0.01em; }
.bv-eyebrow { text-transform: uppercase; letter-spacing: .14em; font-size: .72rem; opacity: .65; margin-bottom: .2rem; }
.bv-subtitle { opacity: .75; margin-top: -.4rem; margin-bottom: 1.4rem; max-width: 46rem; }
.bv-steps { margin: .4rem 0 0; }
.bv-step { display: flex; gap: .95rem; align-items: flex-start; margin: 1.05rem 0; }
.bv-step .num { flex: 0 0 2rem; height: 2rem; border-radius: 50%; border: 1.5px solid currentColor;
  display: flex; align-items: center; justify-content: center; font-family: "Source Serif Pro", Georgia, serif;
  opacity: .8; }
.bv-step .title { font-weight: 600; margin: .1rem 0 .15rem; }
.bv-step .body { opacity: .78; margin: 0; line-height: 1.5; }
.bv-rule { border: 0; border-top: 1px solid rgba(128,128,128,.25); margin: 1.5rem 0; }
</style>
"""


def apply_style() -> None:
    st.html(_CSS)


def page_header(title: str, subtitle: str = "", eyebrow: str = "") -> None:
    if eyebrow:
        st.html(f'<div class="bv-eyebrow">{html.escape(eyebrow)}</div>')
    st.title(title, anchor=False)
    if subtitle:
        st.html(f'<div class="bv-subtitle">{html.escape(subtitle)}</div>')


def numbered_steps(steps: list[tuple[str, str]]) -> None:
    items = "".join(
        f'<div class="bv-step"><div class="num">{i}</div><div>'
        f'<div class="title">{html.escape(t)}</div><p class="body">{html.escape(b)}</p></div></div>'
        for i, (t, b) in enumerate(steps, 1)
    )
    st.html(f'<div class="bv-steps">{items}</div>')


def section(title: str) -> None:
    st.subheader(title, anchor=False, divider=False)


def empty_state(icon: str, title: str, body: str) -> None:
    with st.container(border=True):
        st.markdown(f"#### {icon} {title}")
        st.caption(body)


def model_missing_notice(feature: str = "Classification") -> None:
    st.info(
        f"**{feature} needs the trained model, which isn't installed yet.** "
        f"[Download it]({MODEL_DOWNLOAD_URL}) and put the `fine_tuned_bert_bloom_taxonomy/` folder in the "
        "project root, then restart the app. Generating papers from existing banks works without it.",
        icon=":material/info:",
    )


def level_coverage_table(counts: dict[str, int], requested: dict[str, int] | None = None) -> None:
    """Per-level table. With `requested`, shows whether the bank can cover the plan."""
    rows = []
    for level in LEVELS:
        row = {"Level": level, "In bank": counts.get(level, 0)}
        if requested is not None:
            need = requested.get(level, 0)
            row["Needed"] = need
            row["Status"] = "—" if need == 0 else ("✓ Enough" if counts.get(level, 0) >= need else "✗ Short")
        else:
            row["What it tests"] = DESCRIPTIONS[level]
        rows.append(row)

    total = max(1, sum(counts.values()))
    config = {"In bank": st.column_config.NumberColumn(format="%d")}
    if requested is None:
        df = pd.DataFrame(rows)
        df["Share"] = df["In bank"] / total
        config["Share"] = st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1)
        df = df[["Level", "In bank", "Share", "What it tests"]]
    else:
        df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True, width="stretch", column_config=config)


def format_timestamp(value: str) -> str:
    try:
        return pd.Timestamp(value).strftime("%d %b %Y, %H:%M")
    except (ValueError, TypeError):
        return str(value)
