# Kumark 2.2

AI grading for Kumon math worksheets. Upload a student's completed worksheets as a
PDF, and Gemini reads every question, solves it, and awards **1, ½ or 0 marks** with a
two-line explanation and a grade for every sheet. You check anything the AI was unsure
about, approve the marking, and print the **corrections PDF** straight onto the student's own worksheets.

This is the **PDF upload edition**. The next version adds scanning and printing on the
Brother DCP-L2550DW. Version 1 (scanner and printer, answer keys) is in the git
history at commit `52d00f3` on `main`.

Built by Harish Ramanathan and Ryan Yao (Erindale Secondary School).

## How it works

0. The first time you open Kumark, create an instructor account. Each instructor can
   have their own. Kumark keeps you signed in on that computer for 30 days.
1. Click **New worksheet** (or press **N**), pick the student, and drop in the PDF.
2. Kumark reads everything else from the pages: the **level**, **sheet numbers**, and
   the student's **start and finish times** (or a written total), so it knows how many
   minutes each worksheet took.
3. Gemini grades every question: it reads the student's answer, works out the correct
   answer itself, and gives **1, ½ or 0** with a short correction.
4. If something can't be read (for example no time was written), the worksheet asks
   you for just that field.
5. Check anything flagged, change marks with one click (or 1 / H / 0). Every wrong or
   half-right question opens to a two-line explanation, and the worksheet has a 3 to 4
   sentence summary of the whole booklet. Then **Approve marking**.
6. As soon as a worksheet is marked, the student's **level and next sheet** move to just
   past it (sheet 200 rolls over to the next level). Students never move backwards, and
   you can change it on their profile if you mark something by hand.

### Sheet grades

Each sheet is two pages (front **a** and back **b**). The front prints a grade box such
as `100% | ~90% | ~80% | ~70% | 69%~` with the allowed number of mistakes under each
grade (or `A ~90% | B ~70% | ...` on older sheets). Kumark reads that box, counts the
sheet's mistakes across both pages (any question that isn't fully correct), and gives
the sheet the matching grade, shown as **10, 9, 8, 7 or 6** (or the letter on older
A/B/C/D sheets), or as the printed **80%** where there's room. That grade is shown for the sheet
and circled in the grade box on the corrections PDF. If the box can't be read, Kumark
falls back to 100 / 90 / 80 / 70 / 69%~ by percentage and says so.

### The corrections PDF

It has exactly the same pages, at exactly the same size, as the PDF you uploaded, and
contains **only the marks**: no text, no questions, no score. Put the student's own
worksheets back in the printer and print it on top.

- A page where every answer is right gets **one large tick** across the page.
- Otherwise each question gets a mark **right over its question number**: a **cross**
  for 0 and a **triangle** for half marks.
- Correct questions get a **tick** over the number only if **Settings > Mark correct
  questions** is on. It is off by default.
- The sheet's grade is **circled** in the grade box on its front page.
- The worksheet screen shows exactly what will print.

Also included: student profiles, a review queue, insights (AI grading accuracy, time
saved, where marks are lost) and CSV export.

## Two looks

Kumark has two looks that share every feature: **Hanko Sun** (the default) and **Business**, a light-blue look in the style of ERP and cloud-console software, with a top bar, breadcrumbs, a command bar on each page and data-grid lists. Switch in **Settings > Appearance**. The choice is saved per computer.

## Set up on Windows

1. Install **Python 3.12** from python.org. On the first installer screen, tick
   **"Add python.exe to PATH"**.
2. Download this repo: **Code > Download ZIP** (pick the `v2` branch first), or use
   `git clone`. Unzip it to a simple folder such as `C:\Kumark`.
3. Double-click **`setup.bat`**. If Windows warns you, click **More info > Run anyway**.
4. Double-click **`run.bat`**. Kumark opens at http://127.0.0.1:8000. Keep the black
   window open while you use it.

## Connect Gemini (free tier)

Google requires Gemini API users to be **18 or older**, so an adult (a parent, teacher
adviser or the centre manager) should create the key with their Google account.

1. Sign in at **https://aistudio.google.com** and click **Get API key > Create API key**.
2. In Kumark, go to **Settings > Gemini AI**, paste the key and click **Save**.
3. Click **Test**.

Notes:
- The default model is **gemini-3.5-flash** (free tier). Kumark asks Google which models
  your key can use and switches automatically if a model is retired or not on your tier.
  You can pick a model in Settings.
- On the free tier, Google may use what you send to improve its products. Kumark sends
  only page images, but they include the student's handwriting and possibly their name.
  Get the centre manager's OK. Linking a billing account makes it a paid service, which
  Google says is not used that way.
- If you hit a free-tier rate limit, Kumark waits and retries. If grading still stops,
  press **Retry** on the worksheet.
- The key is stored only in the `.env` file on this computer and is never committed.

## Try it without a key

Turn on **Settings > Demo mode**, then grade a sample PDF from
http://127.0.0.1:8000/api/sample.pdf (Kumark's own division sheets, not Kumon
material). Demo mode can't grade real worksheets.

## Tips for good results

- Scan or photograph pages flat, upright and well lit. One PDF per student per session.
- Use **Centre marking rules** in Settings for house rules, such as
  "Fractions must be simplified" or "Accept 4r2 for 4 R2".
- Keep approving: **AI grading accuracy** (how often your final mark matches the AI's)
  is your evidence for the 95% objective.
- The Brother DCP-L2550DW prints in black, so the red marks print black. That's fine:
  the marks are thick enough to read either way.

## Running the tests

Double-click `test.bat`, or run `.venv\Scripts\python -m pytest -q tests`. The tests grade
sample PDFs end to end, call every API endpoint with good and bad input (signed in and
signed out), check the marking rules and that the corrections PDF matches the original
page sizes with nothing but marks on it, student progress, accounts and sessions, the
time maths, upgrading an older database, and the Gemini requests with a fake network.

## Project layout

```
station/
  server.py        web server + JSON API on 127.0.0.1:8000 (Python standard library)
  auth.py          instructor accounts, hashed passwords, 30-day sign-in
  ai.py            Gemini grading and summaries, plus the demo grader
  submissions.py   upload -> grading -> review -> approve
  corrections.py   the print-on-top corrections PDF and its marking rules
  grades.py        sheet grades from the printed grade box
  pdfio.py         PDF pages -> images (pypdfium2)
  students.py      students and progress
  insights.py      overview and insights numbers
  samples.py       sample worksheet PDFs for demos and tests
  config.py, db.py settings (data/settings.json), .env, SQLite (data/kumark.db)
web/               the app (HTML/CSS/JS, no build step)
tests/             pytest suite
data/              created at runtime, git-ignored
```
