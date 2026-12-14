-- T03: DAU theo ngày và platform.
-- Định nghĩa: DAU = số user_pseudo_id khác nhau có ít nhất 1 event bất kỳ trong event_date
-- (event_date theo múi giờ của property).
SELECT
  FORMAT_DATE('%F', PARSE_DATE('%Y%m%d', event_date)) AS event_date,
  platform,
  COUNT(DISTINCT user_pseudo_id) AS dau
FROM `firebase-public-project.analytics_153293282.events_*`
GROUP BY event_date, platform
ORDER BY event_date, platform
