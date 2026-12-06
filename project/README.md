# Stick POV: Instagram reels handoff

Handoff doc for continuing the daily stick-figure comedy reels in a new chat.

## Page identity
- Planned handle: **@stickpov.daily** (not confirmed as available yet; if the handle changes, update `reel/watermark.png` and the end cards in `render3.py` / `render4.py`)
- Name field: `Stick POV | Daily Relatable Memes`
- Channel identity (Nov 30): comedy + tech + learning + funny, for everyone (IT and non-IT). Suggested bio: `POV: it's literally your life 💀 / Comedy • Tech made simple • Daily life / New stick figure reel every day 🎬 / Tag someone who needs to see this 👇`
- Bio:
  ```
  POV: it's literally your life 💀
  Office • Family • Friends • Tech
  New stick figure reel every day 🎬
  Tag someone who needs to see this 👇
  ```
- Profile pic: `docs/profile_pic.png`
- Content mix per week: Office/IT ×2, Family ×2, Friends/college ×2, Trending ×1, plus 1–2 DevOps/tech-update reels in "comedy + real update" format
- Language: English voice and text in the videos (Godavari/Telugu special dropped by the owner; `reel/telugu.py` stays for future use). The owner talks in Telugu/English (Tenglish).
- Cadence: a new reel every day, energetic comedy (see Energy rules in WEEKLY.md).
- Workflow: make one reel at a time, on request (no bulk batches). Fact-check every tech reel against the latest official docs before building it.

