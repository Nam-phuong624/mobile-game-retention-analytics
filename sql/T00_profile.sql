-- T00: Hồ sơ dataset Flood-It! (GA4/Firebase export công khai, đã làm mờ).
-- event_date là chuỗi 'YYYYMMDD' theo múi giờ của property; đổi sang định dạng ISO.
SELECT
  COUNT(*) AS event_count,
  COUNT(DISTINCT user_pseudo_id) AS user_count,
  COUNT(DISTINCT event_date) AS day_count,
  FORMAT_DATE('%F', PARSE_DATE('%Y%m%d', MIN(event_date))) AS min_date,
  FORMAT_DATE('%F', PARSE_DATE('%Y%m%d', MAX(event_date))) AS max_date,
  ARRAY_AGG(DISTINCT platform IGNORE NULLS ORDER BY platform) AS platforms
FROM `firebase-public-project.analytics_153293282.events_*`
