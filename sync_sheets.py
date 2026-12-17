"""
Copy the kworb snapshots and the song-pair table into a Google Sheet,
so Tableau Public can refresh the dashboard from it every day.

Needs two settings (GitHub secrets in the workflow, Colab secrets for testing):
  GOOGLE_SERVICE_ACCOUNT_JSON  the whole JSON key of a Google service account
  SHEET_ID                     the ID from the sheet's URL: docs.google.com/spreadsheets/d/<SHEET_ID>/edit

The sheet must be shared with the service account's email as an Editor.
Only snapshot dates that aren't in the sheet yet are added, so it is safe to
re-run and it backfills any days it missed. Without the settings, or with
--dry-run, it only prints what it would upload.
"""

import csv
import json
import os
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
TABS = {  # sheet tab -> (csv file, append by snapshot date?)
    "song_snapshots": ("song_snapshots.csv", True),
    "album_snapshots": ("album_snapshots.csv", True),
    "song_pairs": ("song_pairs.csv", False),
}
INT_COLS = {"total_streams", "daily_streams", "pair_id", "tv_track_no"}
BOOL_COLS = {"is_taylors_version", "is_feature"}


def typed(row):
    """CSV text -> numbers and booleans, so Tableau sees the right types."""
    out = []
    for col, val in row.items():
        if col in INT_COLS and val not in ("", None):
            out.append(int(float(val)))
        elif col in BOOL_COLS:
            out.append(val == "True")
        else:
            out.append(val or "")
    return out


def read_csv(name):
    path = DATA / name
    if not path.exists():
        return [], []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        return reader.fieldnames, rows


def connect():
    key = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    sheet_id = os.environ.get("SHEET_ID")
    if not key or not sheet_id:
        return None
    import gspread
    gc = gspread.service_account_from_dict(json.loads(key))
    return gc.open_by_key(sheet_id)


def tab(book, title, cols):
    import gspread
    try:
        return book.worksheet(title)
    except gspread.WorksheetNotFound:
        return book.add_worksheet(title=title, rows=1000, cols=cols)


def main():
    dry = "--dry-run" in sys.argv
    book = None if dry else connect()
    if book is None:
        print("No Google settings found (or --dry-run): showing what would be uploaded.")

    for title, (csv_name, by_date) in TABS.items():
        fields, rows = read_csv(csv_name)
        if not rows:
            print(f"{title}: no data yet")
            continue
        if book is None:
            dates = sorted({r["snapshot_date"] for r in rows}) if by_date else []
            print(f"{title}: {len(rows)} rows" + (f" across {len(dates)} snapshot dates" if by_date else ""))
            continue

        ws = tab(book, title, len(fields))
        if not by_date:
            ws.clear()
            ws.update([fields] + [typed(r) for r in rows], value_input_option="RAW")
            print(f"{title}: replaced with {len(rows)} rows")
            continue

        existing = ws.get_all_values()
        if not existing:
            ws.update([fields], value_input_option="RAW")
            have = set()
        else:
            have = {r[0] for r in existing[1:] if r}
        new = [typed(r) for r in rows if r["snapshot_date"] not in have]
        if new:
            ws.append_rows(new, value_input_option="RAW")
        print(f"{title}: added {len(new)} rows ({len(have)} dates were already there)")


if __name__ == "__main__":
    main()
