"""The corrections document: a PDF for the student (and parent) with the
score, the AI's feedback, every question to fix with the correct answer and
worked solution, and each page with its marks drawn on it."""
from __future__ import annotations

import time
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from . import config

INK = colors.HexColor("#0E0E16")
MUTED = colors.HexColor("#6B6B7B")
LINE = colors.HexColor("#E6E6EE")
SOFT = colors.HexColor("#F5F5FA")
ACCENT = colors.HexColor("#5146E5")
GOOD = colors.HexColor("#0E9F6E")
HALF = colors.HexColor("#E08A00")
BAD = colors.HexColor("#E0393E")

_REPL = {"\u2212": "-", "\u2013": "-", "\u2014": "-", "\u221a": "sqrt", "\u2264": "<=", "\u2265": ">=", "\u2260": "!=", "\u00a0": " "}


def clean(text) -> str:
    """Keep only characters the built-in PDF fonts can draw, then escape for Paragraph."""
    out = []
    for ch in str(text or ""):
        ch = _REPL.get(ch, ch)
        try:
            ch.encode("cp1252")
            out.append(ch)
        except UnicodeEncodeError:
            out.append("?")
    return escape("".join(out))


def _styles():
    base = dict(fontName="Helvetica", textColor=INK, leading=14, fontSize=10)
    return {
        "brand": ParagraphStyle("brand", **{**base, "fontName": "Helvetica-Bold", "fontSize": 9, "textColor": ACCENT}),
        "h1": ParagraphStyle("h1", **{**base, "fontName": "Helvetica-Bold", "fontSize": 24, "leading": 28}),
        "h2": ParagraphStyle("h2", **{**base, "fontName": "Helvetica-Bold", "fontSize": 14, "leading": 18, "spaceBefore": 6}),
        "h3": ParagraphStyle("h3", **{**base, "fontName": "Helvetica-Bold", "fontSize": 10.5, "leading": 14}),
        "body": ParagraphStyle("body", **base),
        "muted": ParagraphStyle("muted", **{**base, "textColor": MUTED, "fontSize": 9}),
        "small": ParagraphStyle("small", **{**base, "fontSize": 8.5, "leading": 11}),
        "cell": ParagraphStyle("cell", **{**base, "fontSize": 9, "leading": 12, "alignment": TA_LEFT}),
        "big": ParagraphStyle("big", **{**base, "fontName": "Helvetica-Bold", "fontSize": 30, "leading": 34}),
    }


def fmt(v) -> str:
    if v is None:
        return "-"
    return str(int(v)) if float(v).is_integer() else f"{v:g}"


def mark_color(m: float):
    return GOOD if m >= 1 else HALF if m > 0 else BAD


class Badge(Flowable):
    """A small round mark symbol (tick, half, cross)."""

    def __init__(self, mark: float, r: float = 6):
        super().__init__()
        self.mark, self.r = mark, r
        self.width = self.height = 2 * r

    def draw(self):
        draw_badge(self.canv, self.r, self.r, self.r, self.mark)


def draw_badge(c, x, y, r, mark):
    c.saveState()
    c.setFillColor(mark_color(mark))
    c.setStrokeColor(colors.white)
    c.circle(x, y, r, stroke=0, fill=1)
    c.setLineWidth(max(1.2, r * 0.22))
    c.setLineCap(1)
    c.setLineJoin(1)
    if mark >= 1:
        p = c.beginPath()
        p.moveTo(x - r * 0.45, y + r * 0.02)
        p.lineTo(x - r * 0.1, y - r * 0.35)
        p.lineTo(x + r * 0.5, y + r * 0.4)
        c.drawPath(p, stroke=1, fill=0)
    elif mark > 0:
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", r * 1.25)
        c.drawCentredString(x, y - r * 0.42, "\u00bd")
    else:
        d = r * 0.38
        c.line(x - d, y - d, x + d, y + d)
        c.line(x - d, y + d, x + d, y - d)
    c.restoreState()


