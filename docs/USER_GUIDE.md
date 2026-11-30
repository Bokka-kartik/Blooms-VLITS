# Blooms-VLITS User Guide

This guide is for people who use the app: **admins**, who build question banks, and **faculty and students**, who classify questions and generate papers. To install the app, see the [README](../README.md#getting-started).

> **Tip:** The app has a built-in walkthrough. Press **Take the tour** on the sign-in page or in the sidebar.

- [1. Signing in](#1-signing-in)
- [2. Getting around](#2-getting-around)
- [3. Generating a paper](#3-generating-a-paper)
- [4. Classifying a question](#4-classifying-a-question)
- [5. Managing question banks (admins)](#5-managing-question-banks-admins)
- [6. File formats](#6-file-formats)
- [7. Where data is stored](#7-where-data-is-stored)
- [8. Troubleshooting](#8-troubleshooting)

---

## 1. Signing in

| Tab | What to do |
|-----|-----------|
| **Sign in** | Enter your username and password, then press **Sign in** (or Enter). |
| **Create account** | Choose a username and a password (at least 6 characters), confirm the password, and choose **Faculty / student** or **Admin**. You're signed in straight away. |

Passwords are stored as bcrypt hashes, never as plain text. There's no password reset; if you forget yours, create a new account.

> Anyone can create an admin account from the sign-in page. On a shared deployment, keep that in mind.

## 2. Getting around

- **Sidebar.** Admins see two sections: **Question banks** (Question banks, Upload questions, Add a question, Upload history) and **Papers** (Generate paper, Classify a question, My papers). Faculty and students see **Papers** only.
- **Take the tour.** Reopen the walkthrough at any time.
- **Light or dark.** Open the **⋮ menu** at the top right and choose *Light*, *Dark* or *System* (follows your computer). Your choice is remembered in that browser.
- **Sign out.** At the bottom of the sidebar.

## 3. Generating a paper

**Generate paper** has three panels.

1. **Paper details.** Choose a question bank, the number of questions (1–50) and the total marks. Below the fields you'll see how many marks each question carries. If the total doesn't divide evenly, a warning shows what the paper will actually add up to.
2. **Bloom's mix (%).** Start from a preset, or type your own percentages for the six levels. Hover the **?** next to a level to see what it tests. The total must be exactly **100%**.
   - *Balanced*: 20 / 20 / 20 / 15 / 15 / 10
   - *Foundational*: 30 / 30 / 20 / 10 / 5 / 5
   - *Higher-order*: 10 / 10 / 20 / 20 / 20 / 20
3. **Plan.** For each level: how many questions the bank has, how many the paper needs, and whether there are enough. **Generate paper** is enabled only when the mix adds up to 100% and every level has enough questions.

After you generate, the paper appears below with a preview and a **Download .docx** button. Questions are drawn at random, so generating again gives a different paper. Every paper is also saved under **My papers**.

## 4. Classifying a question

In **Classify a question**, type or paste a question and press **Classify**. The result card shows the Bloom level and what that level tests. To keep the question, open **Add this question to a question bank**, choose the bank and a difficulty, and press **Add question**.

The first classification after the app starts takes a few seconds while the model loads.

## 5. Managing question banks (admins)

### Upload questions
1. In **Question bank**, choose an existing bank or type a new subject name, such as `Physics` or `ML (R20)`. Letters, numbers, spaces and `. & ( ) + -` are allowed.
2. Choose a `.docx` or `.pdf` file (up to 20 MB). See [File formats](#6-file-formats).
3. The app lists every question it found. **Untick** anything that isn't a question, such as unit titles or instructions.
4. Press **Classify and add N questions**. A progress bar shows the classification, and the questions are then appended to the bank.

### Add a question
Choose a bank, type the question, pick a difficulty and press **Classify and save**.

### Question banks
- The cards at the top show how many banks there are, the total number of questions, and your upload count.
- **Bloom coverage** shows how many questions each level has, and its share of the bank. Low counts tell you which levels need more questions.
- The **Questions** table can be searched and sorted. To delete questions, tick their rows, press **Delete N selected**, and confirm. Deleting can't be undone, so use **Download CSV** first if you want a backup.

### Upload history
Lists your uploads with the question count and date, and lets you download each original file again.

## 6. File formats

### Word / PDF question bank
- **One question per line** (paragraph). Empty lines are skipped.
- Leading numbering is removed: `1.`, `2)`, `Q3.`, `Question 4:`.
- A difficulty at the **end** of a line is detected: `Easy`, `(Medium)`, `[Hard]`. Without one, it's stored as `Unknown`.

```text
1. Define Ohm's law. (Easy)
2. Explain the working of a transformer. [Medium]
Q3. Design a circuit that converts AC to DC. Hard
```

In a PDF, each printed line counts as a separate line, so a question that wraps onto two lines becomes two entries. Untick the extra piece in the review step, or use `.docx` for long questions.

### Bank CSV (`data/datasets/<Subject>.csv`)

| Column | Required | Values |
|--------|----------|--------|
| `question` | yes | Question text |
| `bloom_taxonomy_level` | yes | Remember, Understand, Apply, Analyze, Evaluate, Create. Variants such as `Remembering` are accepted. |
| `difficulty` | no | Easy, Medium, Hard, Unknown |

You can also drop a CSV into `data/datasets/` by hand; it shows up as a bank right away. The bundled bank is called **total** (about 700 engineering questions).

## 7. Where data is stored

| What | Location |
|------|----------|
| Accounts, upload and paper history | `data/app.db` (SQLite, created on first run) |
| Question banks | `data/datasets/<Subject>.csv` |
| Uploaded files | `data/uploads/` |
| Generated papers | `data/papers/<Subject>_<date>_<time>.docx` |
| Trained model | `fine_tuned_bert_bloom_taxonomy/` (download separately) |

To back up everything, copy the `data/` folder.

## 8. Troubleshooting

| Symptom | Fix |
|---------|-----|
| "Classification needs the trained model" notice | Download the model (see README → Model setup), put the folder in the project root and restart the app. |
| **Generate paper** button is greyed out | The mix doesn't add up to 100%, or the plan shows ✗ *Short* for a level. Adjust the percentages or the number of questions. |
| A level is always *Short* | The bank has few questions at that level. Check **Bloom coverage** and upload more questions for it. |
| Upload finds headings as questions | Untick them in the review table before adding. |
| "That username and password don't match" | Usernames are case-sensitive. Check Caps Lock. |
| `ModuleNotFoundError` on start | Activate your virtual environment and run `pip install -r requirements.txt` again. |
