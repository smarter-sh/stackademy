"""
Test ``scripts/generate_files.py``, the generator of Stackademy's course files.

These tests need no Smarter platform and no database: they read the committed dumps, and write into a temporary
folder. Run them with ``make test``, or on their own with ``venv/bin/python -m unittest tests.test_generate_files -v``.
"""

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "generate_files.py"


def load_generator():
    """
    Import the generator from its file: ``scripts/`` is not a package.

    :returns: The module.
    """
    spec = importlib.util.spec_from_file_location("generate_files", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


generator = load_generator()


class TestSqlRows(unittest.TestCase):
    """Reading rows from both dumps' shapes of ``INSERT INTO``."""

    def test_one_line(self):
        """A dump that writes every row on one line, as ``stackademy.sql`` does."""
        sql = "INSERT INTO `t` VALUES (1,'a, b',NULL),(2,'it''s',3.50);\nINSERT INTO `u` VALUES (9,'x');\n"
        self.assertEqual(generator.sql_rows(sql, "t"), [("1", "a, b", "NULL"), ("2", "it's", "3.50")])

    def test_one_row_per_line(self):
        """A dump that writes each row on a line of its own, as ``backoffice.sql`` does."""
        sql = "INSERT INTO `t` VALUES\n(1,'(a)'),\n(2,'b; c');\n"
        self.assertEqual(generator.sql_rows(sql, "t"), [("1", "(a)"), ("2", "b; c")])

    def test_missing_table(self):
        self.assertEqual(generator.sql_rows("INSERT INTO `t` VALUES (1);\n", "u"), [])


class TestCatalogue(unittest.TestCase):
    """The courses, as the syllabi read them from the committed dumps."""

    @classmethod
    def setUpClass(cls):
        cls.courses = generator.read_catalogue()
        cls.by_code = {course["code"]: course for course in cls.courses}

    def test_every_course(self):
        self.assertEqual(len(self.courses), 48)
        self.assertEqual(self.by_code["CS101"]["name"], "Introduction to Computer Science")

    def test_modules_and_lessons(self):
        """Every course has modules of three lessons each, as the back office makes them."""
        for course in self.courses:
            with self.subTest(course=course["code"]):
                self.assertGreaterEqual(len(course["modules"]), 3)
                for module in course["modules"]:
                    self.assertEqual(len(module["lessons"]), 3)

    def test_prerequisite(self):
        self.assertIsNone(self.by_code["CS101"]["prerequisite"])
        self.assertEqual(self.by_code["CS102"]["prerequisite"]["code"], "CS101")


class TestDocuments(unittest.TestCase):
    """The syllabi and cheat sheets."""

    def test_slug(self):
        self.assertEqual(generator.slug("Human-Computer Interaction"), "human-computer-interaction")

    def test_syllabus(self):
        """A syllabus names the course, its price, its prerequisite, its modules and its office hours."""
        course = {course["code"]: course for course in generator.read_catalogue()}["CS102"]
        text = "\n".join(line for _style, line in generator.syllabus(course))
        self.assertIn("CS102 Programming Fundamentals", text)
        self.assertIn("Tuition: $500.00", text)
        self.assertIn("Prerequisite: CS101 Introduction to Computer Science.", text)
        self.assertIn("1. Foundations", text)

    def test_a_course_without_office_hours(self):
        course = {
            "code": "CS999",
            "name": "Example",
            "description": "An example.",
            "cost": "1.00",
            "prerequisite": None,
            "modules": [],
            "office_hours": [],
        }
        text = "\n".join(line for _style, line in generator.syllabus(course))
        self.assertIn("course forum", text)
        self.assertIn("Prerequisite: none.", text)

    def test_every_file(self):
        """A syllabus for each course, and the three cheat sheets."""
        files = generator.documents()
        self.assertEqual(len(files), 51)
        self.assertIn("syllabi/CS101-introduction-to-computer-science.pdf", files)
        self.assertIn("handouts/sql-cheat-sheet.pdf", files)

    def test_pdf(self):
        """A PDF starts and ends as the format says, and escapes the characters that its strings reserve."""
        data = generator.pdf_document([("title", "A (test)"), ("body", "back\\slash")], "Test")
        self.assertTrue(data.startswith(b"%PDF-1.4\n"))
        self.assertTrue(data.endswith(b"%%EOF\n"))
        self.assertIn(b"(A \\(test\\)) Tj", data)
        self.assertIn(b"(back\\\\slash) Tj", data)

    def test_long_document_has_pages(self):
        """Lines that don't fit on a page go on the next, and each page is numbered."""
        lines = [("body", f"line {number}") for number in range(120)]
        streams = generator.page_streams(lines)
        self.assertEqual(len(streams), 3)
        self.assertIn("Page 3 of 3", streams[-1])

    def test_same_bytes_every_run(self):
        """Nothing in a file changes from run to run, so that a file changes only when its course does."""
        self.assertEqual(generator.documents(), generator.documents())


class TestMain(unittest.TestCase):
    """Writing the files."""

    def test_main(self):
        """It writes every file, and removes a PDF that is no longer generated."""
        with tempfile.TemporaryDirectory() as directory:
            files_dir = Path(directory) / "data" / "files"
            stale = files_dir / "syllabi" / "CS000-retired.pdf"
            stale.parent.mkdir(parents=True)
            stale.write_bytes(b"old")
            with mock.patch.object(generator, "FILES_DIR", files_dir):
                with mock.patch.object(generator, "HERE", Path(directory) / "scripts"):
                    with contextlib.redirect_stdout(io.StringIO()) as output:
                        self.assertEqual(generator.main(), 0)
            self.assertFalse(stale.exists())
            self.assertEqual(len(list(files_dir.glob("**/*.pdf"))), 51)
            self.assertIn("Wrote 51 files", output.getvalue())


if __name__ == "__main__":
    unittest.main()
