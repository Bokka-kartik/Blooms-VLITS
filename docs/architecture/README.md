# From Bloom percentages to a Word document

[Open the simulation](walkthrough.html) · [View the diagram](overview.svg)

On GitHub, select **Download raw file** on the HTML file, then open it in your browser. From a checkout, open `docs/architecture/walkthrough.html`. Choose an outcome and press **Play** to follow the active transfer. **Pause** holds its position, **Step** advances once and **Reset** returns to the start. Select any component for its role and source, or expand the step list to jump to a handoff. The arrow and sender/recipient text remain visible with reduced motion. The offline simulation uses example counts.

Source snapshot for `main` at [`00b7755b9b2d65b3704c9a2fa4ec867ed64f7c18`](https://github.com/Bokka-kartik/Blooms-VLITS/tree/00b7755b9b2d65b3704c9a2fa4ec867ed64f7c18). The links below follow this checkout.

## Where the work happens

- [Streamlit navigation](../../main.py) gives signed-in users the Papers pages. [Generate paper](../../ui/user.py) gathers the choices, shows the plan and decides when the button is available.
- [Bank access](../../blooms/datasets.py) loads a CSV per subject. The page counts existing labels and the [paper generator](../../blooms/paper.py) uses those labels to select questions. The [classifier](../../blooms/classifier.py) is separate. A labeled bank is enough to generate a paper.
- [Storage paths](../../blooms/paths.py) put documents under `data/papers/`. [Paper history](../../blooms/db.py#L89-L102) stores the user, subject and file path in SQLite. If the document disappears, **My papers** can still list the entry and show “File no longer on disk”.

## Try the same paper three ways

**Generate.** Choose seven questions for 70 marks. A 50% Remember, 30% Apply and 20% Create mix gives fractional counts of 3.5, 2.1 and 1.4. [The allocation function](../../blooms/paper.py#L14-L22) rounds down and gives the last place to Remember. The [rounding test](../../tests/test_generate_paper.py) checks the resulting 4, 2, 1 split. With enough rows, the generator reloads the bank, samples by level, shuffles the selection and saves the DOCX. The [page](../../ui/user.py) records the path and reads the file for preview and download. The [UI test](../../tests/test_ui_smoke.py#L72-L81) checks the saved path and history entry.

**Short bank.** With just one Apply question, the plan falls one short. The [page’s coverage check](../../ui/user.py) disables generation. The generator also checks its own sample size before saving. [The shortage test](../../tests/test_generate_paper.py) exercises that second check directly.

**Wrong total.** Lower Create to 10% and the sum drops to 90%. [The page](../../ui/user.py) still calculates a plan but requires exactly 100% before enabling generation. The [UI test for an invalid total](../../tests/test_ui_smoke.py#L84-L87) changes Remember instead and checks the same rule.

See [Generating a paper](../USER_GUIDE.md#3-generating-a-paper) for the controls in the live app.
