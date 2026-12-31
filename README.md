# Kumark 3.6.1

AI marking for Kumon Math and Reading worksheets. Staff scan one mixed stack from several
students; Kumark marks every page, sorts the stack into each student's packages by
their workload, and prints the corrections back onto the paper, double-sided, in the
order it was scanned. Gemini reads every question, solves it, and awards **1, ½ or 0
marks** with a two-line explanation and a grade for every sheet.

Version 1 (scanner and printer, answer keys) is in the git history at commit
`52d00f3` on `main`.

Built by Harish Ramanathan and Ryan Yao (Erindale Secondary School).

## How it works

0. The first time you open Kumark, create an instructor account. Each instructor can
   have their own. Kumark keeps you signed in on that computer for 30 days.
1. **Students and workloads.** Add each student (name, subject and level) and set their
   **workload** in booklets. With one booklet, click between two sheets on the booklet bar
   to split or join there, or pick *Whole*, *Halves*, *Thirds*, *Quarters* or *Fifths*: a
   *Thirds* student's packages are always sheets 1-3, 4-7 and 8-10. With two to four
   booklets, each package is that many whole booklets.
2. **Names.** The student's name on the Name line is enough. An instructor can also write a
   name across the top of the first sheet of a pile. Any close form works: "Maya P.",
   "Maya Patel", "maya", "Patel, Maya", "M. Patel" or a small misspelling such as "Mya P.".
   Kumark weighs every name on the pile (the top margin and the Name line on each sheet)
   against the sheet numbers. If a name is missing on the first sheets, a name on a later
   sheet still counts.
