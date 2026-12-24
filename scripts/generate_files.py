#!/usr/bin/env python3
"""
Generate Stackademy's course files: a syllabus for each course, and three cheat sheets, as PDFs in ``media/``.

They are the documents of Stackademy's file library. An operator uploads ``media/`` to the ``stackademy/``
folder of a bucket, and a FileLibraryPlugin lets an LLMClient show them: the syllabus of a course that a student
asks about, or a cheat sheet. Each syllabus is built from the catalogue (``data/stackademy.sql``) and the back
office (``data/backoffice.sql``): the course's description, price and prerequisite, its modules and lessons, and
its office hours. Every run writes the same bytes, so a file changes only when its course does.

The PDFs are written with the standard library alone: plain text, in the PDF format's built-in fonts.

    python3 scripts/generate_files.py
"""

import re
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE.parent / "data"
"""The SQL that creates the course database, which the course files are made from."""
CATALOGUE_SQL = DATA_DIR / "stackademy.sql"
BACKOFFICE_SQL = DATA_DIR / "backoffice.sql"
FILES_DIR = HERE.parent / "media"
"""Where the files are written. Its folders are those of the ``stackademy/`` folder of the bucket."""

SITE = "stackademy.example"

PAGE_WIDTH = 612
PAGE_HEIGHT = 792
MARGIN = 54

STYLES = {
    "title": ("F2", 18, 26),
    "heading": ("F2", 12, 20),
    "body": ("F1", 10.5, 14),
    "mono": ("F3", 9.5, 12.5),
    "small": ("F1", 8.5, 12),
}
"""Each style of line: its font (F1 Helvetica, F2 Helvetica-Bold, F3 Courier), size and line height, in points."""

WRAP_WIDTHS = {"title": 50, "heading": 75, "body": 92, "mono": 88, "small": 110}
"""The most characters of a line in each style, before it wraps."""

