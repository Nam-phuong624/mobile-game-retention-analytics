-- T03: Level funnel chế độ Progressive cho user mới (có first_open).
-- Các bước lồng nhau: mỗi bước chỉ đếm user đã đạt mọi bước trước.
-- "Qua màn 1..k" = có level_complete ở đủ k màn từ 1 đến k (không tính thứ tự thời gian).
-- Tham số level được export ở nhiều kiểu (int/double/string) nên phải gộp cả ba.
WITH ev AS (
  SELECT
    user_pseudo_id,
    event_name,
    (SELECT COALESCE(value.int_value, CAST(value.double_value AS INT64), SAFE_CAST(value.string_value AS INT64))
     FROM UNNEST(event_params) WHERE key = 'level') AS level
  FROM `firebase-public-project.analytics_153293282.events_*`
  WHERE event_name IN ('first_open', 'level_start', 'level_complete')
),
per_user AS (
  SELECT
    user_pseudo_id,
    LOGICAL_OR(event_name = 'first_open') AS is_new,
    LOGICAL_OR(event_name = 'level_start' AND level = 1) AS started_1,
    COUNT(DISTINCT IF(event_name = 'level_complete' AND level BETWEEN 1 AND 1, level, NULL)) = 1 AS done_1,
    COUNT(DISTINCT IF(event_name = 'level_complete' AND level BETWEEN 1 AND 3, level, NULL)) = 3 AS done_3,
    COUNT(DISTINCT IF(event_name = 'level_complete' AND level BETWEEN 1 AND 5, level, NULL)) = 5 AS done_5,
    COUNT(DISTINCT IF(event_name = 'level_complete' AND level BETWEEN 1 AND 7, level, NULL)) = 7 AS done_7,
    COUNT(DISTINCT IF(event_name = 'level_complete' AND level BETWEEN 1 AND 10, level, NULL)) = 10 AS done_10
  FROM ev
  GROUP BY user_pseudo_id
),
steps AS (
  SELECT step_order, step_name, users
  FROM (
    SELECT
      COUNTIF(is_new) AS s1,
      COUNTIF(is_new AND started_1) AS s2,
      COUNTIF(is_new AND started_1 AND done_1) AS s3,
      COUNTIF(is_new AND started_1 AND done_3) AS s4,
      COUNTIF(is_new AND started_1 AND done_5) AS s5,
      COUNTIF(is_new AND started_1 AND done_7) AS s6,
      COUNTIF(is_new AND started_1 AND done_10) AS s7
    FROM per_user
  ),
  UNNEST([
    STRUCT(1 AS step_order, 'Mở app lần đầu' AS step_name, s1 AS users),
    STRUCT(2, 'Bắt đầu màn 1', s2),
    STRUCT(3, 'Qua màn 1', s3),
    STRUCT(4, 'Qua màn 1-3', s4),
    STRUCT(5, 'Qua màn 1-5', s5),
    STRUCT(6, 'Qua màn 1-7', s6),
    STRUCT(7, 'Qua màn 1-10', s7)
  ])
)
SELECT step_order, step_name, users
FROM steps
ORDER BY step_order
