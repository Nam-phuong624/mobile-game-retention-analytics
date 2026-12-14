-- T03: Retention của user mới theo hành vi NGÀY CÀI (day 0). Quan hệ tương quan, không phải nhân quả.
-- User mới = user có first_open; ngày cài = event_date đầu tiên của first_open.
-- Ván = level_start / level_start_quickplay. Thắng = level_complete / level_complete_quickplay.
-- D1 / D7 = active đúng ngày +1 / +7, bỏ event hệ thống (app_remove, app_update, os_update, app_clear_data)
-- để việc gỡ app không bị tính là quay lại. Chỉ tính trên user đã đủ ngày quan sát.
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
    COUNTIF(e.d = n.install_date AND e.event_name = 'level_start') AS prog_starts,
    COUNTIF(e.d = n.install_date AND e.event_name = 'level_start_quickplay') AS quick_starts,
    COUNTIF(e.d = n.install_date
      AND e.event_name IN ('level_complete', 'level_complete_quickplay')) AS wins,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r1,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 7
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r7
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  GROUP BY n.user_pseudo_id, n.install_date
),
seg AS (
  SELECT
    install_date, r1, r7, max_d,
    [
      STRUCT('day0_wins' AS segment_type,
        CASE
          WHEN prog_starts + quick_starts = 0 THEN '1. Không bắt đầu ván'
          WHEN wins = 0 THEN '2. Có chơi, chưa thắng'
          WHEN wins <= 2 THEN '3. Thắng 1-2 ván'
          WHEN wins <= 9 THEN '4. Thắng 3-9 ván'
          ELSE '5. Thắng từ 10 ván'
        END AS segment),
      STRUCT('day0_mode' AS segment_type,
        CASE
          WHEN prog_starts > 0 AND quick_starts > 0 THEN 'Cả hai chế độ'
          WHEN prog_starts > 0 THEN 'Chỉ Progressive'
          WHEN quick_starts > 0 THEN 'Chỉ Quickplay'
          ELSE 'Không bắt đầu ván'
        END AS segment),
      STRUCT('all' AS segment_type, 'Tất cả user mới' AS segment)
    ] AS segments
  FROM per_user CROSS JOIN bounds
)
SELECT
  s.segment_type,
  s.segment,
  COUNT(*) AS users,
  COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)) AS d1_eligible_users,
  ROUND(SAFE_DIVIDE(COUNTIF(r1 AND install_date <= DATE_SUB(max_d, INTERVAL 1 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 1 DAY))), 4) AS d1_retention,
  COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)) AS d7_eligible_users,
  ROUND(SAFE_DIVIDE(COUNTIF(r7 AND install_date <= DATE_SUB(max_d, INTERVAL 7 DAY)),
                    COUNTIF(install_date <= DATE_SUB(max_d, INTERVAL 7 DAY))), 4) AS d7_retention
FROM seg, UNNEST(segments) AS s
GROUP BY s.segment_type, s.segment
ORDER BY s.segment_type, s.segment
