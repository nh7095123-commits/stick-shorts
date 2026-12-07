# Making one episode

Each scheduled run makes exactly one new episode, uploads it as **private**, and stops. A human publishes it.

## 1. Pick a new story
- Read every `episodes/*/meta.json` `premise`. The new one must be different in situation, setting and joke, not a reskin.
- Write an **original** first-person story in the style of a Reddit story post. Never copy or retell a real post.
- Rotate the kind of story: roommates, work, family, neighbours, school, dating, pets, strangers, customer service.
- Nothing distressing, cruel, sexual, medical, legal or financial. No real people or brands. Not aimed at children.
- 20 to 45 seconds spoken. A clear hook in the first line, a payoff at the end.

## 2. Build the episode
- Copy the most recent episode folder to `episodes/NNN-slug/`; delete its `short.mp4`, `voice/` and `out/`.
- In the new `make.py` rewrite `TITLE`, `SCENES` (spoken text, caption text) and the `scene()` branches, plus any props it needs.
  Draw new scenes for this story: new rooms, props, poses, colours, camera moments. Reuse `fig`, `room`, `rays`, `label`, `bubble`, `pop`.
  Each episode must look like its own piece, not the last one with new words.
- Update `pops()` to the moments things appear in the new scenes.

## 3. Voice (Speko)
- `audio.synthesize` with the full script as one take:
  `{"text": ..., "intent": {"language": "en-US"}, "voice": "RF3HDoxDr6x5xY9QUrX9", "model": "eleven_flash_v2", "constraints": {"allowedProviders": {"tts": ["elevenlabs"]}}}`
  (ElevenLabs "Alex - Down-to-Earth & Friendly", the channel's narrator; keep it the same every episode).
  If that returns 402, ElevenLabs is not unlocked: use `{"text": ..., "intent": {"language": "en-US", "optimizeFor": "accuracy"}}` and say so in step 7.
  Save the returned wav as `voice/full.wav`.
- `audio.transcribe` its download link with `word_timestamps: true`.
  Write `voice/words.json`: a list of `[start_ms, end_ms]`, **one per word of the caption text**, in order. If the transcript splits or joins words differently, merge or split timings so the count matches. `make.py` asserts this.

## 4. Render and check
- `python3 make.py preview`, then look at `out/preview.png`. Fix anything overlapping, cut off or empty.
- `python3 make.py render --force`. Confirm `short.mp4` is under 60 seconds and has audio.

## 5. Metadata
Write `meta.json` like episode 001: title (under 100 chars, ends `#shorts`), description (says the story is original and the narration AI-generated), tags, `category_id` "23", one-line `premise`, `video_id` null.

## 6. Publish the file and upload
- Commit the episode folder (not `out/`) and push to `main`.
- Windsor.ai `execute_action`, connector `youtube`, action `upload_video`, account `167352`, params:
  `video_url` = `https://raw.githubusercontent.com/nh7095123-commits/stick-shorts/main/episodes/NNN-slug/short.mp4`,
  `title`, `description`, `tags`, `category_id`, `made_for_kids: false`, `privacy_status: "private"`.
  The repo must be public for that link to work.
- Put the returned video id in `meta.json`, commit, push.

If the upload fails because the link is not reachable, stop and tell the owner the repo must be public.

## 7. Tell the owner, then stop
Send a push notification and one message: the title, the premise, and `https://studio.youtube.com/video/VIDEO_ID/edit`,
asking them to watch it and reply in this chat "publish", "publish at <time>" or "skip". Then end the run.
Never set a video public on your own.

## When the owner replies
- "publish": `update_video_details` with the video id and `privacy_status: "public"`.
- "publish at <time>": `update_video_details` with `publish_at` (ISO 8601, America/New_York). The video stays private until then.
- "skip": leave it private; add `"skipped": true` to `meta.json`, commit, push.
- Changes asked for: edit the episode, render, upload the new file as private, and ask again.

shortcut: videos live in git, about 3 MB each; past ~1 GB move them to release assets or delete uploaded ones.
