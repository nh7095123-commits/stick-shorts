# Nightly review

Runs once a day, after the day's parts are out. It studies the numbers and improves the rules; it never makes, uploads or publishes videos.

## 1. Pull the numbers
- YouTube: Windsor.ai `get_data`, connector `youtube`, fields `["video", "views", "engaged_views", "average_view_percentage", "likes", "comments", "shares", "subscribers_gained"]`, `date_preset` `"last_28dT"`.
- TikTok: Windsor.ai `get_data`, connector `tiktok_organic`, fields `["video_id", "video_caption", "video_create_datetime", "video_duration", "video_views_count", "video_likes", "video_comments", "video_shares", "video_favorites", "video_average_time_watched", "video_full_watched_rate", "video_new_followers"]`, `date_preset` `"last_28dT"`.
- For the newest 3 TikTok videos, also `video_id`, `video_view_retention_second`, `video_view_retention_percentage` (filter `video_id` eq each id) to see the second where most viewers leave.
- Match videos to episodes: YouTube by `video_id` in `episodes/*/meta.json`, TikTok by caption.

## 2. Find what to change
Compare videos on: average watch time as a share of length, full-watch rate, likes and comments per 100 views, follows and subscribers gained.
Look at what the best and worst share: category, opening scene, hook wording, length, pacing, ending, title, posting time.
Look at the drop-off second in each retention curve and what is on screen there.

Rules for changing rules:
- A new lesson needs a pattern in at least 3 videos, or one very large gap (2x or more) on a metric. Otherwise note it under "Watching" instead.
- Change one or two things at a time, so the next days show what worked.
- Never chase a trend into anything the RUNBOOK forbids (copied stories, distressing content, realistic fakes).

## 3. Write it down
- Add a dated section at the top of `ANALYTICS.md` (below the Lessons): a table of every video's numbers today, the best and worst, and what you think explains it.
- Update the **Lessons** list (add, sharpen or retire lessons) and keep a short **Watching** list of hunches still waiting for data.
- If a lesson needs a change to how episodes are made, edit `RUNBOOK.md` (and the newest episode's `make.py` if the change is in the drawing or timing code) so tomorrow's runs pick it up.
- Commit and push to `main`.

## 4. Report
Send a push notification ("Petty Tales nightly review") and a short message: today's views on YouTube and TikTok, the best video and why,
the one or two changes made for tomorrow, and anything the owner should do (reply to comments, post a missing TikTok part).
