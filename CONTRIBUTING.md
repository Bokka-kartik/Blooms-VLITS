# Contributing to Blooms-VLITS

Thanks for helping out! This page explains how to set up, which standards the code follows, and what a pull request needs before it can be merged.

## Setup

```bash
git clone https://github.com/Bokka-kartik/Blooms-VLITS.git
cd Blooms-VLITS
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt   # lint + tests (no torch needed)
pip install -r requirements.txt       # only if you want to run the full app
pre-commit install                    # runs ruff on every commit
```

## Workflow

1. Start a branch from the latest `main`: `git switch main && git pull && git switch -c <type>/<short-name>`.
   Branch types: `feat/`, `fix/`, `docs/`, `test/`, `chore/`.
2. Make your change and add or update tests.
3. Run the checks locally (CI runs the same ones):
   ```bash
   ruff check .
   pytest
   ```
4. Commit using [Conventional Commits](https://www.conventionalcommits.org/): `feat: add PDF export`, `fix: handle empty upload`.
5. Open a PR against `main` and fill in the template. CI must pass before merging.

## Coding standards

- **Python 3.10+** and PEP 8. Ruff enforces the rules configured in `pyproject.toml` (max line length 120).
- **Where code goes.**
  - `blooms/`: logic (parsing, storage, selection, the model). It must **never import Streamlit**, so it stays testable.
  - `ui/`: Streamlit pages only. Pages call into `blooms/` and keep their own logic thin.
  - `scripts/`: command-line tools (training, evaluation).
  - `data/`: runtime data. `assets/`: images. `docs/`: documentation.
- **Paths come from `blooms/paths.py`.** Never use CWD-relative strings like `"dataset/"`.
- **Colours come from `.streamlit/config.toml`.** Don't hard-code colours in pages, or they'll break in Light or Dark mode. Use calm, non-neon tones.
- **Don't load the model at import time.** `blooms/classifier.py` loads it lazily on first use.
- **Use parameterized SQL** (`?` placeholders). Never build queries with f-strings.
- **Delete dead code; don't comment it out.** Git keeps the history.
- **Don't commit:** the model folder, `*.db`, `venv/`, secrets, or Office lock files (`~$*.docx`).

## Tests

- Tests live in `tests/` and use **pytest**.
- Tests must not need the BERT model, network access, or Microsoft Word.
- Pass `tmp_path` folders (or monkeypatch `blooms.paths`) for anything that writes files or databases, so tests never touch the real `data/`.
- UI changes: add or extend a test in `tests/test_ui_smoke.py`. It runs the real app headlessly with `streamlit.testing`.
- A bug fix should come with a test that fails without the fix.

## Dependencies

Dependabot opens weekly PRs for `pip` packages and GitHub Actions. Torch, transformers and the other ML packages are grouped into one PR. Before merging an ML-stack bump, check that the app still loads the model.

## Reporting issues

Use the issue templates (Bug report / Feature request). For bugs, include the exact error, your OS and Python version, and the steps to reproduce.
