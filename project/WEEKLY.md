# Weekly reel batch (runs every Thursday morning IST)

Goal: a **new reel every single day**. Make the reels for the coming **Saturday → Friday** (7 days, exactly one per day, no gaps), get the owner's OK, then schedule them on Instagram. Nothing gets posted without the owner's approval. Talk to the owner in Tenglish (Telugu + English mix); videos stay in English.

## 1. Setup
1. Attach the repo with `add_repo` (owner `bhaskarasai29`, repo `stickpov-daily`, access `push`), then clone it to `/home/claude/stickpov-daily` as the tool result says.
2. `cd /home/claude/stickpov-daily/project && bash setup.sh`. If `pip install` is refused, that's fine: the voice runs through `tts/piper_ort.py` (onnxruntime). Check that `tts/en-us-ryan-high.onnx` exists after setup.
3. Read `README.md` fully (style guide, characters, voices, idea queue, used ideas, posting log).

## 2. Work out the dates
- Target dates: the Saturday after today through the following Friday.
- Check what is already posted (Windsor.ai for Social Media `get_data`, connector `instagram`, fields `media_id, media_caption, media_permalink, timestamp`, `date_preset` `last_30dT`) and what is already scheduled (`list_triggers`, names start with `Stick POV: post`). Skip dates that already have a post scheduled.

## 3. Pick the ideas
- Channel identity: **comedy + tech + learning + funny, for everyone** (not only IT people). Every reel must be enjoyable for a non-IT viewer; IT reels must still be understandable through the analogy/visuals.
- Weekly mix (7 reels): Family ×1, Love or Breakup ×1 (alternate weeks), Office ×1, Friends ×1, **Everyday life ×1** (bank, kirana shop, vegetable market, mall, auto/bus, railway station, govt office, hospital queue), **Smart-life tech for everyone ×1** (learning + comedy: UPI/OTP/WhatsApp scams, phone storage full, passwords, public Wi-Fi, online shopping returns; the tip must be correct and useful, verify against official sources such as NPCI/RBI/bank/cyber-crime advisories), and IT tech ×1, alternating between two formats: (a) **Tech as people**: tools/concepts as characters with personalities (like `reels/sample-techppl1-k8s-pod-rest.mp4`: Kubernetes captain keeps restarting a tired pod), and (b) **Explaining tech to Amma**: the dev explains one concept to amma with an Indian kitchen analogy on a whiteboard (API = hotel waiter, Docker = tiffin box, Kubernetes = wedding caterer, cache = fridge leftovers, DNS = phone contacts, load balancer = toll lanes, CI/CD = dosa line, AI agents = intern), amma's counter-questions and a punchline. Both: 25–35 s, the concept explained correctly (fact-check), a practical tip on the end card, emotion roller-coaster + twist. All in English (no Telugu-voice reels).
- Love & breakup reels: clean, relatable couple comedy (PG, no explicit content, no real people). Keep the emotion roller-coaster: cute → jealous/angry → heartbroken → funny twist. Use a girlfriend character (add a `hair="ponytail"` style or similar to draw_char, bright top, no tie) and the hero; for breakups mix sad music + fake-dramatic rain/violin moments with a comic payoff.
- Take ideas from the queue in README and add fresh ones. Never repeat a "Used ideas" entry.
- Tech reel: search the web for a real DevOps/cloud update from the last couple of weeks and verify every fact against the official docs or announcement before building. Put only verified facts on screen and in the caption.

