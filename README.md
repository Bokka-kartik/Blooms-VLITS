# Blooms-VLITS

[![CI](https://github.com/Bokka-kartik/Blooms-VLITS/actions/workflows/ci.yml/badge.svg)](https://github.com/Bokka-kartik/Blooms-VLITS/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)

An educational NLP system that classifies engineering questions with a fine-tuned BERT model and generates exam question papers to a chosen Bloom's Taxonomy distribution.

[Live Demo](https://blooms-vlits-j8aodkrrjddn939dz94ajy.streamlit.app/) • [User Guide](docs/USER_GUIDE.md) • [Contributing](CONTRIBUTING.md) • [Research Paper](docs/research-paper.pdf)

**[Open interactive walkthrough](docs/architecture/walkthrough.html)** · Follow seven questions from Bloom’s mix to a Word paper, or see why generation stops.
On GitHub, select **Download raw file** (the down arrow), open the saved `walkthrough.html` in your browser, then press **Play**. From a checkout, open `docs/architecture/walkthrough.html` directly. It works offline.

> **New here?** Follow [Getting started](#getting-started), then press **Take the tour** in the app, or read the **[User Guide](docs/USER_GUIDE.md)**.

| Sign in | Question banks |
|---|---|
| ![Sign-in page, light theme](assets/screenshots/sign-in-light.png) | ![Question banks page, light theme](assets/screenshots/question-banks-light.png) |
| **Generate a paper (dark theme)** | **Built-in tour (dark theme)** |
| ![Generate paper page, dark theme](assets/screenshots/generate-dark.png) | ![Quick tour dialog, dark theme](assets/screenshots/tour-dark.png) |

## Why

Faculty have to make sure exam papers cover the right cognitive levels, from simple recall up to original work. Tagging a large question bank by hand is slow. Blooms-VLITS tags every question automatically with one of the six Revised Bloom's Taxonomy levels (**Remember, Understand, Apply, Analyze, Evaluate, Create**) and builds papers that match the mix you ask for.

## Features

- **Upload question banks** from Word or PDF. You review what was found before anything is saved.
- **Automatic classification** with a fine-tuned BERT model, run in batches with a progress bar.
- **Paper generator** with presets (*Balanced*, *Foundational*, *Higher-order*) or custom percentages. A live plan shows whether the bank has enough questions at each level.
- **In-app preview** and `.docx` download. No Microsoft Word needed, so it runs on any OS.
- **Bank management**: Bloom coverage per subject, CSV download, multi-row delete.
- **Accounts and roles**: bcrypt-hashed passwords. Admins manage banks; everyone can classify and generate.
- **Light and dark themes** in a calm, classic palette (⋮ menu → Light / Dark / System).
- **Guided tour** that walks new users through the workflow.

## How a paper comes together

Streamlit checks the requested Bloom mix against a subject’s CSV bank. The generator samples questions and writes a Word document. SQLite keeps the path so you can find it again under **My papers**.

[Open interactive walkthrough](docs/architecture/walkthrough.html) · [Architecture notes and source links](docs/architecture/README.md)

<details>
<summary>Static paper-generation diagram</summary>

<img src="docs/architecture/overview.svg" width="580" alt="The Generate page checks a CSV bank, calls the paper generator and records the document path in SQLite.">
</details>

## Getting started

```bash
git clone https://github.com/Bokka-kartik/Blooms-VLITS.git
cd Blooms-VLITS
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run main.py
```

Open the URL Streamlit prints (usually <http://localhost:8501>), create an account and press **Take the tour**.

### Model setup

The trained checkpoint is too large for Git. [Download it](https://drive.google.com/drive/folders/1-gOBLCihfu37dRkehKQCXRUwhLKZRuyH?usp=sharing) and place the folder in the project root:

```text
Blooms-VLITS/
└── fine_tuned_bert_bloom_taxonomy/
    ├── config.json
    ├── model.safetensors
    ├── tokenizer_config.json
    └── vocab.txt
```

Without the model the app still runs: you can sign in, browse banks and generate papers from the bundled `total` bank. Uploading and classifying show a notice until the model is installed.

## Project structure

```text
Blooms-VLITS/
├── main.py                 # entry point: streamlit run main.py
├── blooms/                 # core logic, no Streamlit (unit-tested)
│   ├── paths.py            #   every file location, resolved from the repo root
│   ├── db.py               #   SQLite: users (bcrypt), upload & paper history
│   ├── datasets.py         #   question banks: one CSV per subject
│   ├── extract.py          #   read questions from .docx / .pdf
│   ├── question_text.py    #   strip numbering, detect difficulty
│   ├── bloom_levels.py     #   the six levels, label normalization
│   ├── classifier.py       #   BERT model, loaded lazily on first use
│   └── paper.py            #   pick questions by Bloom mix, write .docx
├── ui/                     # Streamlit pages
│   ├── login.py            #   landing page + sign in / create account
│   ├── admin.py            #   question banks, upload, add, history
│   ├── user.py             #   generate paper, classify, my papers
│   ├── tour.py             #   step-by-step walkthrough dialog
│   └── widgets.py          #   shared header, tables, styles
├── data/
│   ├── datasets/total.csv  # bundled bank (~700 engineering questions)
│   ├── uploads/            # files admins uploaded
│   └── papers/             # generated papers
├── scripts/                # train_model.py, evaluate_model.py, classify.py
├── tests/                  # pytest: logic + headless UI smoke tests
├── docs/                   # USER_GUIDE.md, research-paper.pdf
├── assets/                 # logo, screenshots
├── .streamlit/config.toml  # light & dark theme
└── .github/                # CI, Dependabot, PR / issue templates
```

The SQLite database is created at `data/app.db` on first run (git-ignored).

## Testing

```bash
pip install -r requirements-dev.txt
ruff check .   # lint
pytest         # 100+ tests, about 20 s, no model needed
```

The tests cover the core logic, and they also drive the real Streamlit app headlessly: sign-up, sign-in errors, generating a paper, and rendering every page. [GitHub Actions](.github/workflows/ci.yml) runs the same checks on every pull request (Python 3.10 and 3.12), and [Dependabot](.github/dependabot.yml) opens weekly dependency PRs.

## Model training

```bash
pip install -r requirements.txt
python scripts/train_model.py        # fine-tune bert-base-uncased on data/datasets/total.csv
python scripts/evaluate_model.py     # accuracy + confusion matrix on a sample
python scripts/classify.py "Explain the working of a transformer."
```

## Research

The methodology and educational motivation are described in the [research paper](docs/research-paper.pdf).

## Contributing

Pull requests and issues are welcome. Please read **[CONTRIBUTING.md](CONTRIBUTING.md)** for setup, coding standards and the PR checklist.

## License

Apache License 2.0. See [LICENSE](LICENSE).
