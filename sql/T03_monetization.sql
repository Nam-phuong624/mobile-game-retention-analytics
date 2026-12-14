-- T03: Mức độ tiếp cận kiếm tiền theo platform (toàn bộ 114 ngày, mọi user active).
-- Không tính doanh thu: price nhiều loại tiền và không có ad_impression.
SELECT
  platform,
  COUNT(DISTINCT user_pseudo_id) AS active_users,
  COUNT(DISTINCT IF(event_name = 'no_more_extra_steps', user_pseudo_id, NULL)) AS out_of_steps_users,
  COUNT(DISTINCT IF(event_name = 'use_extra_steps', user_pseudo_id, NULL)) AS extra_steps_users,
  COUNT(DISTINCT IF(event_name = 'ad_reward', user_pseudo_id, NULL)) AS ad_reward_users,
  COUNT(DISTINCT IF(event_name = 'in_app_purchase', user_pseudo_id, NULL)) AS iap_users,
  COUNTIF(event_name = 'in_app_purchase') AS iap_events
FROM `firebase-public-project.analytics_153293282.events_*`
GROUP BY platform
ORDER BY platform
