-- Each original next to its Taylor's Version on the latest day,
-- with the TV share of lifetime and of today's streams.
WITH latest AS (
    SELECT * FROM pair_streams
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM pair_streams)
      AND pair_type = 'pair'
)
SELECT
    album,
    base_title AS song,
    SUM(total_streams) FILTER (WHERE version = 'original') AS original_total,
    SUM(total_streams) FILTER (WHERE version = 'tv')       AS tv_total,
    ROUND(SUM(total_streams) FILTER (WHERE version = 'tv') / SUM(total_streams), 3) AS tv_share_lifetime,
    SUM(daily_streams) FILTER (WHERE version = 'original') AS original_daily,
    SUM(daily_streams) FILTER (WHERE version = 'tv')       AS tv_daily,
    ROUND(SUM(daily_streams) FILTER (WHERE version = 'tv') / SUM(daily_streams), 3) AS tv_share_today
FROM latest
GROUP BY album, base_title
HAVING COUNT(DISTINCT version) = 2      -- both versions found on kworb
ORDER BY tv_share_today DESC;
