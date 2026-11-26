import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


class BookingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "loans.db"

    def book(self, item, start, end):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("booking.py")),
             item, start, end, "--db", str(self.database)],
            capture_output=True, text=True,
        )

    def test_booking_persists(self):
        result = self.book("Projector", "2026-12-01", "2026-12-03")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Booked loan #1.")
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute(
                "SELECT item, start_date, end_date FROM loans"
            ).fetchall(), [("projector", "2026-12-01", "2026-12-03")])

    def test_overlap_is_rejected_and_return_day_is_available(self):
        first = self.book("Projector", "2026-12-01", "2026-12-03")
        self.assertEqual(first.returncode, 0, first.stderr)
        clash = self.book(" projector ", "2026-12-02", "2026-12-04")
        self.assertEqual(clash.returncode, 1)
        self.assertIn("Overlaps loan #1.", clash.stderr)
        back_to_back = self.book("PROJECTOR", "2026-12-03", "2026-12-04")
        self.assertEqual(back_to_back.returncode, 0, back_to_back.stderr)
        self.assertEqual(back_to_back.stdout.strip(), "Booked loan #2.")
