-- T03: So sánh retention user mới giữa Android và iOS.
-- User mới = user có first_open; platform và ngày cài lấy tại first_open đầu tiên.
-- d1_retention / d7_retention: active (event bất kỳ) đúng ngày +1 / +7, chỉ tính trên user đã đủ ngày quan sát.
-- *_in_app: kiểm tra độ nhạy, bỏ các event không phải do chơi (app_remove, app_update, os_update, app_clear_data).
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name, event_timestamp, platform
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT
    user_pseudo_id,
    MIN(d) AS install_date,
    ARRAY_AGG(platform ORDER BY event_timestamp LIMIT 1)[OFFSET(0)] AS platform
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
bounds AS (SELECT MAX(d) AS max_d FROM ev),
per_user AS (
  SELECT
    n.user_pseudo_id, n.platform, n.install_date,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1) AS r1,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 7) AS r7,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r1_app,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 7
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r7_app
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, n.platform, n.install_date
)
SELECT
  platform,
  COUNT(*) AS users,
  ROUND(SAFE_DIVIDE(COUNTIF(r1 AND install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY))), 4) AS d1_retention,
  ROUND(SAFE_DIVIDE(COUNTIF(r7 AND install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY))), 4) AS d7_retention,
  ROUND(SAFE_DIVIDE(COUNTIF(r1_app AND install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY))), 4) AS d1_retention_in_app,
  ROUND(SAFE_DIVIDE(COUNTIF(r7_app AND install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY))), 4) AS d7_retention_in_app,
  COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)) AS d1_eligible_users,
  COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)) AS d7_eligible_users
FROM per_user CROSS JOIN bounds
GROUP BY platform
ORDER BY platform
