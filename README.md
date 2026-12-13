# FactoryBench Data

FactoryBench generates fictional factory data for SQL, pandas and Power BI exercises. You can practice joining tables at different grains, analyzing downtime and calculating OEE without sharing employer or customer data. This is a teaching dataset, not a factory simulation or an industry benchmark.

[Explore the interactive demo and download the sample CSVs](https://secure-sentinel.github.io/factorybench-data/).

## Run locally

Requires Python 3.10+ and no third-party packages.

    python factorybench.py --days 30 --seed 42 --out output
    python -m unittest discover -s tests -v

One 30-day run has 720 machine shifts. Use a new output directory for each run. Import the CSVs into Power BI or open the generated SQLite database. If the SQLite CLI is installed:

    sqlite3 -header -column output/factorybench.sqlite < sql/oee.sql

| File | Grain | Keys |
| --- | --- | --- |
| machines.csv | One row per fictional machine | machine_id |
| shift_runs.csv | One machine per day and shift | run_id; machine_id → machines |
| downtime_events.csv | One downtime event | event_id; run_id → shift_runs |

The teaching calendar includes every day and fixes planned production at 450 minutes per shift. Downtime events are non-overlapping by construction (durations, not timestamps). OEE uses good units × ideal cycle time ÷ planned production time. The seed supports reproducible exercises; generated inputs and any comparisons should be kept separate from real operating targets.

### A useful first exercise

Find the machines with the largest downtime by cause and the lowest OEE. Aggregate downtime to one row per run **before** joining it to the production totals. Compare against a direct join and see why it can overstate output.

## Contributing

Small, reproducible exercises or additional synthetic patterns are welcome. Add a test for generator changes. Do not contribute real plant logs, identifiers, or employer data.

Türkçe kısa not: Bu araç tamamen sentetik üretim, kalite ve duruş verisi üretir. CSV dosyalarını Power BI’a, SQLite dosyasını SQL alıştırmalarına aktarabilirsin.
