-- Daily trend per album: streams gained by each version since the first
-- snapshot, and the TV share of that day's streams.
WITH daily AS (
    SELECT
        album,
        snapshot_date,
        SUM(total_streams) FILTER (WHERE version = 'original') AS original_total,
        SUM(total_streams) FILTER (WHERE version = 'tv')       AS tv_total,
        SUM(daily_streams) FILTER (WHERE version = 'original') AS original_daily,
        SUM(daily_streams) FILTER (WHERE version = 'tv')       AS tv_daily
    FROM pair_streams
    WHERE pair_type = 'pair'
    GROUP BY album, snapshot_date
)
SELECT
    album,
    snapshot_date,
    original_total - FIRST_VALUE(original_total) OVER w AS original_gained,
    tv_total       - FIRST_VALUE(tv_total)       OVER w AS tv_gained,
    ROUND(tv_daily / (tv_daily + original_daily), 3)   AS tv_share_today,
    ROUND(tv_daily / (tv_daily + original_daily)
        - LAG(tv_daily / (tv_daily + original_daily), 7) OVER w, 3) AS tv_share_change_7d
FROM daily
WINDOW w AS (PARTITION BY album ORDER BY snapshot_date)
ORDER BY album, snapshot_date;
