-- T03: Độ khó từng màn ở chế độ Progressive (toàn bộ user, 114 ngày).
-- users_start    = user có level_start ở màn L
-- users_complete = user vừa bắt đầu vừa qua được màn L (level_complete)
-- pass_rate      = users_complete / users_start
-- starts, fails  = số lượt (event), không phải số user
-- Tham số level được export ở nhiều kiểu (int/double/string) nên phải gộp cả ba.
WITH e AS (
  SELECT
    user_pseudo_id,
    event_name,
    (SELECT COALESCE(value.int_value, CAST(value.double_value AS INT64), SAFE_CAST(value.string_value AS INT64))
     FROM UNNEST(event_params) WHERE key = 'level') AS level
  FROM `firebase-public-project.analytics_153293282.events_*`
  WHERE event_name IN ('level_start', 'level_complete', 'level_fail')
),
per_user AS (
  SELECT
    level,
    user_pseudo_id,
    COUNTIF(event_name = 'level_start') AS starts,
    COUNTIF(event_name = 'level_complete') AS completes,
    COUNTIF(event_name = 'level_fail') AS fails
  FROM e
  WHERE level IS NOT NULL
  GROUP BY level, user_pseudo_id
)
SELECT
  level,
  COUNTIF(starts > 0) AS users_start,
  COUNTIF(starts > 0 AND completes > 0) AS users_complete,
  ROUND(SAFE_DIVIDE(COUNTIF(starts > 0 AND completes > 0), COUNTIF(starts > 0)), 4) AS pass_rate,
  SUM(starts) AS starts,
  SUM(fails) AS fails
FROM per_user
GROUP BY level
ORDER BY level
