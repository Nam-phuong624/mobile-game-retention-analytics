-- T06: Thua sớm có đi cùng D1 thấp không? User mới cài 2018-08-01..2018-09-30.
-- early_loss = có level_fail* ở ngày cài, trước khi bắt đầu ván thứ 4.
-- D1 = active đúng ngày +1, loại event hệ thống. Chỉ tính user có bắt đầu ít nhất 1 ván ở ngày cài.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name, event_timestamp AS ts
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT user_pseudo_id, MIN(d) AS install_date
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
starts AS (
  SELECT e.user_pseudo_id, ARRAY_AGG(e.ts ORDER BY e.ts LIMIT 4) AS first_starts
  FROM ev AS e JOIN new_users AS n USING (user_pseudo_id)
  WHERE e.d = n.install_date AND e.event_name IN ('level_start', 'level_start_quickplay')
  GROUP BY e.user_pseudo_id
),
per_user AS (
  SELECT
    n.user_pseudo_id,
    LOGICAL_OR(e.d = n.install_date AND e.event_name IN ('level_fail', 'level_fail_quickplay')
      AND (ARRAY_LENGTH(s.first_starts) < 4 OR e.ts < s.first_starts[SAFE_OFFSET(3)])) AS early_loss,
    LOGICAL_OR(DATE_DIFF(e.d, n.install_date, DAY) = 1
      AND e.event_name NOT IN ('app_remove', 'app_update', 'os_update', 'app_clear_data')) AS r1
  FROM new_users AS n
  JOIN ev AS e USING (user_pseudo_id)
  JOIN starts AS s USING (user_pseudo_id)
  WHERE n.install_date BETWEEN '2018-08-01' AND '2018-09-30'
  GROUP BY n.user_pseudo_id
)
SELECT
  IF(early_loss, 'Thua trong 3 ván đầu', 'Không thua trong 3 ván đầu') AS segment,
  COUNT(*) AS users,
  ROUND(AVG(IF(r1, 1, 0)), 4) AS d1_retention
FROM per_user
GROUP BY segment
ORDER BY segment