3. **Scan stack.** Put the stack in the printer-scanner's feeder and press **Scan stack**
   (or **N**). Kumark scans everything in the feeder by itself. With a one-sided scanner it
   then says **Turn the stack over and put it back in the feeder**, and scans the other side
   as soon as the paper is back (press **Scan now** if your scanner can't tell). Up to 50
   sheets at a time.
4. **Kumark reads and sorts by itself.** One AI call per sheet (front and back together) marks
   the answers and reads the level, sheet number, side and any handwritten name. Kumark pairs the two passes, turns
   upright anything upside down, splits the stack into piles, matches each pile to a student
   and cuts it into packages by workload. A pile is filed only when the name and the sheet
   numbers agree; anything doubtful goes to the stack's **Sort out** list, usually one click.
   **While it reads, put the stack in the paper tray just as it came out of the scanner**
   (take the blank paper out first).
5. **Review stack.** When the stack is read (and its Sort out list is settled), press **Review
   stack**. Kumark shows one workbook at a time, each student's workbooks one after another:
   check the marks (one click, or 1 / H / 0), then press **Next workbook**, **Next student**, or
   on the last one **Finish stack**. The **Review** page in the sidebar keeps feeding workbooks
   from every stack, oldest stack first, and its number is how many are left.
6. **Print marking.** Once every workbook in the stack is reviewed, one button prints the marks straight onto
   the sheets in the tray, two-sided and at actual size. Each student's level and place
   move forward, and only ever forward. With **One side at a time** printing, Kumark prints
   with the stack in the tray side A up: the first run marks the B sides (the printer prints on
   the side facing down), then Kumark asks you to turn the printed pile over, side to side like a
   page, and put it back, and the second run marks the A sides. Set for the Brother MFC-L2740DW.

No scanner set up? **Scan stack** opens the upload window instead, and **Stacks > Upload
PDFs** always works: scan with the printer's own software and drop the PDFs in. Without a
printer chosen, Print marking gives you a print file to open and print.

Everything goes through this one flow, even a single student's worksheet: scan it as a
stack of one.

### Math and Reading

A child in both subjects has a profile for each: add them twice and pick **Math** or
**Reading** from the Subject list. Reading profiles have light red icons everywhere. Reading
uses its own levels: 7A to 2A, then AI, AII, BI, BII, CI, CII, DI, DII, EI, EII, FI, FII, GI,
GII, HI, HII, II, III, J, K and L (200 sheets each, in booklets of 10). Typed or read as
"A1" or "B 2", they are saved as AI and BII.

A stack can mix both subjects. Gemini tells from each page whether it is Math or Reading
(Reading-only levels such as AI settle it), and each pile is matched only to profiles of
its subject, so the same child's Math and Reading never get mixed up. Reading answers are
marked against the passage: other wording that means the same is right, one spelling
slip or a missing capital or end mark that the question practises is half right.

### Student summary

Each student's page opens with a summary for the instructor: how they are doing across
their workbooks, insights (accuracy and its trend, speed, the skills losing marks,
mistakes that repeat, questions left blank) and next steps, such as what to review,
repeat or assign. It is built from the marks, so it is always there; with a Gemini key,
Gemini writes it from the same facts and the latest booklet summaries, once each time new
workbooks come in. It is written about the student, never to them. The **Stacks** page lists every stack; its number is how many need you (to sort
out or to print). Each student's page keeps all their marked workbooks for looking back.

### Mix-ups Kumark handles

Names on a later sheet, shuffled piles, missing sheets, sheets turned over or upside
down, blank pages and notes, two students with the same short name, siblings on the
same sheets, repeats, a level finishing mid-pile (C 200 then D 1), one misread sheet
number, the same sheet scanned twice, sheets already marked before, and scanner passes
that don't match. Each one either fixes itself from the sheet numbers or lands on the
Sort out list.

**Sheet numbers.** Kumark keeps track of where each student is up to from the sheets it
scans (the screens show only the level; a new student's place is learnt from their first
stack). The exact next sheet fits
best, but students also jump ahead (sheets done or marked outside Kumark) or go back to
repeat, so anything up to 30 sheets (three booklets) either way still fits, less the further
it is. A pile with no name is filed only when one student is within that range; with two,
you choose, best fit first. A named pile is checked the same way: if a student with a
similar name fits the numbers clearly better, or the margin and the Name line disagree,
it goes to Sort out. The test suite sorts 2,000 random mixed stacks (skipped booklets,
long repeats, late and misread names, shuffles) and requires that no page is ever filed
under the wrong student.

### Scanner, printer and setup

**Settings > Scanner and printer** sets how the scanner's feeder handles the two sides of
each sheet, and printing (double-sided, or one side at a time):

- **One side · backs reversed**: the feeder scans one side; you turn the stack over and put
  it back, and the backs come through last sheet first (3, 2, 1). Most one-sided feeders,
  such as the Brother DCP-L2550DW, work this way.
- **One side · backs in order**: the same, but the backs come through first sheet first.
- **Both sides at once**: a two-sided feeder scans both sides in one pass.

Kumark also checks the order against the sheet numbers on the worksheets and goes with
them when they disagree; the setting decides when there are no numbers to go by. **Printer setup** is a
one-time test with three sheets of blank paper: print the test sheets, scan them the way
you scan worksheets, print the test marks, and say what landed where (sheet 2, side B stays empty on purpose: it shows
whether the printer skips blank pages). Kumark learns
whether this printer needs the sheets reversed, the faces swapped or a face turned, and
any small offset. The offset shows as **Mark shift** under Printer setup in Settings
(millimetres, right and down positive): fine-tune it there, or in setup's last step, which starts
from the current values. After the scan, setup shows the six scanned pages with what Kumark read
on each; if it couldn't read them, check the pages by eye and click **They match**. Turn off **Skip Blank Page** in the printer driver and the scanner's
skip-blank-pages option: a dropped blank page would shift every later sheet.

### Sheet grades

Each sheet is two pages (front **a** and back **b**). The front prints a grade box such
as `100% | ~90% | ~80% | ~70% | 69%~` with the allowed number of mistakes under each
grade (or `A ~90% | B ~70% | ...` on older sheets). Kumark reads that box, counts the
sheet's mistakes across both pages (any question that isn't fully correct), and gives
the sheet the matching grade, shown as **10, 9, 8, 7 or 6** (or the letter on older
A/B/C/D sheets), or as the printed **80%** where there's room. That grade is shown for the sheet
and circled in the grade box on the corrections PDF. If the box can't be read, Kumark
falls back to 100 / 90 / 80 / 70 / 69%~ by percentage and says so.

