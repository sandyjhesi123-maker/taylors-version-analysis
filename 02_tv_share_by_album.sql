-- TV share by album on the latest day: the headline number.
WITH latest AS (
    SELECT * FROM pair_streams
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM pair_streams)
      AND pair_type = 'pair'
)
SELECT
    album,
    COUNT(DISTINCT base_title) AS songs,
    SUM(total_streams) FILTER (WHERE version = 'original') AS original_total,
    SUM(total_streams) FILTER (WHERE version = 'tv')       AS tv_total,
    ROUND(SUM(total_streams) FILTER (WHERE version = 'tv') / SUM(total_streams), 3) AS tv_share_lifetime,
    ROUND(SUM(daily_streams) FILTER (WHERE version = 'tv') / SUM(daily_streams), 3) AS tv_share_today
FROM latest
GROUP BY album
ORDER BY tv_share_today DESC;
