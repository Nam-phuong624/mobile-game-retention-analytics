-- T01: Số lượt và số user theo từng event (toàn bộ 114 ngày, cả 2 platform).
-- user_count = số user_pseudo_id khác nhau đã ghi nhận event đó ít nhất 1 lần.
SELECT
  event_name,
  COUNT(*) AS event_count,
  COUNT(DISTINCT user_pseudo_id) AS user_count
FROM `firebase-public-project.analytics_153293282.events_*`
GROUP BY event_name
ORDER BY event_count DESC, event_name
