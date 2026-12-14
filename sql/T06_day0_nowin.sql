-- T06: User mới "có chơi, chưa thắng" ở ngày cài rời ván thế nào (toàn bộ cửa sổ dữ liệu).
-- Có chơi = có level_start hoặc level_start_quickplay; chưa thắng = không có level_complete(_quickplay).
-- had_fail           = từng thua ít nhất 1 ván (level_fail*).
-- reset_without_fail = chưa thua nhưng có chơi lại (level_reset* / level_retry*).
-- quit_mid_game      = không thua, không chơi lại, không có event kết thúc ván (level_end*).
-- Ba nhóm trên loại trừ nhau; phần còn lại là "khác".
WITH ev AS (
  SELECT user_pseudo_id, PARSE_DATE('%Y%m%d', event_date) AS d, event_name
  FROM `firebase-public-project.analytics_153293282.events_*`
),
new_users AS (
  SELECT user_pseudo_id, MIN(d) AS install_date
  FROM ev WHERE event_name = 'first_open'
  GROUP BY user_pseudo_id
),
day0 AS (
  SELECT
    n.user_pseudo_id,
    COUNTIF(e.event_name IN ('level_start', 'level_start_quickplay')) AS starts,
    COUNTIF(e.event_name IN ('level_complete', 'level_complete_quickplay')) AS wins,
    COUNTIF(e.event_name IN ('level_fail', 'level_fail_quickplay')) AS fails,
    COUNTIF(e.event_name IN ('level_end', 'level_end_quickplay')) AS ends,
    COUNTIF(e.event_name IN ('level_reset', 'level_reset_quickplay',
                             'level_retry', 'level_retry_quickplay')) AS resets
  FROM new_users AS n
  JOIN ev AS e ON e.user_pseudo_id = n.user_pseudo_id AND e.d = n.install_date
  GROUP BY n.user_pseudo_id
)
SELECT
  COUNT(*) AS played_no_win,
  COUNTIF(fails > 0) AS had_fail,
  COUNTIF(fails = 0 AND resets > 0) AS reset_without_fail,
  COUNTIF(fails = 0 AND resets = 0 AND ends = 0) AS quit_mid_game
FROM day0
WHERE starts > 0 AND wins = 0
