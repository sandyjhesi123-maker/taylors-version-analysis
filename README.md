# Taylor's Version re-recording analysis

Did listeners move from the original recordings Taylor Swift didn't own to the
re-recordings she did? A daily, automated data pipeline with SQL analysis and a Tableau Public dashboard.

## How it works

1. `scrape_kworb.py` reads Taylor Swift's public kworb.net Spotify pages once a day.
2. A GitHub Actions workflow (`.github/workflows/daily-scrape.yml`) runs it on a
   schedule and commits a dated snapshot to `data/`.
3. `run_queries.py` runs the SQL in `sql/` with DuckDB and saves the results to `output/`.
4. `sync_sheets.py` copies the snapshots to a Google Sheet, which Tableau Public refreshes from daily.

## Data

| File | Grain |
| --- | --- |
| `data/song_snapshots.csv` | one row per song per day: total and daily Spotify streams |
| `data/album_snapshots.csv` | one row per album edition per day |
| `data/song_pairs.csv` | lookup: each original song, its Taylor's Version, and new vault songs |
| `output/*.csv` | results of the SQL queries, refreshed daily |

Stream figures are kworb.net's estimates built from Spotify's public counters.
The song list comes from the `taylor` R package by W. Jake Thompson.
