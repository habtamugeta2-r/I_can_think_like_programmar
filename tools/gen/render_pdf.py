#!/usr/bin/env python3
"""Render the complete problem bank to a paginated PDF.

Reads the canonical Markdown files, so the PDF cannot drift from the bank.
Use --limit N for a quick layout test; the default renders all 20,000 problems.
"""

import argparse
import json
import re
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[2]
PROBLEMS = ROOT / "problems"
EXPORTS = ROOT / "exports"


def parse_problems(limit=None):
    records = []
    for path in sorted(PROBLEMS.glob("[0-9]*.md")):
        text = path.read_text(encoding="utf-8")
        for block in text.split("\n## Problem ")[1:]:
            lines = block.splitlines()
            header = lines[0]
            m = re.match(r"^(\d{5}): (.+)$", header)
            if not m:
                continue
            rec = {"id": m.group(1), "title": m.group(2).strip(), "sections": {}}
            current = None
            for line in lines[1:]:
                fm = re.match(r"^\*\*(.+?):\*\* ?(.*)$", line)
                if fm:
                    current = fm.group(1)
                    rec["sections"][current] = fm.group(2)
                    continue
                if current and line.strip():
                    rec["sections"][current] += "\n" + line
            for key in rec["sections"]:
                rec["sections"][key] = rec["sections"][key].strip()
            records.append(rec)
            if limit and len(records) >= limit:
                return records
    return records


class GymPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=12.5)
        self.set_margins(12.5, 12.5, 12.5)
        self.set_title("Software Engineering Gym - 20,000 Problems")
        self.set_author("Software Engineering Gym")
        self.set_subject("20,000 Python programming and software engineering problems")
        self.set_creator("tools/gen/render_pdf.py")
        self._count = 0

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-10)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 4, f"Software Engineering Gym  |  page {self.page_no()}", align="C")
        self.set_text_color(0, 0, 0)


