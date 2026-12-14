-- T03: North Star theo tuần (tuần bắt đầu thứ Hai).
-- wau = user active trong tuần; wwp = user thắng >= 1 ván (level_complete hoặc level_complete_quickplay).
-- days_with_data < 7 là tuần thiếu ngày (đầu/cuối dữ liệu), không dùng để so xu hướng.
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name
  FROM `firebase-public-project.analytics_153293282.events_*`
)
SELECT
  FORMAT_DATE('%F', DATE_TRUNC(d, WEEK(MONDAY))) AS week_start,
  COUNT(DISTINCT d) AS days_with_data,
  COUNT(DISTINCT user_pseudo_id) AS wau,
  COUNT(DISTINCT IF(event_name IN ('level_complete', 'level_complete_quickplay'), user_pseudo_id, NULL)) AS wwp
FROM ev
GROUP BY week_start
ORDER BY week_start
