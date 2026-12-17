"""Run every query in sql/ with DuckDB and save each result to output/<name>.csv."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"


def main():
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET file_search_path = '{ROOT}'")
    files = sorted((ROOT / "sql").glob("*.sql"))
    con.execute(files[0].read_text())  # 00_views.sql sets up the views
    for f in files[1:]:
        df = con.execute(f.read_text()).df()
        df.to_csv(OUT / f"{f.stem}.csv", index=False)
        print(f"{f.name}: {len(df)} rows -> output/{f.stem}.csv")


if __name__ == "__main__":
    main()
