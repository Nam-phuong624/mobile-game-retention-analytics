-- T04: Kiểm tra nhiễu cho insight "thắng ngày đầu". So D1 giữa user CÓ và KHÔNG thắng,
-- trong cùng nhóm số ván đã bắt đầu ở ngày cài. Vẫn là tương quan, không phải nhân quả.
-- Định nghĩa user mới, ván, thắng, D1 giống sql/T03_activation_retention.sql.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT user_pseudo_id, MIN(d) AS install_date
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
bounds AS (SELECT MAX(d) AS max_d FROM ev),
per_user AS (
  SELECT
    n.user_pseudo_id,
    n.install_date,
    COUNTIF(e.d = n.install_date AND e.event_name IN ('level_start', 'level_start_quickplay')) AS games,
    COUNTIF(e.d = n.install_date AND e.event_name IN ('level_complete', 'level_complete_quickplay')) AS wins,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r1
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, n.install_date
)
SELECT
  CASE
    WHEN games = 1 THEN '1. 1 ván'
    WHEN games <= 3 THEN '2. 2-3 ván'
    WHEN games <= 9 THEN '3. 4-9 ván'
    ELSE '4. từ 10 ván'
  END AS games_bucket,
  IF(wins > 0, 'Có thắng', 'Không thắng') AS won_day0,
  COUNT(*) AS d1_eligible_users,
  ROUND(AVG(IF(r1, 1, 0)), 4) AS d1_retention
FROM per_user CROSS JOIN bounds
WHERE games > 0 AND install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)
GROUP BY games_bucket, won_day0
ORDER BY games_bucket, won_day0