CHEAT_SHEETS = {
    "python-cheat-sheet": (
        "Python Cheat Sheet",
        "For CS102 Programming Fundamentals, and every course that writes Python.",
        [
            ("Values", ["n = 42", "price = 19.99", 'name = "Ada"', "done = False", "nothing = None"]),
            (
                "Collections",
                [
                    "courses = ['CS101', 'CS102']        # list: ordered, changeable",
                    "courses.append('CS201')",
                    "point = (3, 4)                      # tuple: ordered, fixed",
                    "prices = {'CS101': 500}             # dict: key -> value",
                    "prices.get('CS999', 0)              # 0 when the key is missing",
                    "codes = {'CS101', 'CS102'}          # set: no duplicates",
                ],
            ),
            (
                "Control flow",
                [
                    "if score >= 90:",
                    "    grade = 'A'",
                    "elif score >= 80:",
                    "    grade = 'B'",
                    "else:",
                    "    grade = 'C'",
                    "",
                    "for code in courses:",
                    "    print(code)",
                    "",
                    "while attempts < 3:",
                    "    attempts += 1",
                ],
            ),
            (
                "Functions",
                [
                    "def total(prices, tax=0.05):",
                    '    """Return the sum of the prices, with tax."""',
                    "    subtotal = sum(prices)",
                    "    return subtotal * (1 + tax)",
                    "",
                    "total([500, 650])                   # 1207.5",
                ],
            ),
            (
                "Files and errors",
                [
                    "with open('grades.csv', encoding='utf-8') as file:",
                    "    for line in file:",
                    "        print(line.strip())",
                    "",
                    "try:",
                    "    seats = int(text)",
                    "except ValueError:",
                    "    seats = 0",
                ],
            ),
            (
                "Comprehensions",
                [
                    "squares = [n * n for n in range(5)]  # [0, 1, 4, 9, 16]",
                    "cheap = [c for c in courses if prices[c] < 600]",
                ],
            ),
        ],
    ),
    "sql-cheat-sheet": (
        "SQL Cheat Sheet",
        "For CS109 Database Systems, and every course that queries a database. The examples use Stackademy's catalogue.",
        [
            (
                "Read rows",
                [
                    "SELECT course_code, course_name, cost",
                    "FROM courses",
                    "WHERE cost < 600",
                    "ORDER BY cost DESC",
                    "LIMIT 10;",
                ],
            ),
            (
                "Join tables",
                [
                    "SELECT c.course_code, m.title",
                    "FROM courses c",
                    "JOIN course_modules m ON m.course_id = c.course_id",
                    "WHERE c.course_code = 'CS101'",
                    "ORDER BY m.sequence;",
                ],
            ),
            (
                "Count and group",
                [
                    "SELECT c.course_code, COUNT(*) AS lessons, SUM(l.duration_minutes) AS minutes",
                    "FROM lessons l",
                    "JOIN course_modules m ON m.module_id = l.module_id",
                    "JOIN courses c ON c.course_id = m.course_id",
                    "GROUP BY c.course_code",
                    "HAVING COUNT(*) > 9;",
                ],
            ),
            (
                "A course's prerequisite",
                [
                    "SELECT c.course_code, p.course_code AS prerequisite",
                    "FROM courses c",
                    "LEFT JOIN courses p ON p.course_id = c.prerequisite_id;",
                ],
            ),
            (
                "Change rows",
                [
                    "INSERT INTO courses (course_code, course_name, description, cost)",
                    "VALUES ('CS999', 'Example', 'An example course.', 100.00);",
                    "UPDATE courses SET cost = 550.00 WHERE course_code = 'CS999';",
                    "DELETE FROM courses WHERE course_code = 'CS999';",
                ],
            ),
            (
                "Good habits",
                [
                    "-- name the columns you need, never SELECT * in an application",
                    "-- run an UPDATE or DELETE as a SELECT first, with the same WHERE",
                    "-- let the driver fill in values (%s or ?), never paste them into the text",
                ],
            ),
        ],
    ),
    "git-cheat-sheet": (
        "Git Cheat Sheet",
        "For CS110 Software Engineering, and every course with a project: keep your work in a repository from day one.",
        [
            (
                "Start",
                [
                    "git clone https://github.com/<you>/<project>.git",
                    "git init                         # or make a new repository here",
                    "git status                       # what changed, what is staged",
                ],
            ),
            (
                "Save your work",
                [
                    "git add grades.py                # stage a file",
                    'git commit -m "Add the grade calculator"',
                    "git log --oneline                # the history, one line each",
                    "git diff                         # what changed and is not staged",
                ],
            ),
            (
                "Branches",
                [
                    "git switch -c fix-rounding       # a new branch, and switch to it",
                    "git switch main",
                    "git merge fix-rounding",
                    "git branch -d fix-rounding       # delete it once merged",
                ],
            ),
            (
                "Share",
                [
                    "git push -u origin fix-rounding  # the first push of a branch",
                    "git pull                         # fetch and merge others' work",
                ],
            ),
            (
                "Undo",
                [
                    "git restore grades.py            # drop unstaged changes to a file",
                    "git restore --staged grades.py   # unstage it, keeping the changes",
                    "git revert <commit>              # a new commit that undoes one",
                ],
            ),
        ],
    ),
}
"""The cheat sheets, by file name: (title, subtitle, [(section, [lines of code])])."""


# ------------------------------------------------------------------------------------------------------------
# Reading the catalogue and the back office
# ------------------------------------------------------------------------------------------------------------
def sql_rows(sql: str, table: str) -> list[tuple[str, ...]]:
    """
    Return the rows of a table's ``INSERT INTO`` statements, as strings, without their quotes.

    A statement runs from ``INSERT INTO `<table>` VALUES`` to the ``;`` that ends a line. Its rows are
    parenthesized, e.g. ``(1,1,1,'Foundations 1',27,'published')``, on one line or one each. A row's values are
    split at commas that are outside quotes, and a quoted value's doubled quotes (``''``) become one.

    :param sql: The dump.
    :param table: The table's name.
    :returns: Each row's values.
    """
    # (?ms): . matches newlines too, and $ matches at the end of each line. The statement's rows end at a ; that
    # ends a line, which a ; inside a quoted value never does.
    statements = re.findall(rf"(?ms)^INSERT INTO `{table}` VALUES\s*(.*?);$", sql)
    # a row is ( then quoted values, 'like this' with '' for a quote, or anything but quotes and parentheses, then ).
    row_pattern = re.compile(r"\(((?:'(?:[^']|'')*'|[^'()])*)\)")
    # a value is either quoted, or bare, like 42 or NULL.
    value_pattern = re.compile(r"'((?:[^']|'')*)'|([^,]+)")
    rows = []
    for statement in statements:
        for row_text in row_pattern.findall(statement):
            row = []
            for quoted, bare in value_pattern.findall(row_text):
                if bare:
                    row.append(bare)
                else:
                    row.append(quoted.replace("''", "'"))
            rows.append(tuple(row))
    return rows