### The corrections file

It contains **only the marks**: no text, no questions, no score, at each page's own
size. For a stack it has two pages per physical sheet in stack order (blank pages
included, so the paper stays in step); a sheet that sat upside down in the stack gets
its marks upside down too.

- A page where every answer is right gets **one large tick** across the page.
- Otherwise each question gets a mark **right over its question number**: a **cross**
  for 0 and a **triangle** for half marks. A half mark is only for the right answer written
  slightly wrong (a spelling slip, a fraction not reduced, a missing unit); a wrong answer,
  such as 27 ÷ 8 = 3 R4, is always a cross.
- Correct questions get a **tick** over the number only if **Settings > Mark correct
  questions** is on. It is off by default.
- The sheet's grade is **circled** in the grade box on its front page.
- The worksheet screen shows exactly what will print.

Also included: student profiles, insights (AI grading accuracy, time saved, where marks
are lost) and CSV export.

## Set up on Windows

1. Install **Python 3.12** from python.org. On the first installer screen, tick
   **"Add python.exe to PATH"**.
2. Download this repo: **Code > Download ZIP** (pick the `v2` branch first), or use
   `git clone`. Unzip it to a simple folder such as `C:\Kumark`.
3. Double-click **`setup.bat`**. If Windows warns you, click **More info > Run anyway**.
4. Double-click **`run.bat`**. Kumark opens at http://127.0.0.1:8000. Keep the black
   window open while you use it.

## Connect the printer-scanner

1. Plug the printer-scanner into the main laptop with its USB cable, or connect it to the
   same Wi-Fi, and install its driver from the maker's website (Brother: "Full Driver &
   Software Package"). If **Windows Fax and Scan** can scan from its feeder, Kumark can too.
2. Run **`setup.bat`** again once, so Kumark gets its scanner and printer support.
3. In **Settings > Scanner and printer**, pick the **Scanner** and how its feeder handles the
   two sides, and the **Printer** (two-sided or one side at a time). If the printer shows
   under Printer but not under Scanner, only its printer driver is installed: install the
   maker's full driver package (for a Brother, the Full Driver & Software Package, with the
   USB cable plugged in).
4. Run **Printer setup** once so the marks line up.

Most printer-scanners work this way, because Kumark scans the way the Windows Scan app does
(falling back to WIA) and prints through Windows.

### Scanner help

**"Windows 11 has swapped this printer's scanner driver"**: on Windows 11 (24H2 and later),
a printer on a USB cable can get Windows' own eSCL scanner driver instead of the maker's.
Its name looks right ("Brother DCP-L2550DW series"), and the printer even feeds the paper,
but no app gets the pages back. Fix it once:

1. Install the maker's scanner driver with the USB cable plugged in. For the DCP-L2550DW,
   get the **Scanner Driver** (or the Full Driver & Software Package) from
   support.brother.com > DCP-L2550DW > Downloads > Windows 11.
2. Open **Device Manager** > **Imaging devices** (or **Software devices**). Right-click the
   entry Windows added (Device Manager > Properties > Driver shows **Microsoft** as the
   provider) and choose **Disable device**. Leave the maker's one on.
3. Unplug the USB cable for 10 seconds, plug it back in, and restart Kumark.
4. In **Settings > Scanner and printer**, pick the scanner again, then try **Printer setup**.

If it still won't scan, connect the printer to Wi-Fi instead and pick the **(Wi-Fi)** scanner.

**"Size Error 2-sided" on a Brother**: the paper in the tray, the printer's own paper setting and
the driver disagree, or the paper is too small to turn over. Kumark asks for the page's real size
(Letter, Legal, A4, A5, B5 or Executive), so set the printer to match: on its screen, **Settings >
General Setup > Tray Setting > Paper Size**, and on the laptop, the printer's **Printing
preferences > Paper Size**. Most Brother printers only print both sides of Letter, Legal or A4:
for smaller worksheets such as A5, set **Printer** to **One side at a time** in Settings and run
**Printer setup** again. In **Demo mode** there is also a **Demo scanner** and **Demo printer**, which scan a
generated test stack from your students and save what would be printed.

