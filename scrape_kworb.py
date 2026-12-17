"""
Daily kworb.net snapshot of Taylor Swift's Spotify streams.

Run once a day (GitHub Actions does this for you). Each run reads two public
kworb pages and appends one dated snapshot to:
  data/song_snapshots.csv   one row per song per day
  data/album_snapshots.csv  one row per album edition per day

The snapshot date is kworb's own "Last updated" date, so running twice on the
same day adds nothing. If the page layout changes, the script stops with an
error instead of saving bad data.
"""

import csv
import datetime as dt
import re
import sys
import time
import unicodedata
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ARTIST_ID = "06HL4z0CvFAxyc27GXpf02"  # Taylor Swift's Spotify artist ID
PAGES = {
    "songs": f"https://kworb.net/spotify/artist/{ARTIST_ID}_songs.html",
    "albums": f"https://kworb.net/spotify/artist/{ARTIST_ID}_albums.html",
}
DATA = Path(__file__).resolve().parent / "data"
HEADERS = {"User-Agent": "taylors-version-portfolio-scraper/1.0 (one request per page per day)"}
MIN_ROWS = {"songs": 200, "albums": 20}  # sanity check: far fewer rows means the layout changed

SONG_FIELDS = ["snapshot_date", "scraped_at_utc", "spotify_track_id", "title", "base_title",
               "is_taylors_version", "is_feature", "total_streams", "daily_streams"]
ALBUM_FIELDS = ["snapshot_date", "scraped_at_utc", "spotify_album_id", "album_title",
                "is_taylors_version", "total_streams", "daily_streams"]


def base_title(title):
    """'Love Story (Taylor's Version)' -> 'love story'. Used to pair originals with re-recordings."""
    t = unicodedata.normalize("NFKC", title).replace("’", "'")
    t = re.sub(r"\s*[\(\[](taylor's version|from the vault)[\)\]]", "", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip().casefold()


def is_tv(title):
    return "taylor's version" in title.replace("’", "'").casefold()


def to_int(text):
    digits = re.sub(r"[^\d-]", "", text or "")
    return int(digits) if digits not in ("", "-") else None


def fetch(url):
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200:
                r.encoding = "utf-8"
                return r.text
            print(f"{url} returned {r.status_code}")
        except requests.RequestException as e:
            print(f"{url} failed: {e}")
        time.sleep(30 * (attempt + 1))
    sys.exit(f"Could not download {url}")


def parse(html, first_header):
    soup = BeautifulSoup(html, "html.parser")
    m = re.search(r"Last updated:\s*(\d{4})/(\d{2})/(\d{2})", soup.get_text(" "))
    if not m:
        sys.exit("No 'Last updated' date found; kworb's layout may have changed.")
    snapshot = dt.date(*map(int, m.groups())).isoformat()

    for table in soup.find_all("table"):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        if headers[:3] == [first_header, "Streams", "Daily"]:
            break
    else:
        sys.exit(f"No table with columns '{first_header} | Streams | Daily'; kworb's layout may have changed.")

    rows = []
    for tr in table.find_all("tr"):
        cells = tr.find_all("td")
        link = tr.find("a", href=True)
        if len(cells) < 3 or not link:
            continue
        rows.append({
            "id": link["href"].rstrip("/").split("/")[-1].split("?")[0],
            "title": link.get_text(strip=True),
            "is_feature": cells[0].get_text(strip=True).startswith("*"),
            "total": to_int(cells[1].get_text()),
            "daily": to_int(cells[2].get_text()),
        })
    return snapshot, rows


def already_saved(path, snapshot):
    if not path.exists():
        return False
    with path.open(newline="", encoding="utf-8") as f:
        return any(row["snapshot_date"] == snapshot for row in csv.DictReader(f))


def append(path, fields, records):
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerows(records)


def main():
    DATA.mkdir(exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for kind, url in PAGES.items():
        snapshot, rows = parse(fetch(url), "Song Title" if kind == "songs" else "Album Title")
        if len(rows) < MIN_ROWS[kind]:
            sys.exit(f"Only {len(rows)} {kind} rows parsed; expected at least {MIN_ROWS[kind]}. Not saving.")
        path = DATA / f"{kind[:-1]}_snapshots.csv"
        if already_saved(path, snapshot):
            print(f"{kind}: snapshot {snapshot} already saved, nothing to add")
            continue
        if kind == "songs":
            records = [{"snapshot_date": snapshot, "scraped_at_utc": now, "spotify_track_id": r["id"],
                        "title": r["title"], "base_title": base_title(r["title"]),
                        "is_taylors_version": is_tv(r["title"]), "is_feature": r["is_feature"],
                        "total_streams": r["total"], "daily_streams": r["daily"]} for r in rows]
            append(path, SONG_FIELDS, records)
        else:
            records = [{"snapshot_date": snapshot, "scraped_at_utc": now, "spotify_album_id": r["id"],
                        "album_title": r["title"], "is_taylors_version": is_tv(r["title"]),
                        "total_streams": r["total"], "daily_streams": r["daily"]} for r in rows]
            append(path, ALBUM_FIELDS, records)
        print(f"{kind}: saved {len(records)} rows for {snapshot}")
        time.sleep(5)  # be gentle between the two pages


if __name__ == "__main__":
    main()
