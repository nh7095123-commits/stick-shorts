# stick-shorts

Original stick-figure Shorts, drawn in Python, narrated with Speko, uploaded through Windsor.ai as private for review.

- `episodes/NNN-slug/` holds one episode: `make.py` (story, scenes, render), `voice/`, `meta.json`, `short.mp4`.
- `RUNBOOK.md` is the step list each scheduled run follows.

Needs Python with Pillow, and ffmpeg. `python3 make.py preview` draws key frames; `python3 make.py render` makes `short.mp4`.