class MarkedPage(Flowable):
    """A worksheet page image with every question's mark drawn where the answer is."""

    def __init__(self, page: dict, image_path: str, max_w: float, max_h: float):
        super().__init__()
        self.page, self.path = page, image_path
        w, h = page.get("width") or 1275, page.get("height") or 1650
        s = min(max_w / w, max_h / h)
        self.width, self.height = w * s, h * s

    def draw(self):
        c = self.canv
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.drawImage(self.path, 0, 0, width=self.width, height=self.height, preserveAspectRatio=True, mask=None)
        c.rect(0, 0, self.width, self.height, stroke=1, fill=0)
        for q in self.page["questions"]:
            box = q.get("box") or []
            if len(box) != 4:
                continue
            ymin, xmin, ymax, xmax = [v / 1000 for v in box]
            x0, x1 = xmin * self.width, xmax * self.width
            y0, y1 = self.height - ymax * self.height, self.height - ymin * self.height
            col = mark_color(q["mark"])
            c.saveState()
            c.setStrokeColor(col)
            c.setLineWidth(1.1)
            c.roundRect(x0, y0, x1 - x0, y1 - y0, 3, stroke=1, fill=0)
            r = 7
            bx = min(self.width - r - 2, x1 + r + 3)
            by = min(self.height - r - 2, max(r + 2, (y0 + y1) / 2))
            c.restoreState()
            draw_badge(c, bx, by, r, q["mark"])
            if q["mark"] < 1 and q.get("correct_answer"):
                c.saveState()
                c.setFillColor(col)
                c.setFont("Helvetica-Bold", 7.5)
                text = clean(q["correct_answer"]).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")[:22]
                tx = max(2, min(x0, self.width - c.stringWidth(text, "Helvetica-Bold", 7.5) - 3))
                ty = y0 - 9 if y0 > 12 else y1 + 3
                c.drawString(tx, ty, text)
                c.restoreState()


def _footer(student: str):
    def draw(c, doc):
        c.saveState()
        c.setFont("Helvetica", 7.5)
        c.setFillColor(MUTED)
        c.drawString(0.6 * inch, 0.4 * inch, f"Kumark corrections  |  {student}")
        c.drawRightString(letter[0] - 0.6 * inch, 0.4 * inch, f"Page {doc.page}")
        c.restoreState()
    return draw


