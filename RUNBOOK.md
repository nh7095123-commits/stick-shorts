# Making one episode

One story a day, told in **3 parts**: the 7:41am run makes part 1, 11:41am part 2, 4:41pm part 3.
Each run makes exactly one part, uploads it as **private**, and stops. A human publishes it.

## 0. Which part is due?
Open the newest file in `stories/`. If it lists a part with no `episodes/` folder yet, make the **next** part of that story (step 2).
Otherwise write a new story (step 1). Make one part per run, even if more are missing.

## 1. Write a new story (part 1 runs only)
- Read every `stories/*.md` and `episodes/*/meta.json` `premise`. The new one must differ in situation, setting and joke, not a reskin.
- Write an **original** first-person story in the style of a Reddit story post. Never copy or retell a real post.
- Rotate the kind of story: roommates, work, family, neighbours, school, dating, pets, strangers, customer service.
- Nothing distressing, cruel, sexual, medical, legal or financial. No real people or brands. Not aimed at children.
- The story needs enough happening for three parts: a setup, an escalation, a twist and a payoff. Plan it all now.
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
- End parts 1 and 2 on a "PART K+1 SOON" card instead of a payoff card.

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
Write `meta.json` like episode 001: title (under 100 chars, includes `(Part K)`, ends `#shorts`), description in this shape: line 1 a one-sentence teaser in the narrator's voice; a blank line; a question that invites viewers to comment ("Would you have done the same?", "Who was wrong here?"); for part 1 "Part 2 drops later today 👀", for part 2 "Part 3 drops later today 👀", for part 3 "Catch parts 1 and 2 on the channel"; "New story every day on Petty Tales."; a blank line; 4 to 6 hashtags starting with #shorts #storytime, tags, `category_id` "23", one-line `premise`, `"story": "NNN-slug"`, `"part": K`, `video_id` null.

## 6. Publish the file and upload
- Commit the episode folder (not `out/`) and push to `main`.
- Windsor.ai `execute_action`, connector `youtube`, action `upload_video`, account `167352`, params:
  `video_url` = `https://raw.githubusercontent.com/nh7095123-commits/stick-shorts/main/episodes/NNN-slug-pK/short.mp4`,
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
