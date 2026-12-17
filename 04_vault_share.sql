-- How much of each Taylor's Version album's streaming comes from vault songs.
WITH latest AS (
    SELECT * FROM pair_streams
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM pair_streams)
      AND version = 'tv'
)
SELECT
    album,
    SUM(daily_streams) FILTER (WHERE pair_type = 'vault (new song)') AS vault_daily,
    SUM(daily_streams) AS all_tv_daily,
    ROUND(SUM(daily_streams) FILTER (WHERE pair_type = 'vault (new song)') / SUM(daily_streams), 3) AS vault_share_today
FROM latest
GROUP BY album
ORDER BY vault_share_today DESC;
