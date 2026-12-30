"""Fill Kumark with sample students and history, for trying it out and for photos.

Run sample-data.bat (or: python -m station.sample_data) with Kumark closed. It
1. copies the database to data/backups first,
2. removes every student, stack and worksheet (accounts and settings stay),
3. adds 30 sample students (18 Math, 12 Reading), and
4. runs eight weeks of class-day stacks through Kumark's own reading, sorting,
   marking and printing, in demo mode and on the demo printer, then dates each
   one back to its class day. The newest stack is left waiting for review.

Nothing is sent to Gemini or to the printer.
"""
from __future__ import annotations

import os

os.environ.setdefault("KUMARK_DEMO_DELAY", "0")

import json
import random
import shutil
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from http.cookiejar import Cookie, CookieJar
from http.server import ThreadingHTTPServer

from . import auth, config, db, samples, server, submissions

MATH = [  # name, level, next sheet, workload (sheets a class day), how they do (0 strong .. 2 needs help)
    ("Aarav Mehta", "D", 61, "3", 0), ("Sofia Rossi", "C", 141, "3", 1), ("Ethan Chen", "F", 21, "2", 0),
    ("Maya Thompson", "B", 101, "3", 1), ("Noah Williams", "E", 81, "2", 2), ("Zara Ahmed", "G", 41, "2", 0),
    ("Lucas Martin", "A", 121, "4", 1), ("Ava Patel", "2A", 61, "4", 0), ("Oliver Kim", "H", 11, "2", 1),
    ("Isabella Garcia", "C", 41, "3", 2), ("Liam O'Brien", "D", 151, "3", 1), ("Chloe Nguyen", "3A", 141, "4", 0),
    ("Arjun Sharma", "I", 61, "2", 0), ("Emma Wilson", "B", 21, "3", 2), ("Daniel Park", "E", 161, "2", 1),
    ("Priya Singh", "F", 121, "2", 1), ("Mateo Lopez", "A", 41, "4", 2), ("Hannah Lee", "G", 141, "2", 0),
]
READING = [
    ("Leah Cohen", "BI", 41, "3", 0), ("Ryan Dsouza", "AII", 101, "3", 1), ("Grace Okafor", "CI", 61, "2", 0),
    ("Jacob Brown", "2A", 121, "4", 1), ("Mila Novak", "DI", 21, "2", 1), ("Samuel Ali", "AI", 141, "3", 2),
    ("Nora Haddad", "CII", 101, "2", 0), ("Owen Fraser", "BII", 61, "3", 2), ("Ivy Tan", "EI", 41, "2", 1),
    ("Elijah Moore", "3A", 161, "4", 1), ("Amara Diallo", "DII", 81, "2", 0), ("Theo Laurent", "FI", 21, "2", 1),
]
WEEKS = 8
CLASS_DAYS = (0, 3)  # Monday and Thursday
PER_STACK = (12, 15)


