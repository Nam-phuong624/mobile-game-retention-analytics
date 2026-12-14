-- T01: Độ phủ của từng event theo platform (một số event chỉ có trên một hệ điều hành).
SELECT
  event_name,
  platform,
  COUNT(*) AS event_count,
  COUNT(DISTINCT user_pseudo_id) AS user_count
FROM `firebase-public-project.analytics_153293282.events_*`
GROUP BY event_name, platform
ORDER BY event_name, platform