def build(sub: dict) -> Path:
    s = config.get_settings()
    st = _styles()
    out = config.dirs()["corrections"] / f"corrections_{sub['id']}.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.55 * inch, bottomMargin=0.65 * inch,
                            title=f"Corrections - {sub['student_name']}", author="Kumark")
    fw = letter[0] - 1.2 * inch
    story = []
    allq = [q for p in sub["pages"] for q in p["questions"]]
    score, total = sub.get("score") or 0, sub.get("max_score") or 0
    pct = round(100 * score / total) if total else 0
    full = sum(1 for q in allq if q["mark"] >= 1)
    half = sum(1 for q in allq if 0 < q["mark"] < 1)
    zero = sum(1 for q in allq if q["mark"] <= 0)
    sheets = ""
    if sub.get("level"):
        sheets = f"Math Level {sub['level']}"
        if sub.get("first_sheet"):
            last = sub["first_sheet"] + (sub.get("sheet_count") or 1) - 1
            sheets += f"  |  Sheets {sub['first_sheet']}" + (f"-{last}" if last != sub["first_sheet"] else "")
    if sub.get("minutes"):
        sheets += f"  |  {fmt(sub['minutes'])} min"
    date = time.strftime("%d %b %Y", time.localtime(sub.get("graded_at") or time.time()))
    story += [Paragraph(clean(f"KUMARK  |  {s.centre_name.upper()}"), st["brand"]), Spacer(1, 6),
              Paragraph(clean(f"{sub['student_name']}"), st["h1"]),
              Paragraph(clean(f"{sheets}  |  {len(sub['pages'])} pages  |  {date}".strip(" |")), st["muted"]), Spacer(1, 14)]

    score_cell = [Paragraph(f"{fmt(score)}<font size=14 color='#6B6B7B'> / {fmt(total)}</font>", st["big"]),
                  Paragraph(f"<b>{pct}%</b>", ParagraphStyle("p", parent=st["body"], fontSize=12, textColor=mark_color(1 if pct >= 90 else 0.5 if pct >= 70 else 0)))]
    counts = Table([[Badge(1), Paragraph(f"<b>{full}</b> correct", st["cell"])],
                    [Badge(0.5), Paragraph(f"<b>{half}</b> half marks", st["cell"])],
                    [Badge(0), Paragraph(f"<b>{zero}</b> to redo", st["cell"])]],
                   colWidths=[18, 110], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)])
    summ = sub.get("summary") or {}
    head = [Paragraph(clean(summ.get("headline") or ""), st["h3"]), Spacer(1, 3), Paragraph(clean(summ.get("overall_comment") or ""), st["body"])]
    card = Table([[score_cell, counts, head]], colWidths=[1.6 * inch, 1.75 * inch, fw - 3.35 * inch])
    card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 12),
                              ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 12)]))
    story += [card, Spacer(1, 14)]

    cols = []
    for title, key in (("What went well", "strengths"), ("What to practise", "focus_areas"), ("Next steps", "next_steps")):
        items = summ.get(key) or []
        cols.append([Paragraph(title, st["h3"]), Spacer(1, 4)] + [Paragraph("&bull; " + clean(x), st["small"]) for x in items[:3]])
    if any(summ.get(k) for k in ("strengths", "focus_areas", "next_steps")):
        t = Table([cols], colWidths=[fw / 3] * 3)
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 12)]))
        story += [t, Spacer(1, 14)]

    rows = [[Paragraph("<b>Sheet</b>", st["cell"]), Paragraph("<b>Topic</b>", st["cell"]), Paragraph("<b>Score</b>", st["cell"])]]
    for p in sub["pages"]:
        rows.append([Paragraph(clean(p.get("sheet_label") or f"Page {p['page_no']}"), st["cell"]), Paragraph(clean(p.get("topic") or ""), st["cell"]),
                     Paragraph(f"{fmt(p.get('score'))} / {fmt(p.get('max_score'))}", st["cell"])])
    t = Table(rows, colWidths=[1.4 * inch, fw - 2.4 * inch, 1.0 * inch], repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [Paragraph("Scores by sheet", st["h2"]), Spacer(1, 4), t]

    fix = [(p, q) for p in sub["pages"] for q in p["questions"] if q["mark"] < 1]
    story += [PageBreak() if len(sub["pages"]) > 8 else Spacer(1, 18), Paragraph(f"Questions to fix ({len(fix)})", st["h2"]), Spacer(1, 6)]
    if not fix:
        story.append(Paragraph("Every question is correct. Fantastic work!", st["body"]))
    for p, q in fix:
        lines = [Paragraph(f"<b>{clean(p.get('sheet_label') or 'Page ' + str(p['page_no']))}  Q{clean(q['number'])}</b>  &nbsp; {clean(q['question_text'])}", st["body"]),
                 Paragraph(f"Your answer: <b>{clean(q['student_answer'] or '(blank)')}</b> &nbsp;&nbsp; Correct answer: <font color='#0E9F6E'><b>{clean(q['correct_answer'])}</b></font> &nbsp;&nbsp; Mark: <b>{fmt(q['mark'])}</b>", st["small"])]
        if q.get("feedback"):
            lines.append(Paragraph(clean(q["feedback"]), st["small"]))
        if s.corrections_worked_solutions and q.get("working"):
            lines.append(Paragraph(f"<font color='#6B6B7B'>How to solve it: {clean(q['working'])}</font>", st["small"]))
        row = Table([[Badge(q["mark"], 7), lines]], colWidths=[22, fw - 22])
        row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
                                 ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7), ("LEFTPADDING", (0, 0), (0, 0), 0)]))
        story.append(KeepTogether(row))

    if s.corrections_include_pages:
        for p in sub["pages"]:
            img = _page_image(sub["id"], p["page_no"])
            if not img:
                continue
            story += [PageBreak(), Paragraph(clean(f"{p.get('sheet_label') or 'Page ' + str(p['page_no'])}  |  {fmt(p.get('score'))} / {fmt(p.get('max_score'))}"), st["h2"]),
                      Spacer(1, 6), MarkedPage(p, img, fw, letter[1] - 1.2 * inch - 40)]
    doc.build(story, onFirstPage=_footer(sub["student_name"]), onLaterPages=_footer(sub["student_name"]))
    return out


def _page_image(sid: int, page_no: int) -> str | None:
    p = config.dirs()["pages"] / f"sub_{sid}" / f"page_{page_no:03d}.png"
    return str(p) if p.exists() else None
