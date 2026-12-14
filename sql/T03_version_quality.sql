-- T03: Chất lượng theo version cài đặt (version và platform tại first_open).
-- users          = user mới (first_open) của version đó.
-- d1_retention   = active đúng ngày +1, trên user đã đủ 1 ngày quan sát.
-- uninstall_rate = user có app_remove trong ngày 0..7, trên user đã đủ 7 ngày quan sát.
--                  Chỉ Android; iOS không có app_remove nên để trống.
-- crash_rate     = user có app_exception trong ngày 0..7, cùng mẫu đủ 7 ngày.
-- Chỉ giữ version có >= 30 user mới để tránh tỷ lệ nhiễu.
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
    n.user_pseudo_id, n.f.platform AS platform, n.f.app_version AS app_version, n.install_date,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1) AS r1,
    LOGICAL_OR(e.event_name = 'app_remove' AND DATE_DIFF(e.d, n.install_date, DAY) BETWEEN 0 AND 7) AS removed,
    LOGICAL_OR(e.event_name = 'app_exception' AND DATE_DIFF(e.d, n.install_date, DAY) BETWEEN 0 AND 7) AS crashed
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, platform, app_version, n.install_date
)
SELECT
  app_version,
  platform,
  COUNT(*) AS users,
  ROUND(SAFE_DIVIDE(COUNTIF(r1 AND install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY))), 4) AS d1_retention,
  IF(platform = 'ANDROID',
     ROUND(SAFE_DIVIDE(COUNTIF(removed AND install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)),
                       COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY))), 4),
     NULL) AS uninstall_rate,
  ROUND(SAFE_DIVIDE(COUNTIF(crashed AND install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY))), 4) AS crash_rate,
  COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)) AS d7_eligible_users,
  FORMAT_DATE('%F', MIN(install_date)) AS first_install_date,
  FORMAT_DATE('%F', MAX(install_date)) AS last_install_date
FROM per_user CROSS JOIN bounds
GROUP BY app_version, platform
HAVING users >= 30
ORDER BY platform, first_install_date, app_version
