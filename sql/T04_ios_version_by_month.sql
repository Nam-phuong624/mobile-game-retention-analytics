-- T04: So D1 giữa các version iOS trong CÙNG tháng cài, để tách ảnh hưởng của version và của thời gian.
-- User mới = user có first_open; version và platform tại first_open đầu tiên.
-- D1 = active đúng ngày +1, chỉ tính user đã đủ 1 ngày quan sát.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name, event_timestamp, platform,
         app_info.version AS app_version
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT
    user_pseudo_id,
    MIN(d) AS install_date,
    ARRAY_AGG(STRUCT(platform, app_version) ORDER BY event_timestamp LIMIT 1)[OFFSET(0)] AS f
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
bounds AS (SELECT MAX(d) AS max_d FROM ev),
per_user AS (
  SELECT
    n.user_pseudo_id, n.f.app_version AS app_version, n.install_date,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1) AS r1
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  WHERE n.f.platform = 'IOS'
  GROUP BY n.user_pseudo_id, app_version, n.install_date
)
SELECT
  FORMAT_DATE('%Y-%m', install_date) AS install_month,
  app_version,
  COUNT(*) AS users,
  ROUND(AVG(IF(r1, 1, 0)), 4) AS d1_retention
FROM per_user CROSS JOIN bounds
WHERE install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)
GROUP BY install_month, app_version
HAVING users >= 30
ORDER BY install_month, app_version
