-- T01: Tham số (event_params.key) xuất hiện trong từng event.
-- n = số lần tham số được ghi kèm event.
SELECT
  event_name,
  p.key AS param_key,
  COUNT(*) AS n
FROM `firebase-public-project.analytics_153293282.events_*`,
  UNNEST(event_params) AS p
GROUP BY event_name, param_key
ORDER BY event_name, n DESC, param_key
