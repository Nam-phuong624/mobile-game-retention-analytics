-- T01: Giá trị phổ biến nhất của các tham số mô tả hành vi (tối đa 8 giá trị mỗi cặp event/param).
-- Dùng để hiểu nghĩa của event, không dùng làm chỉ số.
WITH v AS (
  SELECT
    event_name,
    p.key AS param_key,
    COALESCE(
      p.value.string_value,
      CAST(p.value.int_value AS STRING),
      CAST(p.value.double_value AS STRING),
      CAST(p.value.float_value AS STRING)
    ) AS param_value,
    COUNT(*) AS n
  FROM `firebase-public-project.analytics_153293282.events_*`,
    UNNEST(event_params) AS p
  WHERE p.key IN ('type', 'value', 'item_name', 'virtual_currency_name', 'content_type', 'item_id',
                  'level', 'level_name', 'board', 'product_name', 'price', 'currency', 'fatal')
    AND event_name IN ('ad_reward', 'spend_virtual_currency', 'use_extra_steps', 'no_more_extra_steps',
                       'select_content', 'level_start', 'level_start_quickplay', 'completed_5_levels',
                       'in_app_purchase', 'app_exception')
  GROUP BY event_name, param_key, param_value
)
SELECT event_name, param_key, param_value, n
FROM v
QUALIFY ROW_NUMBER() OVER (PARTITION BY event_name, param_key ORDER BY n DESC, param_value) <= 8
ORDER BY event_name, param_key, n DESC, param_value
