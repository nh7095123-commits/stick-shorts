# Review (midday and midnight)

Runs twice a day, at noon and midnight Eastern. It studies the numbers and improves the rules; it never makes, uploads or publishes videos.
At most one or two rule changes per day across both runs: read today's earlier section in `ANALYTICS.md` first, and if the other run already changed a rule, only add numbers and "Watching" notes.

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

## 3b. Full-story cut (only for a hit)
Once a story has all 3 parts posted, check whether it is a hit: its parts' combined TikTok views are the highest of any finished story
in the last 7 days **and** its Part 1 beat the channel's median TikTok views. Paid views don't count (see Lesson 0). At most one cut a night,
and never the same story twice (`fullcut` in its parts' `meta.json` marks it done).
- Join the parts in order (Part 1 may be an older episode folder, as the story file says):
  `printf "file '%s'\n" P1/short.mp4 P2/short.mp4 P3/short.mp4 > /tmp/list.txt && ffmpeg -f concat -safe 0 -i /tmp/list.txt -c copy fullcut.mp4`
  (if that fails because the parts were encoded differently, use `-c:v libx264 -crf 18 -preset veryfast -c:a aac -b:a 160k` instead of `-c copy`).
  Save it as `episodes/<story>-full/short.mp4`, check it is over 60 seconds and plays all three parts, commit and push.
- This is for TikTok only, to pin on the profile (TikTok's Creator Rewards only pay on videos over 1 minute). Do not post it anywhere:
  send the owner the file with a caption ("FULL STORY: <title> 🍿", the comment question, 4 or 5 hashtags ending #storytime #fyp)
  and ask them to post it on TikTok and pin it in place of the oldest pin (TikTok allows 3 pins).
- Log it in `ANALYTICS.md` so later reviews can compare full cuts with single parts.

## 4. Report
Send a push notification ("Plot Twist Comics midday review" or "Plot Twist Comics midnight review") and a short message: views on YouTube and TikTok and the change since the last review, the best video and why,
the one or two changes made for tomorrow, and anything the owner should do (reply to comments, post a missing TikTok part).

## 5. Other channels (owner, 2026-12-15): college football and Reading Room
- Run `get_connectors` first. Petty Tales is the story channel above; any other YouTube or TikTok account is one of these two.
  Football = name mentions football / CFB / the cfb channel; Reading Room = name mentions reading / study / background. If unsure, list the name in the report and skip it.
- For each one, pull the same fields as step 1, passing `accounts` = that account's id (and pass the Petty Tales id in step 1 so channels never mix).
- Keep each channel's notes apart: `cfb/ANALYTICS.md` for football, `reading/ANALYTICS.md` for Reading Room (create the file on first data).
  Same layout: a dated table per review, best and worst, Lessons, Watching. Petty Tales lessons never apply to them, or theirs to it.
- The owner makes these videos outside this repo (football in ChatGPT, Reading Room from a mix of tools), so nothing here builds them and the `cfb/` engine
  is not what's posted. Write each channel's lessons as plain advice the owner can paste into ChatGPT or follow by hand, in a "Try next" list at the top of
  its ANALYTICS.md (at most 1-2 new items a day per channel), and put them in the report. Don't edit `cfb/README.md`, RUNBOOK.md or any make.py for them.
- If an account isn't connected yet, say so in one line of the report (connect at onboard.windsor.ai: YouTube needs the channel's Brand Account).
- Add one line per channel to the report: views on each platform and the change since the last review, the best video and why.

## Look check (every night)
Pull 6 frames from each video that went out today (`episodes/*/short.mp4` whose post time was today) and check them against the list in
RUNBOOK step 4b. Anything that slipped through: fix the engine or the runbook so it can't happen again, and name it in the owner report.
Don't edit or re-upload a video that's already published.