def read_catalogue() -> list[dict]:
    """
    Return the courses, with their modules, lessons, prerequisite and office hours.

    :returns: One dict per course, in the catalogue's order.
    """
    catalogue = CATALOGUE_SQL.read_text(encoding="utf-8")
    backoffice = BACKOFFICE_SQL.read_text(encoding="utf-8")
    courses: dict[str, dict] = {}
    for course_id, code, name, description, cost, prerequisite_id in sql_rows(catalogue, "courses"):
        courses[course_id] = {
            "code": code,
            "name": name,
            "description": description,
            "cost": cost,
            "prerequisite_id": prerequisite_id,
            "modules": [],
            "office_hours": [],
        }
    modules: dict[str, dict] = {}
    for module_id, course_id, _sequence, title in sql_rows(backoffice, "course_modules"):
        module = {"title": title, "lessons": []}
        modules[module_id] = module
        courses[course_id]["modules"].append(module)
    for _lesson_id, module_id, _sequence, title, minutes, _status in sql_rows(backoffice, "lessons"):
        modules[module_id]["lessons"].append((title, int(minutes)))
    by_code = {course["code"]: course for course in courses.values()}
    for _slot_id, instructor, code, weekday, start_time, minutes, location in sql_rows(backoffice, "office_hours"):
        by_code[code]["office_hours"].append((instructor, weekday, start_time[:5], minutes, location))
    for course in courses.values():
        prerequisite = courses.get(course["prerequisite_id"])
        course["prerequisite"] = prerequisite
    return list(courses.values())


# ------------------------------------------------------------------------------------------------------------
# The documents
# ------------------------------------------------------------------------------------------------------------
def slug(text: str) -> str:
    """
    Return text as a file name: lower case, with hyphens between words.

    :param text: e.g. ``Human-Computer Interaction``.
    :returns: e.g. ``human-computer-interaction``.
    """
    words = re.findall(r"[a-z0-9]+", text.lower())
    return "-".join(words)


def syllabus(course: dict) -> list[tuple[str, str]]:
    """
    Return a course's syllabus, as lines of the PDF.

    :param course: The course, from :func:`read_catalogue`.
    :returns: (style, text) for each line.
    """
    lines = [
        ("title", f"{course['code']} {course['name']}"),
        ("small", f"Stackademy syllabus. {SITE}"),
        ("body", ""),
        ("body", course["description"]),
        ("heading", "At a glance"),
        ("body", f"Tuition: ${course['cost']}, self-paced, or $250.00 more in a live cohort with an instructor."),
    ]
    prerequisite = course["prerequisite"]
    if prerequisite is None:
        lines.append(("body", "Prerequisite: none. This course is a good place to start."))
    else:
        lines.append(("body", f"Prerequisite: {prerequisite['code']} {prerequisite['name']}."))
    lesson_count = 0
    total_minutes = 0
    for module in course["modules"]:
        for _title, minutes in module["lessons"]:
            lesson_count += 1
            total_minutes += minutes
    hours = round(total_minutes / 60, 1)
    lines.append(("body", f"{len(course['modules'])} modules, {lesson_count} lessons, about {hours} hours of video."))
    lines.append(("body", "Add-ons: a proctored certificate exam ($150.00), four 1:1 mentoring sessions ($300.00)."))
    lines.append(("heading", "Modules"))
    for number, module in enumerate(course["modules"], start=1):
        # a module's title in the back office starts with the course's name, e.g. "Machine Learning: Foundations".
        module_name = module["title"].split(": ", 1)[-1]
        lines.append(("body", f"{number}. {module_name}"))
        for title, minutes in module["lessons"]:
            lines.append(("body", f"      {title}, {minutes} minutes"))
    lines.append(("heading", "Office hours"))
    if not course["office_hours"]:
        lines.append(("body", "Post your questions in the course forum: an instructor answers within a day."))
    for instructor, weekday, start_time, minutes, location in course["office_hours"]:
        lines.append(("body", f"{weekday}s at {start_time}, {minutes} minutes, with {instructor}: {location}"))
    lines.append(("heading", "Completing the course"))
    lines.append(("body", "Finish every lesson and its exercise. Live cohorts also meet weekly, and present a capstone."))
    lines.append(("body", "Your certificate of completion is issued when the last lesson is done."))
    return lines


def cheat_sheet(title: str, subtitle: str, sections: list[tuple[str, list[str]]]) -> list[tuple[str, str]]:
    """
    Return a cheat sheet, as lines of the PDF.

    :param title: Its title.
    :param subtitle: Who it is for.
    :param sections: Each section's heading and lines of code.
    :returns: (style, text) for each line.
    """
    lines = [("title", title), ("small", f"Stackademy handout. {SITE}"), ("body", ""), ("body", subtitle)]
    for heading, code in sections:
        lines.append(("heading", heading))
        for line in code:
            lines.append(("mono", line))
    return lines


