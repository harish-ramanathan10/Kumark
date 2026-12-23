# Kumark 2

AI grading for Kumon math worksheets. Upload a student's completed worksheets as a
PDF, and Gemini reads every question, solves it, and awards **1, ½ or 0 marks** with a
short correction. You check anything the AI was unsure about, approve, and download a
**corrections PDF** for the student.

This is the **PDF upload edition**. The next version adds scanning and printing on the
Brother DCP-L2550DW. Version 1 (scanner and printer, answer keys) is in the git
history at commit `52d00f3` on `main`.

Built by Harish Ramanathan and Ryan Yao (Erindale Secondary School).

## What it does

- **Grade:** pick a student, enter the level and sheet numbers (optional), and drop in a PDF.
- **AI grading:** each page goes to Gemini, which finds every question, reads the student's
  answer, works out the correct answer itself, and gives 1 (correct), ½ (right idea, small
  slip or incomplete) or 0. Each mark comes with a confidence score, a skill tag and the
  position of the answer on the page. There are no answer keys or templates to set up.
- **Workspace:** see each page with the marks drawn on it, change any mark with one
  click (or the 1 / H / 0 keys), edit feedback, then approve.
- **Review queue:** answers below your confidence threshold, across all worksheets,
  in one place.
- **Corrections PDF:** the score, an AI-written summary (strengths, what to practise,
  next steps), every question to fix with the correct answer and a worked solution,
  and each page with its marks drawn on it.
- **Students:** profiles with score trends, skill breakdowns and recent mistakes.
- **Insights:** AI agreement (how often tutors keep the AI's mark), time saved against
  your time study, score distribution, averages by level, the skills losing the most
  marks, and CSV export.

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
2. In Kumark, go to **Settings > AI grading**, paste the key and click **Save**.
3. Click **Test connection**.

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

In **Settings > AI grading**, choose **Demo**. Then on **Grade**, click **Use a sample
worksheet**. Kumark makes a sample PDF of its own division sheets (not Kumon
material), and the demo grader marks it. Demo mode can't grade real worksheets.

## Tips for good results

- Scan or photograph pages flat, upright and well lit. One PDF per student per session.
- Enter the level and sheet numbers: they help the AI read the sheets.
- Use **Centre marking rules** in Settings for house rules, such as
  "Fractions must be simplified" or "Accept 4r2 for 4 R2".
- Keep approving: the **AI agreement** number on Insights is your accuracy evidence for
  the 95% objective.

## Running the tests

Double-click `test.bat`, or run `.venv\Scripts\python -m pytest -q tests`. The tests grade
sample PDFs end to end with the demo AI, check the corrections PDF, and check the Gemini
requests and error handling with a fake network.

## Project layout

```
station/
  server.py        web server + JSON API on 127.0.0.1:8000 (Python standard library)
  ai.py            Gemini grading and summaries, plus the demo grader
  submissions.py   upload -> grading -> review -> approve
  corrections.py   the corrections PDF
  pdfio.py         PDF pages -> images (pypdfium2)
  students.py      students and progress
  insights.py      overview and insights numbers
  samples.py       sample worksheet PDFs for demos and tests
  config.py, db.py settings (data/settings.json), .env, SQLite (data/kumark.db)
web/               the app (HTML/CSS/JS, no build step)
tests/             pytest suite
data/              created at runtime, git-ignored
```
