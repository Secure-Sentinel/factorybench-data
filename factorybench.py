"""Generate fictional production and downtime data for BI exercises."""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE machines (
    machine_id TEXT PRIMARY KEY, area TEXT NOT NULL,
    ideal_cycle_s INTEGER NOT NULL CHECK (ideal_cycle_s > 0)
);
CREATE TABLE shift_runs (
    run_id INTEGER PRIMARY KEY, machine_id TEXT NOT NULL REFERENCES machines,
    shift_date TEXT NOT NULL, shift_no INTEGER NOT NULL CHECK (shift_no IN (1, 2)),
    planned_min INTEGER NOT NULL CHECK (planned_min > 0),
    units INTEGER NOT NULL CHECK (units >= 0),
    good_units INTEGER NOT NULL CHECK (good_units BETWEEN 0 AND units),
    UNIQUE (machine_id, shift_date, shift_no)
);
CREATE TABLE downtime_events (
    event_id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES shift_runs,
    reason TEXT NOT NULL, minutes INTEGER NOT NULL CHECK (minutes > 0)
);
"""
COLUMNS = {
    "machines": ("machine_id", "area", "ideal_cycle_s"),
    "shift_runs": ("run_id", "machine_id", "shift_date", "shift_no", "planned_min", "units", "good_units"),
    "downtime_events": ("event_id", "run_id", "reason", "minutes"),
}


def generate(days=30, seed=42, start=date(2026, 1, 1)):
    """Return stable rows for the same Python version, arguments and start."""
    if not 1 <= days <= 366:
        raise ValueError("days must be between 1 and 366")
    if start.toordinal() + days - 1 > date.max.toordinal():
        raise ValueError("date range exceeds the maximum supported date")
    rng = random.Random(seed)
    machines = [(f"M{i:02}", ("Press", "Cutting", "Assembly")[(i - 1) % 3], 24 + 4 * i)
                for i in range(1, 13)]
    runs, events = [], []
    for offset in range(days):
        day = (start + timedelta(days=offset)).isoformat()
        for idx, (machine, _, cycle) in enumerate(machines):
            for shift in (1, 2):
                run_id = len(runs) + 1
                planned = 450
                lost = 0
                for reason, probability in (("changeover", 0.65), ("breakdown", 0.07 + 0.025 * idx),
                                            ("material_wait", 0.12 + 0.08 * (shift == 2))):
                    if rng.random() < probability:
                        minutes = rng.randint(5, 32 if reason == "breakdown" else 18)
                        events.append((len(events) + 1, run_id, reason, minutes))
                        lost += minutes
                capacity = (planned - lost) * 60 // cycle
                units = capacity * rng.randint(73, 100) // 100
                good = units - units * rng.randint(0, 25 + idx) // 1000
                runs.append((run_id, machine, day, shift, planned, units, good))
    return dict(zip(COLUMNS, (machines, runs, events)))


def export(out, data):
    out.mkdir(parents=True, exist_ok=True)
    targets = [out / f"{table}.csv" for table in COLUMNS] + [out / "factorybench.sqlite"]
    if any(p.exists() or p.is_symlink() for p in targets):
        raise FileExistsError("choose an output directory without existing FactoryBench files")
    for file, (table, columns) in zip(targets, COLUMNS.items()):
        with file.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(data[table])
    db = targets[-1]
    db.touch(exist_ok=False)
    with sqlite3.connect(db) as conn:
        conn.executescript(SCHEMA)
        for table, columns in COLUMNS.items():
            placeholders = ",".join("?" for _ in columns)
            conn.executemany(f"INSERT INTO {table} VALUES ({placeholders})", data[table])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2026, 1, 1))
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    try:
        data = generate(args.days, args.seed, args.start)
        export(args.out, data)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(2, f"factorybench: {exc}\n")
    print(f"{len(data['shift_runs'])} shift runs, {len(data['downtime_events'])} downtime events")


if __name__ == "__main__":
    main()
