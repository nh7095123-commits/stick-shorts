# Making one episode

Channel name (from 2026-12-09): **Plot Twist Comics** (was Petty Tales; the YouTube channel was "Reddit Rewind"). Every story needs a real twist.

One story a day, told in **3 parts**: the 7:41am run makes part 1, 11:41am part 2, 4:41pm part 3.
Each run makes exactly one part, uploads it as **private**, and stops. A human publishes it.

## 0. Which part is due?
Go through `stories/*.md` from the **oldest** (lowest number) up. The first story that lists a part with no `episodes/` folder yet:
make its next missing part (step 2). Stories can be written ahead of time; finish the older one first.
Skip stories marked **On hold** or **Pulled** at the top. Otherwise write a new story (step 1). Make one part per run, even if more are missing.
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
- **One format, repeated (owner, 2026-12-11; ANALYTICS Lesson 6).** The channel's format: *one impossible thing happens to me at night, a 3-part
  mystery with a twist*. Every new story uses it with a new situation, setting and twist. Don't pick a different category each day.
  - A **hit** = 3x the channel's normal (the median TikTok views of the last 20 organic parts, see `ANALYTICS.md`). After a hit, the next 5 stories copy
    what the hit had in common (setting, kind of impossible thing, first second), with a new idea each time.
  - Change the format only after 20 to 30 parts in a row without a hit, and say so in step 7. A row of flops means change the idea, never the posting time or hashtags.
  - Trend research (above) is only for fresh situations inside the format.

