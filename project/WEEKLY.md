# Weekly reel batch (runs every Thursday morning IST)

Goal: a **new reel every single day**. Make the reels for the coming **Saturday → Friday** (7 days, exactly one per day, no gaps), get the owner's OK, then schedule them on Instagram. Nothing gets posted without the owner's approval. Talk to the owner in Tenglish (Telugu + English mix); videos stay in English, except the weekly Godavari special (Telugu text).

## 1. Setup
1. Attach the repo with `add_repo` (owner `kudipudirk`, repo `stickpov-reels`, access `push`), then clone it to `/home/claude/stickpov-reels` as the tool result says.
2. `cd /home/claude/stickpov-reels/project && bash setup.sh`. If `pip install` is refused, that's fine: the voice runs through `tts/piper_ort.py` (onnxruntime). Check that `tts/en-us-ryan-high.onnx` exists after setup.
3. Read `README.md` fully (style guide, characters, voices, idea queue, used ideas, posting log).

## 2. Work out the dates
- Target dates: the Saturday after today through the following Friday.
- Check what is already posted (Windsor.ai for Social Media `get_data`, connector `instagram`, fields `media_id, media_caption, media_permalink, timestamp`, `date_preset` `last_30dT`) and what is already scheduled (`list_triggers`, names start with `Stick POV: post`). Skip dates that already have a post scheduled.

## 3. Pick the ideas
- Weekly mix (7 reels): Office ×1–2, Family ×1–2, Friends ×1–2, Trending ×1, Tech ×1 (comedy + real update), **Godavari special ×1** (see below).
- Take ideas from the queue in README and add fresh ones. Never repeat a "Used ideas" entry.
- Tech reel: search the web for a real DevOps/cloud update from the last couple of weeks and verify every fact against the official docs or announcement before building. Put only verified facts on screen and in the caption.

## Energy rules (owner: videos must be crazy good and attractive, "picheki povali")
- Hook in the first second: caption + a sound hit + motion. No slow intros. The first frame must already be funny or intriguing.
- Length 15–30 s (30 is fine when the story needs it). Something new on screen every 1.5–2 s: a bubble, banner, pop, cut, zoom or reaction.
- Upbeat music the whole way (`pop_groove` / `groove` in synth.py), SFX on every action (pops, whooshes, boings, thuds, record scratches), camera shake or zoom punch on each punchline.
- Big exaggerated faces and reactions, fast walks, bright colors; escalate the joke 2–3 times, then land a twist in the last 3 s before a short (≤3 s) end card.
- Relatable first: everyday Indian office/family/friends moments people instantly tag friends in.
- Cover frame: pick the funniest, most readable frame and pass its time as `thumb_offset` (milliseconds) in the post params.
- Dead-air check: `python3 reel/qa_dead.py <video>` must report liveliness 100% (no stretch ≥1.5 s where nothing changes). Fix any dead stretch with motion/gags, e.g. with `reel/punch.py` overlays (see punch1/5/6/8.py).
- Quality gate before sending previews: watch the contact sheet + a few frames of every reel and score it honestly (hook, pace, punchline, polish). Rework anything that feels slow or flat; don't send a reel you wouldn't share yourself.

## Godavari special (1 reel per week)
- East Godavari Telugu slang (Godavari yaasa), in Telugu script on screen: use `reel/telugu.py` (`te_bubble`, `te_text`; font in `fonts/`). Cairo's own text can't shape Telugu, so never use `text()` for Telugu.
- Natural East Godavari words/tone: ఏమండీ, ఏంటో, బావా, అబ్బాయి, మరి, కదండీ, ఏం చేస్తాం, అమ్మో — polite "-అండీ" endings, warm and teasing. Keep lines short (≤ 6 words per bubble line, 2 lines max).
- Voice: there is no Telugu TTS here (Hugging Face is blocked and Piper's Telugu voices sound bookish), and the English Ryan voice must never read Telugu. Make it a text + music + SFX reel (reactions, gasps via SFX). If the owner sends voice notes for the lines, use those instead (trim, highpass, compress; pitch-shift per character only if they ask).
- Caption in Tenglish + Telugu hashtags (#telugumemes #godavari #eastgodavari #telugucomedy #telugureels #rajahmundry #kakinada + #stickpov).
- In the approval message, list the Telugu lines separately so the owner can fix the slang before anything is scheduled.

## 4. Build each reel (one at a time)
- Follow "How to build a reel" in README. New reel = new `reel/renderN.py` + `reel/audioN.py` (use `synth.py`) + `tts/linesN.txt` and `tts/linesN_ipa.txt`.
- Voices: write espeak-style IPA by hand and run `tts/piper_ort.py`; apply the voice's ffmpeg settings from README, always with `ffmpeg -nostdin` inside loops. Measure the WAV lengths and fit the timeline to them.
- Check stills on a contact sheet before the full render; check a few frames of the final MP4.
- 720×1280, 30 fps, 15–30 s, watermark overlay at 267:166, CRF 18, AAC 192k.
- Output: `reels/YYYYMMDD-<slug>.mp4` (date = planned post date).

## 5. Get approval
- Commit + push the videos and all project changes (scripts, voice lines, README rows, "Used ideas").
- Send every video with `SendUserFile`, then one message with the schedule table (date, time, reel), each caption + hashtags and the first-comment question.
- Wait for the owner's reply. Make any requested changes, re-send. Do not schedule anything until the owner says OK.

## 6. Schedule (after OK)
For each approved reel, `create_trigger` with `run_once_at` `YYYY-MM-DDT19:30:00[Asia/Kolkata]`, `initiation` `human_request`, `notifications` `{"push": true}`, name `Stick POV: post <reel name>`, and this prompt (fill in the placeholders; `<sha>` is the commit that contains the video):

```
Scheduled Instagram post for the Stick POV page (@stickpov.daily). The owner approved this exact post, caption and time in advance, so publish it now without asking. Talk to the owner in Tenglish (Telugu + English mix).

Steps:
1. Load the Windsor.ai for Social Media tools with ToolSearch (execute_action, get_data, get_fields).
2. Call execute_action with connector "instagram", account "17841415191097785", action "create_video_post", params:
{
 "video_url": "https://cdn.jsdelivr.net/gh/kudipudirk/stickpov-reels@<sha>/reels/<file>.mp4",
 "caption": "<caption with hashtags>",
 "thumb_offset": <cover frame in ms>,
 "share_to_feed": true
}
3. If step 2 fails because Instagram could not fetch or process the video (download/format/media error), retry ONCE with video_url set to https://raw.githubusercontent.com/kudipudirk/stickpov-reels/<sha>/reels/<file>.mp4. If that also fails, or it fails for any other reason (auth, permissions, rate limit), do not retry further: report the exact error to the owner and stop.
4. On success, take the media id from the result and call execute_action with action "create_comment", params {"media_id": "<that id>", "message": "<first comment question>"}. The API cannot pin comments, so ask the owner to pin it in the app.
5. Get the post link with get_data (fields media_id, media_permalink, timestamp; date_preset "last_3dT") and send the owner a short message: reel name (<file>.mp4), posted time, link, and "first comment pin cheyyandi".
Do not post, edit or delete anything else.
```

Captions: hook line + 1–3 short lines + CTA ("Tag ... 👇") + 10–15 hashtags, always `#stickpov`, written as plain `#tags` (no brackets or lists).

## 7. Finish
- Add the scheduled posts to the posting log in README, push, and send the owner a short summary.
