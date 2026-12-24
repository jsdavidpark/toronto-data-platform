# Toronto Bike Share Pipeline

[![Tests](https://github.com/jsdavidpark/toronto-data-platform/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/jsdavidpark/toronto-data-platform/actions/workflows/test.yml)

A data pipeline and dashboard that show which Bike Share Toronto stations are empty right now, and which ones stay empty the longest.

**Live dashboard:** https://toronto-bikeshare-realtime.streamlit.app

## Why I built it

The Bike Share API only reports the current moment. It can say that a station has no bikes, but not how long it has been empty. This project saves a snapshot about every 15 minutes, then uses SQL to turn those snapshots into empty periods.

## How it works

```mermaid
flowchart LR
    api[Bike Share API]
    job[GitHub Actions job]
    snapshots[Parquet snapshots]
    duckdb[DuckDB SQL]
    summary[Station summary]
    app[Streamlit dashboard]

    api --> job
    job --> snapshots
    snapshots --> duckdb
    duckdb --> summary
    summary -->|History tab| app
    api -->|map and Current tab| app
```

1. **Collect:** cron-job.org starts the GitHub Actions job every 15 minutes. The job saves one row per open station.
2. **Load:** DuckDB rebuilds the `stg_station_status` table from every saved snapshot.
3. **Find empty periods:** SQL window functions group back-to-back empty snapshots into periods.
4. **Summarize:** each station gets a count of its empty periods and its total empty minutes.
5. **Show:** the dashboard reads live data from the API, and history from the summary file.

## Tools

Python, DuckDB, pandas, Parquet, Streamlit, pydeck, pytest, GitHub Actions and uv.

## Design decisions

| Decision | Why | Trade-off |
|---|---|---|
| Rebuild the tables from all snapshots on each run | A rerun gives the same result and never adds duplicate rows | Gets slower as the history grows |
| Keep snapshots on a separate `data` branch | Free storage, and `main` keeps a clean code history | Git isn't built for large data, so this would move to cloud storage at scale |
| Start the job from cron-job.org | GitHub's own schedule skipped runs, which left gaps of hours | One more outside service to rely on |
| Read live data straight from the API | The map is about a minute old, not 15 minutes | The live map depends on the API being up |

## Run it on your computer

You need Git and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/jsdavidpark/toronto-data-platform.git
cd toronto-data-platform
uv run streamlit run src/toronto_data_platform/dashboard/app.py
```

To rebuild the history tables, first download the saved snapshots into a `history` folder:

```bash
git clone --branch data --single-branch https://github.com/jsdavidpark/toronto-data-platform.git history

uv run python -m toronto_data_platform.load.load_gbfs
uv run python -m toronto_data_platform.load.empty_periods
uv run python -m toronto_data_platform.load.station_summary
```

## Tests

```bash
uv run pytest -v
```

The tests run on every push. They check that:

- loading the same snapshots twice adds no duplicate rows
- empty periods start and end at the right snapshots
- closed stations are left out
- an API error stops the run instead of saving bad data

## Project structure

```
.github/workflows/   collection job and tests
src/toronto_data_platform/
    ingestion/       calls the API and saves snapshots
    load/            DuckDB SQL: load, empty periods, summary
    dashboard/       Streamlit app
tests/               unit and integration tests
```

The `data` branch holds the snapshots and the summary file. The dashboard depends on it, so it should not be deleted.

## Known limits

- **Early history is overstated.** Collection was unreliable on December 22 and 23, 2026, with gaps of up to 7.5 hours. If a station was empty before and after a gap, the whole gap counts as empty time.
- **Short changes are missed.** A station that empties and refills between two snapshots is not recorded.

## Next steps

- Stop counting long gaps between snapshots as empty time