def add_heading(pdf, text, size=13, space=2):
    pdf.set_font("Helvetica", "B", size)
    pdf.multi_cell(0, size * 0.42 + 1.6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(space)


def add_paragraph(pdf, text, size=8.4, line=3.8, bold=False):
    pdf.set_font("Helvetica", "B" if bold else "", size)
    pdf.multi_cell(0, line, text, new_x="LMARGIN", new_y="NEXT")


def bullets(items, prefix="- "):
    return "  ".join(f"{prefix}{x}" for x in items)


def cover(pdf, stats):
    pdf.add_page()
    pdf.ln(45)
    pdf.set_font("Helvetica", "B", 30)
    pdf.multi_cell(0, 13, "Software Engineering Gym", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 15)
    pdf.multi_cell(0, 8, "20,000 problems for becoming an independent engineer",
                   align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 10)
    for line in [
        "One continuous progression from first exercises to expert-level engineering.",
        "40 subject areas, 5 difficulty levels, Python implementation throughout.",
        "No solutions, hints, walkthroughs or reference code.",
    ]:
        pdf.multi_cell(0, 6, line, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(18)
    pdf.set_font("Helvetica", "", 9)
    s = stats.get("summary", {})
    pdf.multi_cell(0, 5.5,
                   f"{s.get('problems', 20000):,} problems   |   {s.get('areas', 40)} areas   |   "
                   f"{s.get('archetypes', 200)} archetypes   |   {s.get('domains', 121)} real-world settings   |   "
                   f"{s.get('concepts_distinct', 789) if s.get('concepts_distinct') else 789} concepts",
                   align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 5.5, "Use this document to browse and plan. Work each problem in Python, "
                          "against its acceptance criteria, and keep your own evidence.",
                   align="C", new_x="LMARGIN", new_y="NEXT")


def front_matter(pdf):
    pdf.add_page()
    pdf.start_section("How to use this collection", level=0)
    add_heading(pdf, "How to use this collection", 16)
    for para in [
        "This document contains the complete bank. Each problem is independently understandable: the situation, "
        "the objective, the obligations, the constraints, the evidence required, and the cases that usually break "
        "a first implementation.",
        "Work in ID order. The sequence is the curriculum. Early problems build the habits later ones assume: "
        "exact specification, deterministic output, explicit boundaries and honest error reporting.",
        "Read the acceptance criteria before writing code. They define what finished means. If you cannot "
        "demonstrate a criterion, the problem is not complete, regardless of whether your tests pass.",
        "Implement in Python with the standard library unless the problem permits more. The environment statement "
        "in each problem is part of the constraint.",
        "Keep a decision log: what you tried, what failed, why you chose the design, and what evidence shows it "
        "meets the criteria. Engineering judgment is the skill being trained.",
        "There are no answer keys, hints or reference implementations anywhere in this collection. The acceptance "
        "criteria describe observable behavior, never implementation steps.",
    ]:
        add_paragraph(pdf, para, 9, 4.4)
        pdf.ln(1.5)

    add_heading(pdf, "Difficulty bands", 13)
    bands = [
        ("Beginner", "00001-03000", "3,000", "One artifact, explicit rules, small data, hand-checkable results."),
        ("Easy", "03001-07000", "4,000", "Interacting rules, reruns, corrections, partial failure, reporting."),
        ("Intermediate", "07001-11500", "4,500", "Multiple components, shared state, budgets, compatibility."),
        ("Advanced", "11501-16500", "5,000", "Multi-process systems, partitions, migrations, adversarial input."),
        ("Expert", "16501-20000", "3,500", "Failure as normal, consistency, regulation, security and cost ceilings."),
    ]
    pdf.set_font("Helvetica", "B", 8)
    widths = [24, 28, 16, 118]
    for w, h in zip(widths, ["Band", "IDs", "Count", "What changes"]):
        pdf.cell(w, 5, h, border="B")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 8)
    for name, ids, count, desc in bands:
        pdf.cell(widths[0], 5, name, border="B")
        pdf.cell(widths[1], 5, ids, border="B")
        pdf.cell(widths[2], 5, count, border="B")
        pdf.multi_cell(widths[3], 5, desc, border="B", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    add_paragraph(pdf, "Difficulty rises through interacting obligations, failure severity, scale and required "
                       "judgment, not through longer prose. Every band contains all 40 areas.", 8.4, 3.9)

    add_heading(pdf, "Contents by range", 13)
    pdf.set_font("Helvetica", "", 8)
    col = 0
    for i in range(0, 20000, 500):
        a, b = i + 1, i + 500
        pdf.cell(62, 4.6, f"Problems {a:05d} to {b:05d}")
        col += 1
        if col == 3:
            pdf.ln(4.6)
            col = 0
    if col:
        pdf.ln(4.6)
    add_paragraph(pdf, "Each problem is also addressable by ID in the Markdown bank and the machine-readable "
                       "catalog. Filter by area, difficulty, archetype, domain, pressure or scope when you want "
                       "targeted practice; follow the IDs when you want the full progression.", 8.4, 3.9)


def render_problems(pdf, records):
    current_range = None
    for idx, rec in enumerate(records):
        pid = int(rec["id"])
        rng = f"{((pid - 1) // 500) * 500 + 1:05d}-{((pid - 1) // 500 + 1) * 500:05d}"
        if rng != current_range:
            pdf.add_page()
            pdf.start_section(f"Problems {rng}", level=1)
            current_range = rng
            add_heading(pdf, f"Problems {rng.replace('-', ' to ')}", 14, 2)
        sec = rec["sections"]
        difficulty = sec.get("Difficulty", "")
        est_chars = sum(len(sec.get(k, "")) for k in
                        ("Problem", "Objective", "Requirements", "Constraints and assumptions",
                         "Acceptance criteria", "Important cases", "Concepts involved"))
        est_height = (est_chars / 128.0 + 9) * 3.0 + 4
        if est_height < 250 and pdf.get_y() + est_height > pdf.h - pdf.b_margin:
            pdf.add_page()
        concepts = sec.get("Concepts involved", "")
        pdf.set_font("Helvetica", "B", 9.2)
        pdf.multi_cell(0, 4.2, f"Problem {rec['id']}: {rec['title']}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "I", 6.8)
        pdf.set_text_color(90, 90, 90)
        pdf.multi_cell(0, 3.05, f"Difficulty: {difficulty}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(0.6)
        pdf.set_font("Helvetica", "", 7.0)
        pdf.multi_cell(0, 3.0, f"Problem: {sec.get('Problem','')}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        pdf.multi_cell(0, 3.0, f"Objective: {sec.get('Objective','')}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        reqs = " ".join(x.strip() for x in sec.get("Requirements", "").splitlines() if x.strip())
        pdf.multi_cell(0, 3.0, f"Requirements: {reqs}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        cons = " ".join(x.strip() for x in sec.get("Constraints and assumptions", "").splitlines() if x.strip())
        pdf.multi_cell(0, 3.0, f"Constraints and assumptions: {cons}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        acc = " ".join(x.strip() for x in sec.get("Acceptance criteria", "").splitlines() if x.strip())
        pdf.multi_cell(0, 3.0, f"Acceptance criteria: {acc}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        edge = " ".join(x.strip() for x in sec.get("Important cases", "").splitlines() if x.strip())
        pdf.multi_cell(0, 3.0, f"Important cases: {edge}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.4)
        pdf.set_font("Helvetica", "I", 6.8)
        pdf.multi_cell(0, 3.0, f"Concepts: {concepts}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.6)
        pdf.set_draw_color(190, 190, 190)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(1.8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    EXPORTS.mkdir(exist_ok=True)
    records = parse_problems(args.limit)
    stats = json.loads((ROOT / "catalog" / "generation_stats.json").read_text())
    pdf = GymPDF()
    cover(pdf, stats)
    front_matter(pdf)
    render_problems(pdf, records)
    out = Path(args.out) if args.out else EXPORTS / "software-engineering-gym.pdf"
    pdf.output(str(out))
    print(f"Wrote {out} ({out.stat().st_size/1e6:.1f} MB) with {len(records)} problems, {pdf.page_no()} pages")


if __name__ == "__main__":
    main()
