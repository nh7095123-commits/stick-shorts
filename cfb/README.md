# College football channel (working name; owner picks the real one)

Same comic engine as Plot Twist Comics (`engine/comic.py`), different content: one wild college football game or team fact per Short.
Separate from the story channel: own folder, own YouTube/TikTok accounts, own Metricool brand (not set up yet; nothing here schedules).

## Format
- One standalone Short per topic, up to ~55 s: hook card ("5 LATERALS. / A BAND. A TROMBONE."), the setup, the craziness play by play,
  the final score, one surprising extra fact, and a debate question on the end card ("WERE THE LATERALS LEGAL?").
- Frame one shows the wildest moment (sound-off test, same as the story channel).
- Narrator: Logan (ElevenLabs `fXpOD56ByhVaodJgM2Ls`, eleven_v3, speed 1.1), hyped sportscaster tags ([excited], [shocked], [laughing], [dramatic]).

## Facts rules (this channel is non-fiction)
- Every number, name and date is checked against at least two sources before narration; list them in `meta.json` "sources".
- When sources disagree (exact seconds left, yard lines), leave the detail out or say it vaguely ("with seconds left").
- Never invent quotes. Say "fans still argue" for anything disputed.

## Look
- No team logos, wordmarks or mascots: teams are named in captions and shown by jersey colours only.
- Real players appear only as generic figures with a jersey number, never a likeness; prefer props (a #7 jersey on a hanger) to drawing a famous player.
- Helpers in `episodes/001-the-play/make.py`: `player` (helmet + number), `bandie`, `ball`, `goalposts`, `board`, `flag`, `ref`, `jersey`.
  Copy them into the next episode or import them like story 014's parts do. Background: `assets/bg/football_field.png` (drawn, no logos).

## Making one
Same steps as RUNBOOK.md 2 to 4b (build, Speko voice + word timings, preview, render, frame check), with the facts rules above.
Run `python3 make.py preview | render --force` inside the episode folder.