## Use it from other computers at the centre

Kumark runs on one main laptop, which keeps all the data. Other computers on the same
Wi-Fi can use it too:

1. On the main laptop, turn on **Settings > Other computers on this Wi-Fi**. The address
   to use appears next to the switch, such as `192.168.1.23:8000`. Click it to copy it.
2. On another computer, type that address into the browser and sign in.

Notes:
- The first time Kumark starts, Windows may ask whether Python can use the network.
  Tick **Private networks** and click **Allow**. The centre's Wi-Fi should be set to
  **Private** in Windows (Settings > Network > Wi-Fi > your network).
- The main laptop must be on, with Kumark running, for others to use it. While Kumark
  runs, the laptop and its screen stay on; normal power settings come back when you close
  it. Closing the lid still follows the laptop's lid setting, so keep it open or set
  **When I close the lid** to **Do nothing** in Windows power settings.
- Only computers on the same private network can connect, never the internet. New
  accounts can only be made on the main laptop; other computers can only sign in. After
  8 wrong passwords, a computer has to wait 10 minutes.
- Traffic on the Wi-Fi isn't encrypted, so use this only on the centre's own private
  network, not public Wi-Fi.
- If the router gives the laptop a new address, Settings always shows the current one.

## Connect Gemini (free tier)

Google requires Gemini API users to be **18 or older**, so an adult (a parent, teacher
adviser or the centre manager) should create the key with their Google account.

1. Sign in at **https://aistudio.google.com** and click **Get API key > Create API key**.
2. In Kumark, go to **Settings > AI**, paste the key and click **Save**. Kumark checks
   the connection straight away. Pick a **Model** from the ones your key can use, and press
   **Test** any time to check the connection.

Notes:
- The default model is **gemini-3.5-flash** (free tier). Kumark asks Google which models
  your key can use and switches automatically if a model is retired or not on your tier.
- **Accuracy first:** each page goes to Gemini on its own, read at the highest image detail.
  Every answer not marked right then gets a second, close-up look: its row is cut out of the
  scan and read again, so an answer written over the "=" sign, shifted out of its space or
  hard to read isn't marked wrong or blank by mistake. If the close look finds the right
  answer it wins; if the two looks disagree, the question goes to Review for staff.
- **Speed and cost:** that is about two requests per page and one request for all of a
  stack's booklet summaries, sent up to 8 at a time. If Google says to slow down, Kumark
  waits the time Google asks for and sends fewer at once, so nothing fails. The free tier's
  daily limits suit trying Kumark out; a centre should link billing to the key's Google
  Cloud project (a 20-sheet stack costs a few cents on Flash).
- **One key per centre.** Extra keys in the same project share its limits, and pooling keys
  from other people's projects to get around the limits breaks Google's API terms and can get
  a key blocked.
- On the free tier, Google may use what you send to improve its products. Kumark sends
  only page images, but they include the student's handwriting and possibly their name.
  Get the centre manager's OK. Linking a billing account makes it a paid service, which
  Google says is not used that way.
- If you hit a free-tier rate limit, Kumark waits and retries. If grading still stops,
  press **Retry** on the worksheet.
- The key is stored only in the `.env` file on this computer and is never committed.

## Try it without a key

Turn on **Settings > Demo mode**, add a few students, then open **Settings > Test stack**.
Pick how many students and sheets, and how scrambled the stack should be (*Neat*, *Some*,
*Messy* or *Chaos*). **Fine-tune** sets the chance of each mix-up: shuffled piles, sheets
turned over or upside down, blank pages, missing sheets, a sheet done twice, no name, the name on the
second sheet, names written other ways or misspelt, and the student's own name on later
sheets. **Make stack** runs it through the same steps as paper: scanning, turning over,
reading and sorting. **Download PDFs** gives you the
scanner files and an answer key, to scan through a real setup or upload later.