## Reels done (in `videos/`)
| File | Story | Status |
|---|---|---|
| Day0_Intro_StickPOV.mp4 | Stage intro: mic screech, "Welcome to Stick POV", office/family cards, mom's chappal hits him, follow button runs away | Ready, post first |
| Day1_Friday_659PM.mp4 | 6:59 → 7:00 PM, happy to leave, "Manager calling", "Yes sir...", night, crying | Ready |
| Day2_Works_On_My_Machine_wm.mp4 | Deploy → PROD DOWN → manager: "Then we'll ship your machine" → "And that's how Docker was born 🐳" | Ready |
| Tech1_Terraform_DynamoDB_Farewell.mp4 | DynamoDB lock character retired, S3 bucket uses `.tflock`, code card `use_lockfile = true` (Terraform 1.11+ GA), teaser for the next reel | Ready |
| Tech2_AWS_Emulator_voice.mp4 | $847 AWS bill → manager "Finance is crying" → AWS Emulator card (free, open source, Rust, Nov 2026) → terminal `aws-emulator` + `AWS_ENDPOINT_URL=https://127.0.0.1:9297` + `aws s3 mb` → S3 pops out of laptop, DynamoDB back from retirement → HEADS UP: no IAM policy checks, not for security testing → "Test local. Deploy real." | **Ready, with voice (30.5 s)**. Timeline retimed around the real voice lengths via `WARP` in render5/audio5. `Tech2_AWS_Emulator.mp4` = old silent cut |
| Fam1_Guest_Already_Ate.mp4 | Doorbell → uncle "I already ate!" → amma "At least have some tea!" → 5 plates pile up → "Okay okay, just one" → 30 MINUTES LATER (clock spins, uncle's belly grows) → son: "that was MY samosa!" → "Any biryani left?" → amma brings a biryani pot → "Every Indian guest ever" | Ready (22 s). New characters: amma (pink saree + purple pallu, bun with jasmine, bindi), uncle (white kurta, gray sides, gray mustache, belly) |
| Fr1_Five_Mins_Away.mp4 | Cinema at 6:20 PM, show 6:30 → friend's phone notifications ("5 mins! Leaving now", "Almost there", "Stuck in traffic") → MEANWHILE insets: still in bed, then in the shower → SHOW STARTED → 1 HOUR LATER: hero on a bench with cobwebs + spider → friend arrives "Where's the popcorn?" → "The movie ended." | Ready (22 s). New character: friend Rahul (orange hoodie, red cap via `draw_cap`) |
| Off3_Standup_2_Mins.mp4 | Manager claps "Quick standup, just 2 minutes!" → dev "fixed the bug" → "next quarter" chart easel → 45 MINUTES LATER (clock 10:00→10:45, buzzword bubbles) → colleague asleep on the floor → "Let's take the rest offline!" → dev collapses "We stood for 45 minutes..." | Ready (19.6 s). New character: colleague (teal, bun, no bindi). Floor-sitting legs: `draw_floor_legs` in render8 |

**(Done in Tech2)** the Tech1 end card teased *"NEXT REEL: AWS on your laptop... for FREE? 🤯"*, so the next tech reel must cover the **AWS Emulator** (free, open-source local AWS emulator written in Rust, announced Nov 2026). Re-verify the facts before building it.

Used ideas: guest already ate, 5 mins away, standup 2 mins, she says "I'm fine", Kubernetes won't let the pod rest, client "one small change" (first version twist), dad finds the report card (his 1992 card: 12/100), scammer asks Amma for OTP (she reads out 1930), friends Goa plan (everyone cancels, solo trip, "Seen"), bank token 147 (wrong branch), changed status to single (mom's marriage talk, "it's complicated"), API explained to Amma (hotel waiter, 503) (don't repeat).
Used mood ideas (manual-upload mood reels, made via the "mood reel" keyword): two coffees out of habit, last voice note at the rainy bus stop, dad's old scooter in the parking (sold my bike, can't sell his scooter).
Used no-dialogue comedy ideas (manual upload, music + SFX + labels only, owner's reference style): salary day (RENT/EMI/CREDIT CARD arms grab the pile), amma vs the TV remote (comic cast).
Other queued ideas: rm -rf in prod (junior), client "small change", relatives asking salary, saree shop "5 mins", dad finds the report card.
Love ideas (done: long distance surprise visit (owner said "not good": stick look, story, pace and music all weak); elderly couple "fall in love again every day" with the comic cast, cinematic close-ups): she says "I'm fine" (she is NOT fine), "where are you?" 12 calls in 5 mins, forgot the anniversary, first date bill split, couple fight over what to eat ("anything" → rejects everything).
Breakup ideas: ex texts "hey" at 2 AM, breakup but still sharing the OTT password, sad-song playlist mode + rain, changing status to single → mom starts marriage talk the same day, returning gifts one by one.
Everyday life ideas: bank "server down" + token 147 while the display shows 12, "lunch 1-2 PM" sign at 1:05, kirana "no change, take a chocolate", vegetable market bargaining + free coriander demand, mall parking costs more than the shopping, "SALE up to 70%" (only one item), auto anna "meter kadu, 200 fix" vs Google Maps, tatkal booking sold out at 10:00:01, govt office "come tomorrow with xerox".
Smart-life tech ideas (learning): you never need a UPI PIN to RECEIVE money (collect-request scam), bank never asks OTP on call, "Hi mom, new number" WhatsApp scam, fake payment screenshot at the shop (check the soundbox/app), phone storage full of good-morning images, password 123456, public Wi-Fi banking, too-good-to-be-true job offer on Telegram.

## Posting (automatic)
- Instagram @stickpov.daily is connected through the Windsor.ai for Social Media connector (connector `instagram`, account `17841415191097785`, action `create_video_post`, then `create_comment` for the question).
- Instagram needs a public video URL: videos are pushed to the public GitHub repo `bhaskarasai29/stickpov-daily` (`reels/YYYYMMDD-name.mp4`) and served via jsDelivr pinned to the commit (`https://cdn.jsdelivr.net/gh/bhaskarasai29/stickpov-daily@<sha>/reels/<file>`), with raw.githubusercontent.com as fallback.
- Each post is a one-time scheduled task at 7:30 PM IST. Comments can't be pinned by API: the owner pins them.
- Repo moved Nov 30 from kudipudirk/stickpov-reels to bhaskarasai29/stickpov-daily (owner keeps office GitHub separate). Commit SHAs are unchanged.
- Posted: Day0 (Nov 28, 12:13 PM), Day2 v2 (Nov 28, 7:31 PM, auto-post works). Tech1 posted Nov 29. Scheduled (7:30 PM IST unless noted), reordered Nov 30 so comedy leads (relatable reels get more views than tech): Fr1 posted Nov 30 8:12 PM by hand (scheduled run failed: task was tied to the old repo access), Fam1 Dec 1, Tech2 Dec 2, Off3 Dec 3, Day1 Fri Dec 4 at 6:59 PM, Love1 "I'm fine" Sat Dec 5 (reels/sample-love1-im-fine.mp4). Weekly batch (Thursdays 9:32 AM IST) covers Dec 6 onward in its first run (Dec 5 is taken). K8s "Tech as people #1" scheduled Sun Dec 6, 7:30 PM (reels/sample-techppl1-k8s-pod-rest.mp4). Weekly batch first run covers Dec 7-11. Dec 3-4 runs (Fam1, Tech2, Off3, Day1, weekly batch) failed on the usage limit; those reels are still unposted in reels/. Dec 6: new week made by hand and scheduled 7:30 PM IST: Off5 client small change Dec 7, Fam2 report card Dec 8, Smart1 OTP scam Amma Dec 9, Fr2 Goa plan Dec 10, Life1 bank token 147 Dec 11, Love2 status single Dec 12, Tech3 API explained to Amma Dec 13.

## Style guide
- 720×1280, 30 fps, H.264 CRF 18 + AAC 192k, 15–40 s (energetic, see WEEKLY.md Energy rules)
- Characters: gray round-head stick figure (outline 6px, body #B8B8B8, blue tie). Manager: bald, glasses, mustache, dark suit, red tie. Tech characters: DynamoDB (blue cylinder), S3 (green bucket).
- Office set: striped blue wall, window, "NO DEPLOY ON FRIDAY" poster, wall status board (clock or PROD UP/DOWN), wooden desk, laptop with a `</>` sticker, chair
- White rounded caption box at the top with `POV: ...` + emoji. Speech bubbles repeat every voice line (many people watch muted).
- Banners: green for good news, red for bad news. Dark end card with a CTA.
- Watermark: `reel/watermark.png` overlaid at x=18,y=640, or at 267,166 under the caption when the middle is busy
- Voice: Piper `en-us-ryan-high`. Dev voice: `asetrate=22050*1.2,aresample=44100,atempo=1/1.12`. Manager: `asetrate=22050*0.84,aresample=44100,atempo=1.1`. DynamoDB: `*0.9, atempo=1.05`. S3: `*1.42, atempo=1/1.25`. Narrator: unchanged. Uncle: `*0.78, atempo=1.15`. Amma: `*1.34, atempo=1/1.2`. Friend (Rahul): `*1.08, atempo=1/1.02`. Girlfriend: `*1.4, atempo=1/1.22`. Then trim silence, highpass, compress.
- Music and SFX are synthesized in numpy (no copyrighted audio). Background is ducked under the voice.

## Voice without the piper package (pip blocked)
If `pip install piper-tts` is refused but onnxruntime exists, use `tts/piper_ort.py`: it runs the Ryan .onnx directly from hand-written espeak-style IPA (no espeak needed).
```
python3 piper_ort.py en-us-ryan-high.onnx 0.95 raw_a1.wav "maɪ tˈɛst ɛnvˈaɪɹənmənt kˈɑːsts mˈoːɹ ðɐn maɪ ɹˈɛnt!"
```
Phonemes for Tech2 are in `tts/lines5_ipa.txt`. Verified against real-Piper lines t7/m2: same voice, durations within ~7%. Always pass `-nostdin` to ffmpeg inside `while read` loops. Piper takes vary in length per run, so measure the WAVs and fit the timeline to them.

## Emotional voices (use in every reel)
Tag each line with an emotion (`tts/lines9e_ipa.txt`: `name|length_scale|voice|emotion|ipa`). Apply the character FX first, then the emotion chain, then the usual POST chain. Piper expressiveness via env `NOISE_SCALE` / `NOISE_W` (see `tts/piper_ort.py`).

| emotion | NOISE_SCALE NOISE_W | length_scale | ffmpeg chain (after character FX) |
|---|---|---|---|
| cute | 0.667 0.8 | 0.95 | `rubberband=pitch=1.03` |
| cold | 0.5 0.35 | 1.15–1.2 | `rubberband=pitch=0.96:tempo=0.95` |
| nervous | 0.667 0.8 | 0.95–1.0 | `vibrato=f=7:d=0.12` |
| angry | 0.85 0.9 | 0.85 | `rubberband=pitch=1.07:tempo=1.06,asoftclip=type=tanh,volume=1.6` |
| sad / crying | 0.8 1.15 | 1.25 | `rubberband=pitch=0.95:tempo=0.9,vibrato=f=5.5:d=0.2,tremolo=f=5.5:d=0.18,aecho=0.8:0.6:70:0.25` (+ sob SFX before) |
| sincere | 0.667 0.9 | 1.1 | `rubberband=pitch=0.98:tempo=0.93,aecho=0.8:0.5:55:0.15` |
| sweet / teary-happy | 0.7 1.0 | 1.15–1.6 | `rubberband=pitch=1.05,vibrato=f=6:d=0.08,aecho=0.8:0.5:50:0.15` |
| panic | 0.75 1.0 | 0.85 | `rubberband=pitch=1.06:tempo=1.1` |

Pair every emotional beat with visuals + music: sad = desaturated sky, rain, vignette, slow push-in, violin (`violin()` in `reel/audio9.py`); angry = fire/steam/red flash/zoom punch; sweet = golden sky, big heart, warm swell.

## Code layout
- `reel/render.py`: shared drawing library (character, faces, expressions, helpers) + Day 1 timeline
- `reel/render2.py`: Day 2 (office room v2, desk, bubbles, banners)
- `reel/render3.py`: intro (stage set)
- `reel/render4.py`: Terraform tech reel (DynamoDB/S3 characters, code card, end card with teaser)
- `reel/render5.py`: AWS Emulator tech reel (manager + DynamoDB + S3, news card, terminal card, warning pill)
- `reel/render6.py`: Guest reel (living room set: door, sofa, teapoy, wall clock; food drawings; amma + uncle). `draw_char` options added: `tie=None`, `saree`, `hair="bun"`, `bindi`, `kurta`, `belly`, `side_hair`, `mustache_color`, exprs `chew`/`content` (old reels render pixel-identical)
- `reel/cairo.py`: small ctypes wrapper over system libcairo that replaces pycairo (it sits next to the scripts, so it is always the one imported). Output is pixel-identical to pycairo; delete it to go back to real pycairo
- `reel/audioN.py`: soundtrack for each reel (reads voice WAVs from `../tts/`)
- `reel/telugu.py`: Telugu text (`te_text`, `te_width`, `te_bubble`) rendered with PIL+raqm, font `fonts/NotoSansTelugu-Bold.ttf` (OFL)
- `reel/synth.py`: shared synth helpers (tabla groove, pop_groove, buzz, whoosh, boom, steps, mixdown). New reels: `os.environ['SYNTH_DUR']=...` then `from synth import *` (see audio7/audio8)
- `reel/render10.py`: Mood reel (no dialogue): rainy night cafe, bokeh, two cups, empty chair, cinematic push-in, vignette + film grain, bottom caption only; piano + rain in `audio10.py`. Sample: `reels/sample-mood1-two-coffees.mp4` (not scheduled)
- `reel/render11.py`: No-dialogue comedy "POV: Salary day" (coin pile, grabbing arms with labels, BALANCE chip, manager TEAM PARTY FUND box, faint). `audio11.py`. Video `reels/20261129-off4-salary-day.mp4` (not committed, manual upload)
- `reel/render12.py`: Mood reel "last voice note" (rainy night bus stop, tube light, phone card with a playing voice-note waveform, last bus passes). `audio12.py`. Video `reels/20261129-mood2-last-voice-note.mp4` (not committed)
- `reel/render_mood_scooter.py`: Mood reel "dad's old scooter" (rainy night parking, tarp cover, dust wipe, sepia memory of dad + little son on the scooter, sits and cries, pats the headlight, covers it again). `audio_mood_scooter.py`. Video `reels/20261130-mood3-dads-scooter.mp4` (not committed)
- `reel/render_love_elderly.py`: Emotional love reel, comic-art cast, 25 s, no dialogue: Ammamma (memory loss) by the golden-hour window, Thatha at the door with jasmine, she does not recognise him (?), his teary smile, he offers jasmine -> shy smile, sepia wedding flashback (groom/bride), jasmine in her hair, head on his shoulder. Big close-ups (busts at 1.5-2.25x), crossfades, warm grade + grain. Score `audio_love_elderly.py`: modelled piano (inharmonic partials, hammer), bowed strings/cello, music box, 2.8 s hall reverb. New comic.py cast: `thatha`, `ammamma`, `groom`, `bride` (+ `outfit` key) and exprs `smile`, `confused`, `teary`, `shy` (old sheet renders identical). Video `reels/20261130-love3-fall-in-love-again.mp4` (not committed)
- `reel/render_love_longdistance.py`: Emotional love reel, no dialogue, 25 s: split-screen night video call (DAY 612 of long distance) -> her calendar + photo -> night bus in the rain with a rose ("sleeping early, gn") -> morning door 402, doorbell, shock -> happy tears -> hug with hearts. `audio_love_longdistance.py`. New emojis: `emoji_holding_tears.png`, `emoji_moon.png`, `emoji_bus.png`. Video `reels/20261130-love2-long-distance.mp4` (not committed)
- `reel/comic.py`: comic-art cast (Ravi hero, Boss, Amma, Priya gf, serial saas): `draw_bust(c, who, expr, t, look)` with exprs neutral/happy/shock/angry/cry, `hand(...)` with remote/chappal/phone props. Sheet: `comic_sheet.py` -> `docs/comic_cast_sheet.png`
- `reel/render13.py`: Comic-strip reel "Amma vs the TV remote" (two panels per page, page flips, SFX lettering in Anton, DHAN DHAN zoom). `audio13.py`. Video `reels/20261129-comic1-amma-remote.mp4` (not committed)
- `reel/render_k8s.py`: "Tech as people" sketch "Kubernetes won't let your pod rest": datacenter set, pod character (`draw_pod`), Kubernetes captain (blue body, captain cap, RESTART remote), restart counter, CrashLoopBackOff chips, terminal card, clone pods. `audio_k8s.py`, voices `tts/lines_k8s*.txt` (`kp*`, `kk*`, `kd*`, `kn1`). Voices: pod `*1.5, atempo=1/1.3`; K8s `*0.86, atempo=1.08`. Sample: `reels/sample-techppl1-k8s-pod-rest.mp4`
- **Weekly kit (Dec 6):** `reel/wk.py` (cast styles incl. kid/dad/clerk/scammer/aunty via `wk.person`, named arm poses `wk.arms`, `wk.walk`, chat / call / stamp / burst / series pill / end card, cold open = flash-forward + "<< EARLIER" rewind via `wk.run`), `reel/wk_audio.py` (cold-open audio), `reel/wk_sfx.py` (ring, pop, scratch, slide, boing, sob, violin, rain, crowd laugh...). Voices: `tts/gen_wk.py lines_<reel>_ipa.txt` (batch Piper-onnx + character FX + emotion chain, prints lengths; voices `dev mgr narr uncle amma rahul gf dad scam clerk client aunty`). Render: `python3 render_<reel>.py sstills 1.0 5.0` (story time), `python3 audio_<reel>.py && python3 render_<reel>.py` writes `reels/<file>.mp4` with watermark. The voice model `tts/en-us-ryan-high.onnx` is downloaded by setup.sh (curl from GitHub works) and must not be committed.
- Dec 7-13 reels (wk kit): `render_client_change.py` (cl*), `render_report_card.py` (rc*), `render_otp_amma.py` (ot*, split screen), `render_goa_plan.py` (gp*, room/station/beach), `render_bank_token.py` (bk*), `render_single_status.py` (sg*), `render_api_amma.py` (ap*, whiteboard), each with `audio_<same>.py` and `tts/lines_<name>_ipa.txt`.
- `reel/render9.py`: Love reel "I'm fine" (sunset park bench set, girlfriend character: `hair="ponytail"`, `blush`, pink top, no tie; storm cloud, FINE-O-METER, snow/freeze, fire). Sample video: `reels/sample-love1-im-fine.mp4`
- `reel/render7.py` (friends/cinema set, notifications, MEANWHILE insets), `reel/render8.py` (office standup)
- `tts/linesN.txt`: voice lines (`name|length_scale|voice|text`) and the generated WAVs
- **Naming rule (several chats/sessions work in this repo):** before adding a script or voice file, check the name is not already in the repo (`git ls-files`). Use a unique prefix per reel for voice WAVs (e.g. `kp1`, `ls1`) and descriptive script names (`render_<slug>.py`), never reuse `renderN.py`/`audioN.py`/`s1.wav`-style names that exist. Always `git pull --rebase` before pushing and never overwrite another session's files.

## How to build a reel
```
bash setup.sh
cd reel
python3 render4.py stills 3.5 9.0 15.0
python3 audio4.py
python3 render4.py video4_tmp.mp4
ffmpeg -y -i video4_tmp.mp4 -i audio4.wav -i watermark.png -filter_complex "[0:v][2:v]overlay=267:166" -map 1:a -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```
Generate a voice line:
```
cd tts
echo "Hello!" | python3 -m piper -m en-us-ryan-high.onnx --length-scale 1.0 -f raw_x.wav
ffmpeg -y -i raw_x.wav -af "asetrate=22050*1.2,aresample=44100,atempo=1/1.12,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=90,acompressor" -ac 1 -ar 44100 x.wav
```
For a new reel, copy `render4.py` (or `render2.py`) into `render5.py` and write new `state()` timelines, then add `audio5.py` and `lines5.txt`. Check stills on a contact sheet before running the full render.

## Captions posted / planned
Caption + 10–15 hashtags per reel, always including `#stickpov`. Best posting time: 7–9 PM IST. Pin a question as the first comment.
