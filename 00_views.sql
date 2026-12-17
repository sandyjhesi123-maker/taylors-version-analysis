-- Run from the repo's top folder. DuckDB reads the CSVs directly.
CREATE OR REPLACE VIEW songs AS
SELECT * FROM read_csv_auto('data/song_snapshots.csv');

CREATE OR REPLACE VIEW albums AS
SELECT * FROM read_csv_auto('data/album_snapshots.csv');

CREATE OR REPLACE VIEW pairs AS
SELECT * FROM read_csv_auto('data/song_pairs.csv');

-- One row per paired song, version and day (kworb can list a song more than once).
CREATE OR REPLACE VIEW pair_streams AS
SELECT
    p.pair_id,
    p.album,
    p.pair_type,
    s.base_title,
    s.snapshot_date,
    CASE WHEN s.is_taylors_version THEN 'tv' ELSE 'original' END AS version,
    SUM(s.total_streams) AS total_streams,
    SUM(s.daily_streams) AS daily_streams
FROM songs s
JOIN pairs p ON p.base_title = s.base_title
GROUP BY ALL;