# ------------------------------------------------------------------------------------------------------------
# PDF
# ------------------------------------------------------------------------------------------------------------
def pdf_text(text: str) -> str:
    """
    Return text as a PDF string literal's contents: backslashes and parentheses escaped.

    :param text: The text.
    :returns: The escaped text.
    """
    escaped = text.replace("\\", "\\\\")
    escaped = escaped.replace("(", "\\(")
    escaped = escaped.replace(")", "\\)")
    return escaped


def page_streams(lines: list[tuple[str, str]]) -> list[str]:
    """
    Lay out lines on pages, top to bottom, wrapping long ones, and return each page's content stream.

    :param lines: (style, text) for each line.
    :returns: One content stream per page.
    """
    pages: list[list[str]] = [[]]
    y = PAGE_HEIGHT - MARGIN
    for style, text in lines:
        font, size, leading = STYLES[style]
        if style == "heading":
            # a heading has a little room above it, to set it apart from the section before.
            y -= 6
        # a long line wraps without a hyphen's break, so that a url stays whole, e.g. one of the office hours.
        wrapped = textwrap.wrap(text, WRAP_WIDTHS[style], break_on_hyphens=False)
        if not wrapped:
            wrapped = [""]
        for piece in wrapped:
            if y - leading < MARGIN:
                pages.append([])
                y = PAGE_HEIGHT - MARGIN
            y -= leading
            # BT ... ET is one piece of text: Tf picks the font and size, Td moves to the line's start.
            pages[-1].append(f"BT /{font} {size} Tf {MARGIN} {y} Td ({pdf_text(piece)}) Tj ET")
    streams = []
    for number, page in enumerate(pages, start=1):
        footer = f"BT /F1 8 Tf {MARGIN} 30 Td (Page {number} of {len(pages)}) Tj ET"
        streams.append("\n".join(page + [footer]))
    return streams


def pdf_document(lines: list[tuple[str, str]], title: str) -> bytes:
    """
    Return a PDF of lines of text.

    The document has no creation date or id, so the same lines always give the same bytes.

    :param lines: (style, text) for each line.
    :param title: The document's title, in its properties.
    :returns: The PDF.
    """
    streams = page_streams(lines)
    page_count = len(streams)
    # objects 1 to 5: the catalog, the page tree, three fonts, the document's properties. Then, for each page,
    # the page and its content stream.
    page_ids = [7 + 2 * index for index in range(page_count)]
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {page_count} >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
        f"<< /Title ({pdf_text(title)}) /Author (Stackademy) >>",
    ]
    for index, stream in enumerate(streams):
        content_id = page_ids[index] + 1
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents {content_id} 0 R >>"
        )
        data = stream.encode("cp1252", errors="replace")
        objects.append(f"<< /Length {len(data)} >>\nstream\n{data.decode('cp1252')}\nendstream")
    output = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output += f"{number} 0 obj\n{body}\nendobj\n".encode("cp1252", errors="replace")
    xref_offset = len(output)
    # the cross-reference table: where each object starts, so that a reader can find it without reading the file.
    output += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for offset in offsets:
        output += f"{offset:010d} 00000 n \n".encode()
    output += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 6 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode()
    return bytes(output)


# ------------------------------------------------------------------------------------------------------------
# main
# ------------------------------------------------------------------------------------------------------------
def documents() -> dict[str, bytes]:
    """
    Return every file of the library, by its path in ``media/``.

    :returns: The PDFs.
    """
    files = {}
    for course in read_catalogue():
        name = f"syllabi/{course['code']}-{slug(course['name'])}.pdf"
        files[name] = pdf_document(syllabus(course), f"{course['code']} {course['name']} syllabus")
    for name, (title, subtitle, sections) in CHEAT_SHEETS.items():
        files[f"handouts/{name}.pdf"] = pdf_document(cheat_sheet(title, subtitle, sections), title)
    return files


def main() -> int:
    """
    Write the files into ``media/``, replacing the PDFs that are there.

    :returns: The exit code.
    """
    files = documents()
    for old in FILES_DIR.glob("**/*.pdf"):
        old.unlink()
    for name, data in files.items():
        path = FILES_DIR / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"Wrote {len(files)} files into {FILES_DIR.relative_to(HERE.parent)}/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
