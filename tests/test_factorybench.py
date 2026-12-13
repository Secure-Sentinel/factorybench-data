import csv
from datetime import date
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from factorybench import COLUMNS, export, generate

ROOT = Path(__file__).resolve().parents[1]


class FactoryBenchTests(unittest.TestCase):
    def test_same_seed_reproduces_all_rows(self):
        self.assertEqual(generate(3, 8), generate(3, 8))
        self.assertNotEqual(generate(3, 8), generate(3, 9))

    def test_invalid_days_and_date_overflow(self):
        for days in (0, 367):
            with self.assertRaises(ValueError):
                generate(days)
        with self.assertRaises(ValueError):
            generate(2, start=date.max)

    def test_shift_and_downtime_invariants(self):
        rows = generate(9)
        self.assertEqual(len(rows["shift_runs"]), 9 * 12 * 2)
        cycle = {key: secs for key, _, secs in rows["machines"]}
        lost = {}
        for _, key, _, minutes in rows["downtime_events"]:
            self.assertGreater(minutes, 0)
            lost[key] = lost.get(key, 0) + minutes
        keys = set()
        for key, machine, _, _, planned, units, good in rows["shift_runs"]:
            keys.add(key)
            self.assertGreater(planned, lost.get(key, 0))
            self.assertLessEqual(units * cycle[machine], (planned - lost.get(key, 0)) * 60)
            self.assertTrue(0 <= good <= units)
        self.assertLessEqual(lost.keys(), keys)

    def test_csv_and_db_agree_and_oee_query_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            rows = generate(2)
            export(out, rows)
            with sqlite3.connect(out / "factorybench.sqlite") as conn:
                self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
                for table in COLUMNS:
                    with (out / f"{table}.csv").open(newline="", encoding="utf-8") as stream:
                        self.assertEqual(len(list(csv.reader(stream))), len(rows[table]) + 1)
                    self.assertEqual(conn.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall(), rows[table])
                result = conn.execute((ROOT / "sql/oee.sql").read_text()).fetchall()
                self.assertEqual(len(result), 12)
                self.assertTrue(all(0 < v <= 100 for row in result for v in row[1:]))

    def test_refuses_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            original = out / "machines.csv"
            original.write_text("keep")
            with self.assertRaises(FileExistsError):
                export(out, generate(1))
            self.assertEqual(original.read_text(), "keep")
            self.assertEqual(set(out.iterdir()), {original})

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "result"
            command = [sys.executable, str(ROOT / "factorybench.py"), "--out", str(out), "--days", "1"]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("24 shift runs", result.stdout)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
