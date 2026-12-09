# Build to Survive (series)

Base-building disaster stories, Day 1 -> Day 100, twist at the end. Vertical 1080x1920.

- Art: Higgsfield `generate_image_batch`, model auto (gpt_image_2_6), 16:9, `use_unlim: false`
  (without it the batch silently fails). ~0.75 credits per image. Prompt ends "no text, no words".
  Cast descriptions in every prompt so faces stay consistent:
  Zoe = big curly black hair, brown skin, orange tee, jeans; Marcus = buzz cut, red hoodie;
  Dave = curly ginger hair, freckles, green tee.
- Our shell can't download from Higgsfield's CDN, so render runs in the Higgsfield sandbox
  (`sandbox_exec`): curl images + Speko VO URL there, faster-whisper for word timings,
  `render.py`, then `media_upload` + PUT (header `If-None-Match: *`) + `media_confirm`.
- Labels pop in on the word that names them; nothing may cover a face (leaflet goes below the panel).
