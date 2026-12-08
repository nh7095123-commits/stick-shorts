# Making one episode

One story a day, told in **3 parts**: the 7:41am run makes part 1, 11:41am part 2, 4:41pm part 3.
Each run makes exactly one part, uploads it as **private**, and stops. A human publishes it.

## 0. Which part is due?
Go through `stories/*.md` from the **oldest** (lowest number) up. The first story that lists a part with no `episodes/` folder yet:
make its next missing part (step 2). Stories can be written ahead of time; finish the older one first.
Otherwise write a new story (step 1). Make one part per run, even if more are missing.
A story file can say some parts already exist elsewhere (a sequel whose Part 1 is an older episode): follow what it says.

## 1a. Check what's working (part 1 runs only)
- Windsor.ai `get_data`, connector `youtube`, fields `["video", "views", "engaged_views", "average_view_percentage", "likes", "comments", "shares", "subscribers_gained"]`, `date_preset` `"last_28dT"`.
  Match `video` to `video_id` in `episodes/*/meta.json` to get each part's story and `category`.
- Also Windsor.ai `get_data`, connector `tiktok_organic`, fields `["video_id", "video_caption", "video_create_datetime", "video_duration",
  "video_views_count", "video_likes", "video_comments", "video_shares", "video_favorites", "video_average_time_watched",
  "video_full_watched_rate", "video_new_followers"]`, `date_preset` `"last_28dT"`. Match TikTok videos to episodes by caption.
- Read the **Lessons** list in `ANALYTICS.md` and follow it. When the numbers show something new, add a lesson.
- Add a dated section at the top of `ANALYTICS.md`: a table per story (sum of its parts' views, engaged views, average view %, likes, comments, shares, subs gained),
  the best and worst category so far, and one line on what to try next. Keep it short; keep older sections below.
- Note: a new upload needs a day or two before its numbers mean much. Under ~10 public stories, treat the data as a hint, not a rule.

## 1b. Check what's popular
- Use web search for what kinds of story are trending right now on YouTube Shorts and TikTok storytime (themes and formats, e.g. "petty revenge", "entitled neighbour", "wedding drama").
  Take **themes only**. Never take a specific post, its plot, names or lines.
- Pick today's category: about 2 days in 3 from the best-performing categories in `ANALYTICS.md` (or a trending theme while there's too little data),
  1 day in 3 something new, so the channel keeps learning and doesn't repeat itself. Never the same category two days running.