Every page is generated fresh: laid out like a Kumon worksheet (level and sheet number in
a box, name, date, start and finish times and the grade box on the front) with pencil
answers and questions that fit the level and sheet, from number sequences at 7A-4A through
addition, subtraction, multiplication, division, fractions, decimals, integers, equations,
factorising and differentiation. Each pile starts after the student's last scanned sheet,
so a test stack never repeats earlier sheets. The questions are generated, not Kumon
material, and no Kumon logo is printed. In demo mode the printer setup can use simulated
scans. Demo mode can't grade real worksheets.

## Sample data

For trying Kumark out or taking photos, close Kumark and double-click **`sample-data.bat`**.
It saves a copy of the database in `data\backups`, removes every student, stack and
worksheet (your account and settings stay), and adds 30 sample students (18 Math, 12
Reading) with eight weeks of marked, printed stacks, so every page has something on it. The
newest stack is left waiting for review. It runs in demo mode: nothing goes to Gemini or the
printer. To undo it, copy the backup over `data\kumark.db` with Kumark closed.

## Tips for good results

- Scan flat and upright, at 150 to 200 dpi. Take staples out and keep each student's
  pile together. The student's name on the Name line is enough; a name an instructor writes
  in dark pen across the top margin works too and is read most surely.
- Give students who share a short name (two "Maya P.") a longer name to write, such as
  "Maya Pa.". The student form warns you when names clash.
- Use **Centre marking rules** in Settings for house rules, such as
  "Fractions must be simplified" or "Accept 4r2 for 4 R2".
- Keep checking before you print: **AI grading accuracy** (how often your final mark matches the AI's)
  is your evidence for the 95% objective.
- Marks print in red on a colour printer, like an instructor's pen. On a black-and-white
  printer they print solid black instead of pale grey.

## Running the tests

Double-click `test.bat`, or run `.venv\Scripts\python -m pytest -q tests`. The tests read
and sort sample stacks end to end in both scanner modes (with names, shuffles, turned and
upside-down sheets, blank pages and mismatched passes), check every mix-up in the plan,
sort 2,000 random stacks (names written many ways, skipped booklets, repeats) without a single misfiled page,
make test stacks at every scramble level, check that each print page
carries its own face's marks at the right spot, run the printer setup, grade
sample PDFs end to end, call every API endpoint with good and bad input (signed in and
signed out), check the marking rules and that the corrections PDF matches the original
page sizes with nothing but marks on it, student progress, accounts and sessions, the
time maths, upgrading an older database, and the Gemini requests with a fake network.

## Project layout

```
station/
  server.py        web server + JSON API on port 8000 (Python standard library)
  awake.py         keeps the laptop and screen on while Kumark runs
  devices.py       the scanner (Windows Scan route, then WIA) and printer, plus demo ones
  winscan.ps1      scans through the Windows Scan service (run by devices.py)
  scanflow.py      Scan stack: both passes, then reading starts by itself
  auth.py          instructor accounts, hashed passwords, 30-day sign-in
  ai.py            Gemini grading and summaries, plus the demo grader
  submissions.py   worksheets and packages: grading -> review -> print marking, and the job queue
  stacks.py        stacks: upload, reading, pass pairing, packages, Sort out, printing
  sorting.py       sorting rules: runs, name matching, sheet numbers (no database, fully tested)
  workloads.py     workloads and where each package starts and ends
  levels.py        Kumon Math and Reading levels and sheet positions
  overview.py      each student's overall summary: insights and next steps
  setup.py         printer and scanner setup test (test sheets with readable codes)
  corrections.py   the print-on-top marks, print planning, double-sided files
  grades.py        sheet grades from the printed grade box
  pdfio.py         PDF pages -> images (pypdfium2)
  students.py      students (a profile per subject) and progress
  insights.py      overview and insights numbers
  samples.py       sample worksheets and stacks for demos and tests
  sample_data.py   sample-data.bat: 30 sample students with eight weeks of history
  config.py, db.py settings (data/settings.json), .env, SQLite (data/kumark.db)
web/               the app (HTML/CSS/JS, no build step)
tests/             pytest suite
data/              created at runtime, git-ignored
```