## 1. Write a new story (part 1 runs only)
- Read every `stories/*.md` and `episodes/*/meta.json` `premise`. The new one must differ in situation, setting and joke, not a reskin.
- Use the category picked in 1b. Write it, and the trend it came from (if any), at the top of the story file.
- Write an **original** first-person story in the style of a Reddit story post. Never copy or retell a real post.
- Vary the situation inside the format (work, home, neighbours, a car, a hotel, a new flat...), never the format itself (see 1b).
- Nothing distressing, cruel, sexual, medical, legal or financial. No real people or brands. Not aimed at children.
- The story needs enough happening for three parts: a setup, an escalation, a twist and a payoff. Plan it all now.
- Make it unpredictable. Before writing, list the ending a viewer would guess after part 1, and do something else.
  Every part must turn at least once: a reveal, a reversal or a new fact that changes what the earlier part meant
  (example: the war over labels becomes a ROOM FOR RENT label, then a box with the narrator's name).
  The cliffhanger is a question the viewer can't answer yet ("what was in the box?"), never just "and then it got worse".
  The payoff lands in the last 3 seconds; nothing after it.
- Bring back a fan-favourite character (from the best story in `ANALYTICS.md`) about once a week, in a new situation.
- Split it into 3 parts of **up to 50 seconds spoken** each (about 60 to 130 words): as long as the part needs and not one line longer.
  No padding to reach a length; cut any line that doesn't move the story (Lesson 6: length itself barely matters, extra seconds cost retention). Each part must stand on its own:
  - Part 1: hook in the first line, ends on a cliffhanger.
  - Parts 2 and 3: open with a one-line recap ("So my neighbour had stolen my parking spot..."), then move the story on.
    The HOOK card and the first line must make sense to someone who never saw Part 1 (ANALYTICS Lesson 5): name the setup in plain words
    ("So someone was logged into my work computer at 11:52 P.M."), no bare "he/it/there" that points back to Part 1 ("HE WASN'T WATCHING ME...", "So there it was, behind the beam").
  - Parts 1 and 2 end on a cliffhanger; part 3 ends on the payoff.
- **The narrator matches the voice (owner's rule, 2026-12-08).** A female voice (Veda) gets a woman narrator and a story told from her side;
  a male voice gets a man narrator (draw him with `guy()`). Write the story around that person, not a gender-swapped copy.
- Write the narration with ElevenLabs v3 emotion tags in square brackets before each sentence or two: upbeat, invested storyteller
  (`[playfully annoyed]`, `[dramatic, amused]`, `[cheerful sarcasm]`, `[gasps]`, `[dramatic whisper]`, `[creeped out]`, `[warm]`, `[laughing]`).
  The tags drive the narrator's face too (`TAG_FACE` in `engine/comic.py`), so pick ones that say what she feels.
- Save it as `stories/NNN-slug.md` (NNN = the next free episode number): title, one-line premise, the cast (names, shirt colours),
  the settings, then `## Part 1`, `## Part 2`, `## Part 3` with the full narration. Later runs read this file; do not rewrite it after part 1.

## 2. Build the episode (comic style, the channel's look from story 004 on)
- Folder: `episodes/NNN-slug-pK/` (K = part number). Copy `make.py` from the previous part of this story if there is one,
  otherwise from the most recent comic-style episode (`"style": "comic"` in its meta.json; the first is `episodes/004-window-camera-p1`).
  Older episodes (001 to 003) are the retired plain style: don't copy those.
- The shared drawing code is `engine/comic.py`: halftone comic panels from backgrounds in `assets/bg/`, yellow caption boxes,
  starbursts ("CLICK!"), the narrator `girl()` (long brown hair with bangs, pink clip, three small lash flicks, pearl necklace, fitted blue top,
  flared navy skirt, **no bust**: the owner's design, keep it exactly), the man `guy()` (short hair, thick brows, shirt, trousers),
  `cam_closeup()` and `wall_cam()`, a ticking `rec()` timer, the hook, the PART tag, the end card, timing and rendering.
  Fix or extend the engine when a story needs it; keep earlier comic episodes rendering.
- In `make.py` set `PART`, `HOOK`, `END_CARD`, and `SCENES`: one list per scene of `(voice tag, caption)` segments, the tag copied from the
  narration so the face matches the voice. Then `panels()` (which backgrounds, 1 or 2 panels per scene), `scene()` (characters and props;
  `c.MAP[k](x, y)` turns a background point of panel k into a screen point) and `pops()` (moments things appear; the pop sound goes there).
- Backgrounds: reuse `assets/bg/` when a setting is already there (street, bedroom, porch_dawn, neighbor_night).
  Before reusing one, open the PNG and check it has no props from another story baked in. `street.png` is story 004's street: the neighbour's
  security camera and its beam into the lit window are part of the image, so it fits only 004 (look check 12-13: 010 Pt 3's "out onto the street"
  panel, leaving an office tower, showed that camera). For any other street, make a plain street background (no camera, no beam) the first time it's needed.
  For a new setting, Figma `generate_image` (fileKey `X6AGj4XM6pdLSTLq3Xoa5s`, sessionId from `create_session` on that file,
  model `gpt-image-2.5-sunburst`, width 1152, height 2048, 2 credits each) with this prompt shape:
  "Flat vector illustration, vertical 9:16, simple geometric shapes, soft gradients, limited cozy color palette (navy, teal, warm orange, cream),
  no outlines, no texture noise. <the place, time of day>. No people, no animals, no text. Keep the bottom third plain floor."
  Download it with `get_screenshot` on the returned nodeId with `enableBase64Response: true, maxDimension: 1536` (curl to figma.com is blocked);
  the full 864x1536 PNG is saved under /tmp/claude-tool-results/; copy it to `assets/bg/<name>.png`. At most 3 new backgrounds a run.
  If Figma fails, reuse the closest existing background (a `tint` darkens it to night or evening).
- **The cast (owner's request, 2026-12-09):** 8 ready-made characters in `CAST` (engine/comic.py), drawn with `c.cast(d, name, x, y, face=..., ...)`:
  women `mia` (the default narrator), `zoe`, `priya`, `rose` (grandma); men `hale`, `marcus`, `dave`, `walt` (grandpa).
  Pick per story so it feels fresh: don't use the same lead two stories running, and give every person in a story a different cast member.
  The narrator matches the voice (female voice: one of the women; male voice: one of the men). Write the picks into the story file's cast
  list and keep them for all 3 parts. Story 004 keeps Mia and Hale.
- Keep the cast's look and the settings the same across the 3 parts. Draw new moments for each part: poses, props, close-ups.
- The narrator's face follows the voice: `face(T, t)` gives the face for the segment being spoken. Don't override it with a cheerful face
  on a worried line.
- Set `HOOK`: 1 or 2 short lines (under ~20 characters each) shown huge for the first 1.8 seconds, the most dramatic promise of this part
  ("EVERY LABEL HAD / MY NAME ON IT"). Write it as a curiosity gap the viewer needs answered, not a summary.
  The first scene must move from frame one: a character acting, things popping on.
  Never open on a still, dark or empty shot: on TikTok, people decide in about two seconds.
  **Sound-off test (Lesson 6):** frame one must show the strangest moment of this part (the 13th button glowing, two of him at one desk),
  so someone with the sound off can tell what's happening and why it's strange before a word is said. Explain it afterwards.
  In step 4, look at the first frame alone and write in step 7 what it shows.
- **New caption by second 3 (Lesson 7, 2026-12-14):** the first caption segment is at most 8 words, and the second segment, with something new
  on screen (a pop, a change in the picture), starts by 3 s into the video. Split a long first line into two segments
  ("So someone was logged into my work computer" / "at 11:52 P.M."). Never let one caption sit over a still picture from 1.8 s to 4 s.
  Check it in step 4: in `voice/words.json` the first word of segment 2 must start before 2,700 ms (the engine adds a 0.3 s lead-in).
- **Say the strange thing by ~4 s (Lesson 8, 2026-12-15):** in a Part 1, line 1 or line 2 of the voice names the impossible thing, and it is spoken by ~4 s.
  At most one short who/where line before it, and no filler line ("Just me and the biggest telescope in the state.", "Same elevator. Every night.").
  Good: "I'm a 911 dispatcher. At 3:12 AM, a call came in from my own address." Bad (018, 14% left at 5 s): job, filler, pause, then the star at 10 s.
  Check it in step 4: in `voice/words.json` the word that makes it strange ends before ~4,500 ms.
- End parts 1 and 2 on a "FOLLOW FOR PART K+1" card instead of a payoff card.
- End part 3 on a comment prompt card that asks viewers to pick a side or answer something ("WHAT SHOULD WE NAME THE CAT? 👇"), shown for the last 2 seconds.

## 3. Voice (Speko)
- `audio.synthesize` with the full script as one take:
  `{"text": <this part's narration WITH its [emotion tags]>, "intent": {"language": "en-US"}, "voice": "ufIE5LzEQaxC6o6nZyLw", "model": "eleven_v3", "speed": 1.1,
    "constraints": {"allowedProviders": {"tts": ["elevenlabs"]}}}`
  (ElevenLabs "Veda Sky", female, the channel's narrator, chosen by the owner; v3 reads the tags as emotion and does not speak them).
  If eleven_v3 fails, retry with `"model": "eleven_flash_v2"` and the tags removed.
  A male-narrated story needs a male ElevenLabs voice (`voices.search`); write its id into the story file and use it for all 3 parts.
  If that returns 402, ElevenLabs is not unlocked: use `{"text": ..., "intent": {"language": "en-US", "optimizeFor": "accuracy"}}` and say so in step 7.
  Save the returned wav as `voice/full.wav`.
- `audio.transcribe` its download link with `word_timestamps: true`.
  Write `voice/words.json` right away (the link expires in 15 minutes): a list of `[word, start_ms, end_ms]`, **one per word of the caption text**, in order. If the transcript splits or joins words differently, merge or split timings so the count matches. `make.py` asserts this.

## 4. Render and check
- `python3 make.py preview`, then look at `out/preview.png`. Fix anything overlapping, cut off or empty.
  Every word, face and key prop must sit between the two blue lines (`SAFE` in `make.py`): that is all an iPhone Duo's squarer screen shows
  when the app fills it, and it also keeps clear of the Shorts/TikTok buttons at the top and bottom. Output stays 1080x1920 (9:16) for every other phone.
- Look closely at 2 or 3 frames at full size too (busiest moments). Nothing may cover a character's face (beams, cones, glows and props go behind characters),
  and anything placed in a background window or doorway must fit inside it (owner's notes, 2026-12-08). `python3 make.py render --force` (about 4 minutes). Confirm `short.mp4` is under 60 seconds and has audio.

## 4b. Quality check: does it look good? (every part, before scheduling)
The owner wants every video to look appealing and never cheap, glitchy or odd. After the render, check the finished `short.mp4` itself:
- Pull one frame from the middle of every scene, plus the first frame and the last second:
  `ffmpeg -ss <t> -i short.mp4 -frames:v 1 out/qa_<t>.png` Always include a frame at ~1.2 s, while the hook card and the first caption are both
  on screen (019 Pt 1 went out with the hook card covering the caption's last line). Look at each one at full size with the Read tool, not only the contact sheet.
- Go through this list on every frame, and fix anything that fails before scheduling:
  1. Faces: every character's face is fully visible. Beams, glows, cones, captions, starbursts and props never cross a face; they go behind characters.
     Desks, counters and tables sit at waist height (top edge ~200 px above the feet at s=1.1, never at head height), and anything drawn after a character
     must stay below its chin (021 Pt 1 went out with the detective's desk drawn as a brown bar across his face).
  2. Fit: anything placed in a window, door, screen or frame sits inside it (footage on a screen is cut to the screen's edges), follows its angle, and doesn't hang off an edge. Curtains, glass and
     silhouettes match the opening in both states (lights off and on).
  3. Shapes: people, even in silhouette or far away, are drawn as our characters (`girl()`, `guy()`), not blobs, boxes or bells.
  4. Clues: nothing gives away a later twist by accident (a hat, tail or mask before its reveal).
  5. Continuity: outfits fit the scene (pyjamas at home at night), each house or room keeps its own look, and props stay where they were
     (cameras on his wall stay visible whenever his house is on screen). Read the story file's "Looks fixed" notes.
  6. Logic: what's on screen matches the words (a light that "comes on" is off before it; "two cameras" shows two).
  7. Text: no caption box overlapping the PART tag, the hook or a face; no word cut off; nothing outside the blue SAFE lines.
  8. Polish: no hard-edged boxes pasted over the background, no flat rectangles where a drawn object should be, no props floating or clipping
     through each other, no empty or still opening. Name labels and tags sit on their object (014 Pt 1 showed two "HALE" labels floating in the air with no boxes under them).
- If a frame fails, fix the scene, delete just that scene's `out/sN.mp4`, render again (only changed scenes re-render), and check again.
  Up to 3 rounds. If something still looks wrong, schedule nothing and tell the owner what is wrong (step 7).
- In the step 7 message, add one line: "Checked N frames: <what you fixed, or 'no issues'>".

## 5. Metadata
Write `meta.json` like episode 001: title (under 100 chars, includes `(Part K)`, ends `#shorts`), description in this shape: line 1 a one-sentence teaser in the narrator's voice;
line 2 the follow line, right under the teaser so it shows before "more" (owner's rule): part 1 "👉 FOLLOW for Part 2 (and Part 3!)", part 2 "👉 FOLLOW for Part 3: the ending", part 3 "👉 Missed it? Parts 1 and 2 are on my page. FOLLOW for a new story every day";
a blank line; a question that invites viewers to comment ("Would you have done the same?", "Who was wrong here?"); "New story every day on Plot Twist Comics."; a blank line; the YouTube hashtags (see "Hashtags" below), tags, `category_id` "23", one-line `premise`, `"story": "NNN-slug"`, `"part": K`, `"category"` (from the story file), `"style": "comic"`, `video_id` null.

### Hashtags (research 2026-12-08; test this set for 10 stories before changing it)
Hashtags are keywords that tell the platform who to test a video on; relevance beats popularity. Never #fyp, #foryou, #viral or #trending:
they have billions of videos and say nothing about ours. Pick small-to-mid tags (about 100k to 1M videos where you can tell) over giant ones.
- **TikTok: exactly 5**, in this order: `#storytime` (format) · `#animatedstory` (our style: animated story videos get about 2x the views) ·
  one topic tag from the story's category (`#neighbors`, `#roommates`, `#coworkers`, `#familydrama`, `#dating`, `#pettyrevenge`...) ·
  one mood tag that fits this part (`#creepy`, `#mystery`, `#funny`, `#wholesome`, `#plottwist`; don't use `#plottwist` before the twist) ·
  one long-tail tag naming the situation (`#creepyneighbor`, `#roommatedrama`, `#christmaslights`...).
- **YouTube: 3 in the description**, because YouTube shows only the first 3 above the title: `#storytime #animatedstory #<topic>`.
  `#shorts` stays in the title only.
- Log the set in `meta.json` as `"hashtags"`; the nightly review compares sets after 10 stories (fewer is TikTok's uneven start, not the tags).

## 6. Publish the file and schedule it on YouTube and TikTok (Metricool)
- Commit the episode folder (not `out/`) and push to `main`.
- Pick the post time: the next free slot of 9:00, 14:00 and 19:00 America/New_York (owner wants 5 hours between clips) that is at least 30 minutes from now
  (parts of one story must keep their order and be at least 3 hours apart).
  A slot is taken when any `episodes/*/meta.json` has that `metricool.post_time` (also check Metricool `getScheduledPosts` for the day).
- Metricool `createScheduledPost`, `blogId` `8667852`, `date` = that time with its UTC offset, and `info`:
  `{"autoPublish": true, "draft": false, "descendants": [], "firstCommentText": "", "hasNotReadNotes": false,
    "media": ["https://raw.githubusercontent.com/nh7095123-commits/stick-shorts/main/episodes/NNN-slug-pK/short.mp4"],
    "videoCoverMilliseconds": 800,
    "mediaAltText": [], "providers": [{"network": "youtube"}, {"network": "tiktok"}],
    "publicationDate": {"dateTime": "<local time>", "timezone": "America/New_York"}, "shortener": false, "smartLinkData": {"ids": []},
    "text": <description from meta.json>,
    "youtubeData": {"title": <title>, "type": "short", "privacy": "public", "tags": <tags>, "category": "COMEDY", "madeForKids": false, "isAiGeneratedContent": false},
    "tiktokData": {"privacyOption": "PUBLIC_TO_EVERYONE", "title": <title without #shorts>, "isAigc": true, "autoAddMusic": false}}`
  `videoCoverMilliseconds` 800 makes the hook card the Short's cover (owner, 2026-12-14, from a "Shorts stuck at 1K" tips video: custom thumbnails
  help when a Short shows up in search or on the home page). It shows only if the channel is verified and YouTube has Shorts thumbnails on for it.
  If Metricool rejects it with VIDEO_THUMBNAIL_NOT_APPLICABLE, schedule again without it and say so in step 7.
  Metricool can accept a TikTok post and fail it later ("TikTok was disconnected"). Until `ANALYTICS.md` notes a TikTok post that Metricool showed as PUBLISHED,
  treat TikTok as not connected: leave it out of `providers` and hand the TikTok copy over as below.
  If Metricool says TikTok is not connected, schedule YouTube alone, and in step 7 also send `short.mp4` as a file with a TikTok caption
  (teaser, then the same follow line as the description, comment question, "Part K of 3", the TikTok hashtags from "Hashtags" below) so the owner can post it by hand at the same time; remind them to connect TikTok in Metricool.
- The owner posts TikTok by hand (chosen 2026-12-08): always leave TikTok out of `providers` and always hand over the TikTok copy in step 7.
  End the TikTok handover with the reminder: "Add a trending sound at 0% volume (Add sound → Trending → Volume → added sound 0%, original 100%)".
- If Metricool refuses the post because the free plan's 20 posts a month are used up, upload to YouTube with Windsor.ai instead
  (`execute_action`, connector `youtube`, action `upload_video`, account `167352`, the same title, description, tags, `category_id` "23",
  `made_for_kids` false, `privacy_status` "private", `publish_at` = the slot time). Windsor's trial allows 1 upload a day; if that fails too,
  hand over the YouTube file and details in step 7 like the TikTok copy, and tell the owner the free posting limits are used up.
- Put the Metricool post `id`, `uuid`, `plannerUrl` and the post time in `meta.json` (`"metricool": {...}`), commit, push.
- Metricool copies the video to its own storage, so the repo must stay public only until the post is scheduled.

## 7. Tell the owner, then stop
Send a push notification ("Plot Twist Comics Part K goes out at <time>") and one message: the title, the part number, the premise, the post time and the Metricool `plannerUrl`.
It posts on its own; the owner only replies "skip" to stop it, or "move to <time>". Then end the run.
On part 1 runs, add 2 or 3 lines from today's `ANALYTICS.md` section: the best story so far, total views this week, and why today's category was picked.

## When the owner replies
- "skip": Metricool `getScheduledPosts` to find the post, then `updateScheduledPost` with the same content and `"draft": true` so it does not publish. Add `"skipped": true` to `meta.json`, commit, push.
- "move to <time>": `updateScheduledPost` with the new `publicationDate` (keep everything else as `getScheduledPosts` returns it).
- Changes asked for: edit the episode, render, push, and update the scheduled post's media.
- Windsor.ai is now only for analytics (RUNBOOK 1a, REVIEW.md); never upload through it.

shortcut: videos live in git, about 3 MB each; past ~1 GB move them to release assets or delete uploaded ones.

## Owner rule (Dec 9)
- Do NOT use Higgsfield. The owner prefers our own comic engine style. series/build/ is a rejected experiment; do not reuse it.

## Style (Dec 10, owner's decision)
- Comic style (engine/comic.py) is the channel's style. The low-poly 3D style (engine/lowpoly.py, story 007 The Shoe Drop) was tried on Dec 10 and
  rejected by the owner: "not really engaging, bored in the first two seconds". Do not use lowpoly for new stories.
- Every Part 1 must grab in the first two seconds: hook card plus a character reacting to something happening on screen from frame one
  (e.g. 008: Zoe bolts up in bed as footsteps creak across the ceiling), and a mystery with real stakes, not a slow walk-up.

## Characters (Dec 10, owner rule)
- Only two recurring leads: Mia (female narrator, Veda voice) and Hale (male narrator, Logan voice). The lead's gender matches the voice.
- Every side character is a NEW random extra per story: `lowpoly.extra(seed)` (new seed each story). Don't reuse Zoe, Dave, Walt, Priya, Marcus or Rose as side characters, so stories don't feel repetitive.

## Pacing and tone (owner, 2026-12-14)
- Every new voiceover goes through `python3 engine/tighten.py EPDIR` (pauses capped at 180 ms, tempo 1.15) and uses LEAD_IN 0.15, TAIL 1.4. Owner approved the fast demos.
- Stories are adult thrillers: life or death at stake in every part, no kid-friendly "petty revenge". Violence is implied, never shown (no blood, no weapon pointed at the camera) to stay inside TikTok/YouTube rules.

## Character voices (owner, 2026-12-14)
- Every new video uses ElevenLabs voices (Speko, `"constraints": {"allowedProviders": {"tts": ["elevenlabs"]}}`, model eleven_v3) with a full cast:
  the narrator reads the story; every quoted line ("...") gets the speaking character's own voice.
- Flow: synthesize narration -> transcribe -> voice/transcript.txt -> `engine/align.py EP` -> synthesize each quote (in order) into voice/cast/ ->
  `engine/castmix.py EP clip1.wav clip2.wav[:phone] ...` (narrator's own quote = a Veda clip) -> `engine/tighten.py EP` -> render.
- Voice IDs in use: Mia/narrator Veda `ufIE5LzEQaxC6o6nZyLw`; Hale/narrator Logan `fXpOD56ByhVaodJgM2Ls`;
  The Policy cast: Daniel "Austin" `OroYgvDNhFd2GBCgfpFu`, Detective "Derrick" `4YX1OPpyshGnl7eYHI7C`, Claire "Birdie" `u9S1djswpRLiSH9spMMC`.
  A recurring side character keeps its voice for the whole story; pick new voices with voices.search (vendor elevenlabs) for new stories.

## One lineup on both platforms (owner, 2026-12-14)
- YouTube and TikTok post the same story parts at the same slots (9 AM, 2 PM, 7 PM ET). Dec 15-18 lineup: SCHEDULE-2026-12-15.txt
  (Star P2/P3, Policy, Mall Pages, Snow Footprints). YouTube catches up on Room Nine, Star P1, Kid P3 and finishes Radio Show in extra slots.
- Metricool's plan limit and Windsor's free plan (1 YouTube upload a day) blocked posting on 2026-12-14; the owner uploads in YouTube Studio until one is upgraded.