## 1. Write a new story (part 1 runs only)
- Read every `stories/*.md` and `episodes/*/meta.json` `premise`. The new one must differ in situation, setting and joke, not a reskin.
- Use the category picked in 1b. Write it, and the trend it came from (if any), at the top of the story file.
- Write an **original** first-person story in the style of a Reddit story post. Never copy or retell a real post.
- Rotate the kind of story: roommates, work, family, neighbours, school, dating, pets, strangers, customer service.
- Nothing distressing, cruel, sexual, medical, legal or financial. No real people or brands. Not aimed at children.
- The story needs enough happening for three parts: a setup, an escalation, a twist and a payoff. Plan it all now.
- Make it unpredictable. Before writing, list the ending a viewer would guess after part 1, and do something else.
  Every part must turn at least once: a reveal, a reversal or a new fact that changes what the earlier part meant
  (example: the war over labels becomes a ROOM FOR RENT label, then a box with the narrator's name).
  The cliffhanger is a question the viewer can't answer yet ("what was in the box?"), never just "and then it got worse".
  The payoff lands in the last 3 seconds; nothing after it.
- Bring back a fan-favourite character (from the best story in `ANALYTICS.md`) about once a week, in a new situation.
- Split it into 3 parts of **35 to 50 seconds spoken** each (about 90 to 130 words). Each part must stand on its own:
  - Part 1: hook in the first line, ends on a cliffhanger.
  - Parts 2 and 3: open with a one-line recap ("So my neighbour had stolen my parking spot..."), then move the story on.
  - Parts 1 and 2 end on a cliffhanger; part 3 ends on the payoff.
- Save it as `stories/NNN-slug.md` (NNN = the next free episode number): title, one-line premise, the cast (names, shirt colours),
  the settings, then `## Part 1`, `## Part 2`, `## Part 3` with the full narration. Later runs read this file; do not rewrite it after part 1.

## 2. Build the episode
- Folder: `episodes/NNN-slug-pK/` (K = part number). Copy the previous part of this story if there is one, otherwise the most recent episode;
  delete its `short.mp4`, `voice/` and `out/`.
- In the new `make.py` set `TITLE` to the story title plus ` (PART K)`, and rewrite `SCENES` (spoken text, caption text) from this part's narration,
  and the `scene()` branches, plus any props it needs.
  Keep the cast's look and the settings the same across the 3 parts. Draw new scenes for each part: new moments, props, poses, camera moments.
  Reuse `fig`, `room`, `rays`, `label`, `bubble`, `pop`. Each story must look like its own piece, not the last one with new words.
- Update `pops()` to the moments things appear in the new scenes.
- Set `HOOK`: 1 or 2 short lines (under ~20 characters each) shown huge for the first 1.8 seconds, the most dramatic promise of this part
  ("EVERY LABEL HAD / MY NAME ON IT"). Write it as a curiosity gap the viewer needs answered, not a summary.
  The first scene must move from frame one: a character acting, things popping on.
  Never open on a still, dark or empty shot: on TikTok, people decide in about two seconds.
- End parts 1 and 2 on a "FOLLOW FOR PART K+1" card instead of a payoff card.
- End part 3 on a comment prompt card that asks viewers to pick a side or answer something ("WHAT SHOULD WE NAME THE CAT? 👇"), shown for the last 2 seconds.

## 3. Voice (Speko)
- `audio.synthesize` with the full script as one take:
  `{"text": ..., "intent": {"language": "en-US"}, "voice": "ufIE5LzEQaxC6o6nZyLw", "model": "eleven_flash_v2", "constraints": {"allowedProviders": {"tts": ["elevenlabs"]}}}`
  (ElevenLabs "Veda Sky", the channel's narrator, chosen by the owner; keep it the same every episode).
  If that returns 402, ElevenLabs is not unlocked: use `{"text": ..., "intent": {"language": "en-US", "optimizeFor": "accuracy"}}` and say so in step 7.
  Save the returned wav as `voice/full.wav`.
- `audio.transcribe` its download link with `word_timestamps: true`.
  Write `voice/words.json`: a list of `[start_ms, end_ms]`, **one per word of the caption text**, in order. If the transcript splits or joins words differently, merge or split timings so the count matches. `make.py` asserts this.

## 4. Render and check
- `python3 make.py preview`, then look at `out/preview.png`. Fix anything overlapping, cut off or empty.
  Every word, face and key prop must sit between the two blue lines (`SAFE` in `make.py`): that is all an iPhone Duo's squarer screen shows
  when the app fills it, and it also keeps clear of the Shorts/TikTok buttons at the top and bottom. Output stays 1080x1920 (9:16) for every other phone.
- `python3 make.py render --force`. Confirm `short.mp4` is under 60 seconds and has audio.

## 5. Metadata
Write `meta.json` like episode 001: title (under 100 chars, includes `(Part K)`, ends `#shorts`), description in this shape: line 1 a one-sentence teaser in the narrator's voice; a blank line; a question that invites viewers to comment ("Would you have done the same?", "Who was wrong here?"); for part 1 "Part 2 drops later today 👀", for part 2 "Part 3 drops later today 👀", for part 3 "Catch parts 1 and 2 on the channel"; "New story every day on Petty Tales."; a blank line; 4 to 6 hashtags starting with #shorts #storytime, tags, `category_id` "23", one-line `premise`, `"story": "NNN-slug"`, `"part": K`, `"category"` (from the story file), `video_id` null.

## 6. Publish the file and upload
- Commit the episode folder (not `out/`) and push to `main`.
- Windsor.ai `execute_action`, connector `youtube`, action `upload_video`, account `167352`, params:
  `video_url` = `https://raw.githubusercontent.com/nh7095123-commits/stick-shorts/main/episodes/NNN-slug-pK/short.mp4`,
  `title`, `description`, `tags`, `category_id`, `made_for_kids: false`, `privacy_status: "private"`.
  The repo must be public for that link to work.
- Put the returned video id in `meta.json`, commit, push.

If the upload fails because the link is not reachable, stop and tell the owner the repo must be public.
If it fails with Windsor's daily upload limit (the trial plan allows 1 YouTube upload a day, reset at midnight Pacific),
do not retry: in step 7 send the file with the exact title, description and tags so the owner can upload it in the YouTube app,
and say that more than one automatic upload a day needs a paid Windsor plan.

## 7. Tell the owner, then stop
Always send a push notification ("Petty Tales Part K is ready"), so the owner knows every video is ready. Then, in one go:
send `short.mp4` as a file (the TikTok copy), and one message with the title, the part number, the premise,
`https://studio.youtube.com/video/VIDEO_ID/edit`, and a TikTok caption ready to paste, written for TikTok and not the YouTube description (see "When the owner replies"),
asking them to watch it and reply in this chat "publish", "publish at <time>" or "skip".
On part 1 runs, add 2 or 3 lines from today's `ANALYTICS.md` section: the best story so far, total views this week, and why today's category was picked. Then end the run.
Never set a video public on your own.

## When the owner replies
- "publish": `update_video_details` with the video id and `privacy_status: "public"`.
- "publish at <time>": `update_video_details` with `publish_at` (ISO 8601, America/New_York). The video stays private until then.
- With either, remind them to post the TikTok copy (sent in step 7) at the same time as YouTube goes live, never several parts at once.
  TikTok caption format: the teaser line, the comment question, "Part K of 3", then 4 or 5 hashtags ending #storytime #fyp; under 300 characters.
  Write it fresh for TikTok; never paste the YouTube description (no #shorts, no "drops later today" or "on the channel" lines). See ANALYTICS Lesson 3.
  Windsor.ai cannot post to TikTok: TikTok refuses video links from GitHub.
- "skip": leave it private; add `"skipped": true` to `meta.json`, commit, push.
- Changes asked for: edit the episode, render, upload the new file as private, and ask again.

shortcut: videos live in git, about 3 MB each; past ~1 GB move them to release assets or delete uploaded ones.
