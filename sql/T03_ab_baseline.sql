-- T03 (bổ sung khi làm T06): baseline cho kế hoạch A/B test, theo cohort ngày cài.
-- User mới = user có first_open; cohort_date = event_date đầu tiên của first_open.
-- d1_retention = active đúng ngày +1, LOẠI event hệ thống (app_remove, app_update, os_update, app_clear_data).
-- Để trống khi ngày +1 nằm sau ngày cuối của dữ liệu.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT user_pseudo_id, MIN(d) AS cohort_date
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
bounds AS (SELECT MAX(d) AS max_d FROM ev),
per_user AS (
  SELECT
    n.user_pseudo_id,
    n.cohort_date,
    LOGICAL_OR(DATE_DIFF(e.d, n.cohort_date, DAY) = 1
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r1
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, n.cohort_date
)
SELECT
  FORMAT_DATE('%F', cohort_date) AS cohort_date,
  COUNT(*) AS cohort_size,
  IF(DATE_ADD(cohort_date, INTERVAL 1 DAY) <= ANY_VALUE(max_d), ROUND(AVG(IF(r1, 1, 0)), 4), NULL) AS d1_retention
FROM per_user CROSS JOIN bounds
GROUP BY per_user.cohort_date
ORDER BY cohort_date
