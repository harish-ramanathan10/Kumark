# Kumark

AI-assisted marking for Kumon math worksheets. A Windows laptop connected to a
**Brother DCP-L2550DW** by USB scans a student's stack through the document
feeder, reads each handwritten answer with AI, checks it against the answer
key, and prints check marks and the score back onto the same sheets.

Built by Harish Ramanathan and Ryan Yao (Erindale Secondary School).

## How it works

1. **Scan.** The tutor picks a student and the sheets they handed in. Kumark scans
   the fronts, then the backs (the feeder only scans one side at a time).
2. **Identify and align.** Each scan is matched to its blank template and lined up
   with it, so Kumark knows where every answer box is on that sheet.
3. **Read.** Each answer box is cut out and sent to Gemini, which *only transcribes*
   what the student wrote. No names or full pages are sent.
4. **Check.** Plain code compares the reading to the answer key. Unsure answers
   (low confidence, smudges, blank boxes with ink in them) go to a tutor.
5. **Print.** Kumark builds a PDF with only the marks, placed where each answer sat
   on that physical sheet, and prints it at 100% scale onto the original stack.

## Quick start (no printer needed)

1. Install **Python 3.12** from python.org (tick "Add python.exe to PATH").
2. Download this repo (Code > Download ZIP, or `git clone`), then double-click **`setup.bat`**.
3. Double-click **`run.bat`**. Your browser opens Kumark at http://127.0.0.1:8000.
4. On the Home screen, click **Install sample sheets**. Then click **New grading batch**,
   pick Maya P. and run the whole flow. Devices and AI are simulated out of the box.

## Setting up the real printer (Windows)

1. **Brother driver:** install the *Full Driver & Software Package* for the
   DCP-L2550DW from support.brother.com. Plug in the USB cable (2 m or shorter) and
   print a Windows test page.
2. **NAPS2** (scanning): install from https://www.naps2.com. Kumark calls
   `C:\Program Files\NAPS2\NAPS2.Console.exe`.
3. **SumatraPDF** (printing at exact size): install from https://www.sumatrapdfreader.org.
   Kumark calls `C:\Program Files\SumatraPDF\SumatraPDF.exe`.
4. In Kumark, open **Devices & settings**:
   - Device mode: **Real printer by USB**.
   - Click **Find printers** and copy the exact Brother printer name.
   - Click **List scanners**; put part of the Brother name in "Scanner name".
     Try the WIA driver first, and TWAIN if WIA doesn't feed pages.
   - **Save settings.**
5. **Calibrate** (Devices > Print alignment): print the calibration sheet, then scan
   side a and side b. Repeat whenever marks look off.
6. **Paper-handling test** (once): mark a sheet's corner with a pen, run a 2-sheet batch,
   and check which way up the stack must go in the tray and whether page order needs
   reversing. Set "Duplex flip edge" and "Page order for the tray" to match.

## Gemini API key (free tier)

Gemini's free tier is enough for testing and a small pilot.

**Important: Google requires API users to be 18 or older.** The key must be created
with an adult's Google account, for example a parent, the teacher adviser, or the
centre manager. School Google accounts often block AI Studio.

1. The adult signs in at **https://aistudio.google.com**.
2. Click **Get API key**, then **Create API key** (this also creates a Google Cloud project).
3. Copy the key. In Kumark, open **Devices & settings > AI grading**, paste the key,
   set AI provider to **Gemini**, and click **Save settings**.
4. Click **Test Gemini connection**. You should see it read "42".

Notes:
- The default model is `gemini-2.5-flash` (free tier). You can change the model name
  on the same screen.
- **Free-tier data may be used by Google to improve its products.** Kumark only sends
  answer-box crops (no names), but tell the centre manager and get their OK. Adding a
  billing account to the Google Cloud project makes it a paid service, where Google
  says prompts are not used for that. The cost per sheet is small, but set a budget alert.
- Free-tier rate limits are per project. If you hit one, Kumark waits and retries.
  You can see your limits at https://aistudio.google.com/rate-limit.
- The key is stored only in the `.env` file on the laptop and is never committed to git.

## Adding real worksheets

Each sheet side (for example `C-131-a`) needs a **template** and an **answer key**:

1. **Worksheets > Scan blank sheets**: load unfilled sheets in order (same side up),
   then enter the level, the first sheet number and the side. You can also upload a
   300 dpi image of one sheet.
2. Open a template and **drag a box over each answer space**, in question order.
   **Place score** sets where the score is printed. Sheets in a level usually share
   a layout: use **Copy boxes from…** to reuse boxes.
3. Type the answer key, or use **Import answer keys** with a CSV:
   ```csv
   sheet_id,q1,q2,q3,q4,q5,q6,q7,q8,q9,q10
   C-131-a,9,4,7,6,8,3,5,9,2,7
   ```
4. Ask a second person to check each key and put their name in "Checked by".

Get Richa's permission before digitising Kumon answer keys. Keep this repo
**private** once it holds real keys or pilot data (the `data/` folder is git-ignored).

## Measuring the project objectives

- **Accuracy:** the Insights screen shows tutor agreement on reviewed answers. For the
  95% claim, also audit a sample of auto-graded sheets by hand. The build plan describes
  the gold test set method.
- **Time saved:** enter the manual minutes per sheet side from the time study on the
  Insights screen. Kumark measures its own time per batch.
- **Adoption:** run one station per centre.

## Running the tests

Double-click `test.bat` (or run `.venv\Scripts\python -m pytest -q tests`). The tests run
whole batches in simulated mode. They check that every page is identified even when
the backs come out in reverse order, and that verdicts match the key. Two tests also
check mark placement and calibration; they need `pdftoppm` (poppler) and are skipped
on Windows if it isn't installed.

## Project layout

```
station/            Python station (runs on the laptop)
  server.py         web server + JSON API on 127.0.0.1:8000 (Python standard library)
  devices.py        NAPS2 scanning, SumatraPDF printing, simulated devices
  pipeline.py       identify, align, extract handwriting, crop answer boxes
  grading.py        Gemini reading, answer normalising and comparison, review routing
  overlay.py        builds the marks PDF and on-screen previews
  calibration.py    calibration sheet, dot detection, print/scan mapping
  batches.py        the batch state machine and KPIs
  templates.py      blank templates, answer regions, answer keys
  students.py       student records
  samples.py        synthetic sample sheets (not Kumon material) for demos and tests
  config.py         settings (data/settings.json) and .env loading
  db.py             SQLite storage (data/kumark.db)
web/                the web app (plain HTML/CSS/JS, no build step)
tests/              pytest suite
data/               created at runtime: scans, crops, prints, templates (git-ignored)
```

## Not built yet

- Tutor PIN login (the station only listens on this laptop, 127.0.0.1)
- Cloud sync between centres (each centre's station stores its own data for now)
- Reading worksheets (free-text answers)
- Installer `.exe` (use setup.bat / run.bat for now)