## Energy rules (owner: videos must be crazy good and attractive, "picheki povali")
- Hook in the first second: caption + a sound hit + motion. No slow intros. The first frame must already be funny or intriguing.
- Length 15–40 s (owner: up to 40 s is fine when the content is strong; never pad). Something new on screen every 1.5–2 s: a bubble, banner, pop, cut, zoom or reaction.
- Upbeat music the whole way (`pop_groove` / `groove` in synth.py), SFX on every action (pops, whooshes, boings, thuds, record scratches), camera shake or zoom punch on each punchline.
- Big exaggerated faces and reactions, fast walks, bright colors; escalate the joke 2–3 times, then land a twist in the last 3 s before a short (≤3 s) end card.
- **Follow-worthy page (owner's #1 goal):** a visitor who opens the profile must instantly want to follow. So: (1) recurring characters with names and personalities (hero, amma, manager, Priya, Rahul, pod & K8s captain...) so people come back for them; (2) series labels on the cover/caption ("Tech as People #2", "Explaining tech to Amma #3", "Everyday life: Bank #1") and "Part 2?" teasers when a story can continue; (3) every reel gives something: a laugh, a feel, or a useful tip; (4) end card always says why to follow ("New reel every day: comedy + tech made simple"); (5) never two similar-looking covers in a row.
- **Analytics learnings (Nov 30, first 4 reels):** average watch time is only 7–10 s (37–46% of the reel), so people leave early. Use a **cold open**: the first 1–1.5 s shows the funniest/most shocking moment from later (flash-forward), then "8 HOURS EARLIER..." and the story. The emotional mood reel got the most reach + shares; the niche Terraform reel the least. So: universal emotion/relatable first, tech wrapped in everyday comedy, and a "send this to..." reason in every reel. Check the latest numbers with Windsor `get_data` (media_views, media_reach, media_shares, media_saved, media_reel_avg_watch_time) at the start of each weekly run and say in the preview message which formats are winning.
- Emotion roller-coaster in EVERY reel (owner's rule: no reel may feel flat): at least 3–4 clearly different emotions, e.g. happy/excited → shock → angry (steam, red flash, shouting) → crying/despair → funny twist or sweet relief. Show each with big face changes (`joy`, `shock`, `angry`, `cry`, `tired`, `smirk`...), a music/color shift and a matching SFX. Plan the emotion beats before writing lines.
- Emotional voices: every line gets an emotion tag and the matching voice chain from README "Emotional voices". Love/breakup reels need at least one real heartfelt beat (sad + sincere + sweet) before the comic twist, like `reels/sample-love1-im-fine.mp4`.
- Profile grid must look fun at a glance: every cover (thumb_offset) shows a big expressive face plus a readable bubble/banner, and consecutive reels use different dominant colors/sets so the grid never looks repetitive.
- Relatable first: everyday Indian office/family/friends moments people instantly tag friends in.
- Cover frame: pick the funniest, most readable frame and pass its time as `thumb_offset` (milliseconds) in the post params.
- Dead-air check: `python3 reel/qa_dead.py <video>` must report liveliness 100% (no stretch ≥1.5 s where nothing changes). Fix any dead stretch with motion/gags, e.g. with `reel/punch.py` overlays (see punch1/5/6/8.py).
- Scorecard (owner: "followers should feel it's great content"): rate every reel /10 on hook, joke density, emotion arc, twist/punchline, understandable for non-IT viewers. Anything under 8 gets reworked before preview (add a twist scene with `reel/splice.py` like tech2_v4/day1_v3/off3_v3, more gags, tighter pacing). Every reel ends with a twist, never on a flat or sad note alone.
- Quality gate before sending previews: watch the contact sheet + a few frames of every reel and score it honestly (hook, pace, punchline, polish). Rework anything that feels slow or flat; don't send a reel you wouldn't share yourself.

## 4. Build each reel (one at a time)
- Follow the naming rule in README (unique script and voice names; other sessions push to this repo too).
- Follow "How to build a reel" in README. New reel = new `reel/renderN.py` + `reel/audioN.py` (use `synth.py`) + `tts/linesN.txt` and `tts/linesN_ipa.txt`.
- Voices: write espeak-style IPA by hand and run `tts/piper_ort.py`; apply the voice's ffmpeg settings from README, always with `ffmpeg -nostdin` inside loops. Measure the WAV lengths and fit the timeline to them.
- Check stills on a contact sheet before the full render; check a few frames of the final MP4.
- 720×1280, 30 fps, 15–40 s, watermark overlay at 267:166, CRF 18, AAC 192k.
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
 "video_url": "https://cdn.jsdelivr.net/gh/bhaskarasai29/stickpov-daily@<sha>/reels/<file>.mp4",
 "caption": "<caption with hashtags>",
 "thumb_offset": <cover frame in ms>,
 "share_to_feed": true
}
3. If step 2 fails because Instagram could not fetch or process the video (download/format/media error), retry ONCE with video_url set to https://raw.githubusercontent.com/bhaskarasai29/stickpov-daily/<sha>/reels/<file>.mp4. If that also fails, or it fails for any other reason (auth, permissions, rate limit), do not retry further: report the exact error to the owner and stop.
4. On success, take the media id from the result and call execute_action with action "create_comment", params {"media_id": "<that id>", "message": "<first comment question>"}. The API cannot pin comments, so ask the owner to pin it in the app.
5. Get the post link with get_data (fields media_id, media_permalink, timestamp; date_preset "last_3dT") and send the owner a short message: reel name (<file>.mp4), posted time, link, and "first comment pin cheyyandi".
6. Only if the post succeeded: remove the posted video from the repo to keep it clean (old commits keep a copy, so other scheduled posts are not affected). Attach the repo with add_repo (owner "bhaskarasai29", repo "stickpov-daily", access "push"), clone it, `git pull --rebase`, `git rm reels/<file>.mp4`, commit "Posted <file>.mp4 to Instagram, removed from reels/", push (if rejected, pull --rebase and push once more). Do not delete or change anything else in the repo. If the post failed, keep the file.
Do not post, edit or delete anything else.
```

Captions: hook line + 1–3 short lines + CTA ("Tag ... 👇" / "Send this to...") + **max 5 hashtags** (Instagram's limit since Dec 2025): `#stickpov` + 2 topic tags + 2 broad tags (e.g. `#relatable #comedyreels`), written as plain `#tags`.

## 7. Finish
- Add the scheduled posts to the posting log in README, push, and send the owner a short summary.