def _port_busy(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _client(port: int, token: str):
    jar = CookieJar()
    jar.set_cookie(Cookie(0, auth.COOKIE, token, None, False, "127.0.0.1", False, False, "/", True, False,
                          None, False, None, None, {}))
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    base = f"http://127.0.0.1:{port}"

    def call(path, body=None, raw=None, ctype="application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(base + path, data=data, method="POST" if data is not None else "GET",
                                     headers={"Content-Type": ctype} if data is not None else {})
        try:
            with opener.open(req, timeout=300) as r:
                payload = r.read()
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{path}: {e.code} {e.read()[:300]!r}") from None
        return json.loads(payload) if payload[:1] in (b"{", b"[") else payload
    return call


def _wait(call, sid: int, timeout: float = 900) -> dict:
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = call(f"/api/stacks/{sid}")
        if (s.get("scan") or {}).get("step") == "error":
            raise RuntimeError(f"stack {sid}: {s['scan']}")
        if not s.get("scan") and s["status"] not in ("uploading", "reading", "sorting") \
                and not submissions.busy_job("stack", sid) and not submissions.busy_job("summaries", sid):
            return s
        time.sleep(0.3)
    raise RuntimeError(f"stack {sid} took too long")


def _max_ids() -> dict:
    return {t: (db.one(f"SELECT COALESCE(MAX(id), 0) AS m FROM {t}") or {"m": 0})["m"]
            for t in ("stack", "submission", "page", "question", "event", "stack_run")}


def _date_back(before: dict, delta: float) -> None:
    """Move every timestamp of the rows made since `before` by `delta` seconds."""
    for table, last in before.items():
        cols = [r["name"] for r in db.q(f"PRAGMA table_info({table})") if r["name"].endswith("_at") or r["name"] == "at"]
        for c in cols:
            db.run(f"UPDATE {table} SET {c}={c}+? WHERE id>? AND {c} IS NOT NULL AND {c}>1000000000", (delta, last))


def _class_days(now: datetime) -> list[datetime]:
    days = []
    start = (now - timedelta(weeks=WEEKS)).replace(hour=16, minute=10, second=0, microsecond=0)
    d = start
    while d < now:
        if d.weekday() in CLASS_DAYS:
            days.append(d)
        d += timedelta(days=1)
    if not days or days[-1].date() != now.date():  # one stack from today, left for review
        days.append(now.replace(hour=max(8, now.hour - 1), minute=5, second=0, microsecond=0))
    return days


def main(argv: list[str]) -> int:
    config.ensure_dirs()
    if _port_busy(server.PORT):
        print("Close Kumark first (its black window), then run this again.")
        return 1
    acc = db.one("SELECT id, name FROM account ORDER BY id LIMIT 1")
    if not acc:
        print("Open Kumark and create your account first, then run this again.")
        return 1
    if "--yes" not in argv:
        print("This removes every student, stack and worksheet in Kumark and adds sample ones instead.")
        print("A copy of the database is saved in data\\backups first.")
        if input("Type YES to go ahead: ").strip() != "YES":
            print("Nothing changed.")
            return 1
    # 1. back up
    backups = config.DATA / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H%M%S")
    db.close()
    for f in config.DATA.glob("*.db"):
        shutil.copy2(f, backups / f"{f.stem} before sample data {stamp}{f.suffix}")
    settings_file = config.settings_file()
    if settings_file.exists():
        shutil.copy2(settings_file, backups / f"settings before sample data {stamp}.json")
    print(f"Backed up to {backups}")
    # 2. clear
    for t in ("question", "page", "stack_run", "submission", "stack", "event", "student"):
        db.run(f"DELETE FROM {t}")
    # demo reading and the demo printer, for this run only
    s = config.get_settings()
    keep = {k: getattr(s, k) for k in ("ai_provider", "printer_name", "scanner_device", "scanner_mode")}
    s.ai_provider, s.printer_name, s.scanner_device, s.scanner_mode = "demo", "", "", "both_sides"
    try:
        _fill(acc)
    finally:
        for k, v in keep.items():
            setattr(s, k, v)
        config.update_settings({})  # writes the settings back as they were
    print("Done. Start Kumark with run.bat.")
    return 0


def _fill(acc: dict) -> None:
    rng = random.Random(20261230)
    now = datetime.now()
    days = _class_days(now)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    token = auth.start_session(acc["id"])
    call = _client(httpd.server_address[1], token)
    try:
        # 3. students, dated to before the first class day
        roster = []
        for subject, rows in (("Math", MATH), ("Reading", READING)):
            for name, level, nxt, work, how in rows:
                st = call("/api/students", {"name": name, "subject": subject, "level": level, "next_sheet": nxt, "workload": work})
                roster.append({"id": st["id"], "name": name, "subject": subject.lower(), "how": how})
        db.run("UPDATE student SET created_at=?", (days[0].timestamp() - 3 * 86400,))
        # 4. a stack for each class day
        for i, day in enumerate(days):
            last = i == len(days) - 1
            before, t0 = _max_ids(), time.time()
            group = rng.sample(roster, rng.randint(*PER_STACK))
            piles = []
            for r in group:
                st = call(f"/api/students/{r['id']}")
                count = max(1, min(4, int(str(st.get("workload") or "3").split(",")[0].strip("[] ") or 3)))
                first = int(st.get("next_sheet") or 1)
                nums = list(range(first, min(first + count, 201)))
                perfect = rng.random() < (0.55, 0.2, 0.05)[r["how"]]
                piles.append({"name": r["name"], "subject": r["subject"], "write": r["name"].split()[0] + " " + r["name"].split()[-1][0] + ".",
                              "write_on": 0, "level": st["level"], "first": nums[0], "count": len(nums), "order": nums,
                              "own": "", "turned": [], "upside_down": [], "blank_after": False, "perfect": perfect})
            files = samples.stack_parts(piles, "both_sides", seed=rng.randrange(10 ** 6))
            sid = call("/api/stacks", {})["id"]
            for part, pass_no, pdf in files:
                call(f"/api/stacks/{sid}/files?part={part}&pass={pass_no}&filename=scan{part}.pdf", raw=pdf, ctype="application/pdf")
            call(f"/api/stacks/{sid}/start", {})
            stack = _wait(call, sid)
            if not last:
                for p in stack.get("packages") or []:
                    if not p.get("id"):
                        continue
                    # now and then staff change a mark the AI gave, as they would in review
                    sub = call(f"/api/submissions/{p['id']}")
                    for pg in sub.get("pages") or []:
                        for q in pg.get("questions") or []:
                            if rng.random() < 0.03:
                                call(f"/api/questions/{q['id']}", {"mark": rng.choice([m for m in (0, 0.5, 1) if m != q["mark"]])})
                    call(f"/api/submissions/{p['id']}/reviewed", {})
                stack = call(f"/api/stacks/{sid}")
                if stack.get("can_print"):
                    call(f"/api/stacks/{sid}/print-marking", {})
                # the time staff spent checking each workbook
                per_page = config.get_settings().manual_minutes_per_page * 60
                for sub in db.q("SELECT id, page_count FROM submission WHERE stack_id=?", (sid,)):
                    db.run("UPDATE submission SET tutor_seconds=? WHERE id=?",
                           (round((sub["page_count"] or 2) * per_page * rng.uniform(0.22, 0.42), 1), sub["id"]))
            _date_back(before, day.timestamp() - t0)
            print(f"  {day:%a %d %b}: {len(group)} students{'' if not last else ', left for review'}")
    finally:
        httpd.shutdown()
        auth.sign_out(token)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
