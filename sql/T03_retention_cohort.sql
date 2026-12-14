-- T03: Retention theo cohort ngày cài.
-- User mới    = user có event first_open trong cửa sổ dữ liệu.
-- cohort_date = event_date đầu tiên của first_open.
-- D1 / D7     = tỷ lệ user của cohort có event bất kỳ vào đúng ngày cohort_date + 1 / + 7.
-- Để trống (NULL) khi ngày cần quan sát nằm sau ngày cuối của dữ liệu.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT user_pseudo_id, MIN(d) AS cohort_date
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
active AS (SELECT DISTINCT user_pseudo_id, d FROM ev),
bounds AS (SELECT MAX(d) AS max_d FROM ev),
per_user AS (
  SELECT
    n.user_pseudo_id,
    n.cohort_date,
    LOGICAL_OR(DATE_DIFF(a.d, n.cohort_date, DAY) = 1) AS r1,
    LOGICAL_OR(DATE_DIFF(a.d, n.cohort_date, DAY) = 7) AS r7
  FROM new_users AS n
  JOIN active AS a USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, n.cohort_date
)
SELECT
  FORMAT_DATE('%F', cohort_date) AS cohort_date,
  COUNT(*) AS cohort_size,
  IF(DATE_ADD(cohort_date, INTERVAL 1 DAY) <= ANY_VALUE(max_d), ROUND(AVG(IF(r1, 1, 0)), 4), NULL) AS d1_retention,
  IF(DATE_ADD(cohort_date, INTERVAL 7 DAY) <= ANY_VALUE(max_d), ROUND(AVG(IF(r7, 1, 0)), 4), NULL) AS d7_retention
FROM per_user CROSS JOIN bounds
GROUP BY per_user.cohort_date
ORDER BY cohort_date
