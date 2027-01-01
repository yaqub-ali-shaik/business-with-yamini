# Business with Yamini: long-video template (built on video 01, IPL, 2026-12-15)

Every new video follows these steps. Video 01 (`01-ipl-how-teams-earn/`) is the reference build.

## Rules (from Ali; these beat everything else)
- Voice: Cartesia **"yamini original"** only. Sonic 3.6, Telugu, speed 1.1, no emotion. Plain script, no break tags.
- No music, no sound effects, no captions.
- **Never write the spoken sentences on screen.** The exception for this channel: **numbers and math go on screen as premium motion graphics**. Short, small serif-italic context labels are allowed ("5 seasons", "one ball"); full sentences are not.
- Don't illustrate literally. Some lines get nothing but footage. One idea per graphic.
- No real IPL broadcast footage, logos or player photos (Content ID and likeness risk). Team colours only.
- Blender only when a scene needs people the stock footage can't give (Ali, 2026-12-15). Video 01 used none.

## Folder layout
```
Business with Yamini - YouTube/
  engine/                    shared Remotion project (one per channel, reused)
    src/lib/theme.ts         colours, fonts, easings, Indian number format inr()
    src/lib/fx.tsx           Footage (slow drift + auto-fit length), Plate, Stage, Grade, Grain, Vignette, ExitWrap, Label
    src/lib/kit.tsx          Count (rupee counter), Rise, Until, Hair, Rain, Pulse
    src/lib/worldPath.ts     world map (Natural Earth, public domain) + proj(lon, lat)
    src/lib/durations.json   clip lengths: run tools/clip_durations.py after adding footage
    src/ipl/gA.tsx, gB.tsx   the video's graphics (copy the folder for a new video)
    src/ipl/timeline.tsx     THE EDIT: BEATS list, voice audio, grade, grain
    public/<video>/footage -> link to the video's footage folder
    public/<video>/audio   -> link to the video's audio folder
  tools/pexels_landscape.py  search sheets + download 1080p/30fps, no audio
  tools/align_words.py       exact word timings for Telugu (MMS forced alignment)
  NN-topic/                  script-final.txt, fact-sheet.md, audio/, footage/
```

## Steps for a new video
1. **Script** final in `NN-topic/script-final.txt`. Every number must be in `fact-sheet.md` with a source.
2. **Voice:** Ali makes it in Cartesia. Copy it to `NN-topic/audio/voice-full.wav`.
3. **Timing** (about 3 min on CPU):
   `~/.venvs/align/bin/python tools/align_words.py NN-topic/audio/voice-full.wav NN-topic/script-final.txt NN-topic/audio/words.json`
   Then split into sentences (`sentences.json`: i, t0, t1, text).
4. **Footage:** write a `pexels-queries.json` (about 40 ideas), run `sheet`, tile the thumbnails into contact sheets and **pick by eye**. Avoid football shirts, logos, US/European-looking stadium crowds and faces in close-up. Download with `get`, name files `what-id.mp4`, then run `engine/tools/clip_durations.py`.
5. **Beat list** in `timeline.tsx`. Each line gets a clip or a graphic:
   - Clips: 2-6 s, hard cuts, slow drift (in/out/left/right). Fast cuts only for name lists.
   - Graphics: only where a number or a piece of math is spoken. Cue times are taken from `words.json`, so the number lands on the word.
   - About 1 graphic per 15-25 s. Graphic slots can run 6-20 s and evolve (count → split → compare).
   - Callbacks reuse the same graphic on purpose (video 01: Green ₹25.2 → ₹18 Cr at the start and again at the answer).
6. **Check:** render stills (`npx remotion still src/index.ts IPL out.jpg --frame=N --scale=0.5`) and look at every graphic. Then render a draft, extract a frame every 20 s, look, fix.
7. **Final render:** `npx remotion render src/index.ts IPL out/final.mp4 --crf=18`, then check the audio is in sync at 3 points.

## Graphic library (video 01). Reuse it and change the numbers; don't copy the same look into every slot.
| Graphic | What it does | Use for |
|---|---|---|
| BallOver | footage + one big counter, then 6 dots and a total | "one X = ₹Y" hooks |
| GreenSplit | one bar splits; a slice slides off with "?" | "where does the rest go" |
| ValueJump | small bar vs a bar taller than the screen | then vs now |
| OwnerTree | one owner node, 10 coloured branches | structure / ownership |
| BigRights | one hero number, huge | the single biggest number |
| Cascade | drill-down rows (5 seasons → match → over → ball) | dividing a big number into small units |
| AdRing | 10-second clock + price | price per time slot |
| FlowChain | round live-footage nodes with gold flow, line or ring | money chains and loops |
| AdShare | share bar; a block falls; small blocks refill | losing and replacing a customer |
| LossTicker / RainLoss | red minus counter, rain overlay | losses |
| FlatRate | expected crash (dashed red) vs actual flat line | expectation vs reality |
| Ledger | ÷ steps down to one hero answer | any "rough math" |
| FiveSplit | a total splits into equal yearly parts | multi-year deals |
| ShareRing | % ring over footage | revenue share |
| JerseyZones | drawn jersey, sponsor patches light up | sold space |
| VsBars | two horizontal bars | A vs B surprises |
| GrowthLine | line from start value to today | growth stories |
| WorldTeams | dotted world map, arcs from Hyderabad | global expansion |
| YearStrip | 12 months, 2 used vs 10 idle | calendar/utilisation |
| TeamPrices | 3 vertical bars | price comparisons |
| Supply | 10 fixed plots, buyers keep coming | scarcity |
| TotalValue | huge number over aerial footage + 2008 → today | the closing big number |

## Look
Night-stadium black, money gold as the only hero colour, ivory text, red only for losses, team colours only for teams.
Inter Tight 800 for numbers (tabular), Instrument Serif italic for small labels.
Every frame gets a grade, vignette and moving grain. Exits are faster than entrances. Never linear easing.

## Known limits / next upgrades
- Pexels has no real rain-on-cricket or a packed Indian stadium. Rain is a code overlay on stadium footage.
- Render speed: a full 13.6-min video renders in roughly 40-60 min at full quality on the M5.

## Log: video 01 (IPL), 2026-12-15
- Voice 816.5 s; 2,096 words aligned; 221 sentences. About 150 beats: 66 Pexels clips, 24 graphics, 0 Blender.
- Pexels downloads: run them **6 at a time** (`xargs -P 6`). One at a time took 30+ min because the raw files are 4K.
- The draft render (half size) took about 1 min; check it before the final.
- Draft check caught:
  1. Graphics that opened on 2-8 s of empty background. Rule: a graphic starts no more than ~0.5 s before its first number; fill the gap with a clip.
  2. A "stadium" clip that was really football (players and scoreboard visible). Rule: watch the whole clip, not only the thumbnail.
  3. A rain clip too dark to read.
- Footage-fit: `fitClip` starts short clips earlier, or slows them down, so nothing freezes or goes black.

## Log: video 01 v2 (Ali's feedback, 2026-12-16)
- Ali: "almost everything is B-roll; the audience must connect." Every named team, brand, person or stadium now gets its real logo or photo, landing on the spoken word.
- New pieces in `engine/src/lib/brand.tsx`: Logo, Photo (Ken Burns still), LogoShow (logos over a backdrop, optional "vs"), PlaceShot (stadium photo + corner logo). Chain nodes take `logo` or `photo`; VsBars rows take `logo` or `photo`; map pins take `logo`.
- Assets: `tools/wiki_assets.py plan.json outdir` downloads logos (from Wikipedia infoboxes) and free-licence photos (Commons), and writes CREDITS.md. Wikipedia rate-limits hard: the tool waits 4 s between calls and backs off on 429.
- Dark logos (Tata, IPL, The Hundred, My11Circle) are shown as white silhouettes: add them to DARK_LOGOS. Never whiten multi-colour logos (JioStar lost its pink).
- Description credits go in `NN-topic/description-credits.txt` (photo licences + music licence code).
- Music: Ali's pick, 'Just Flow' by Hartzmann (Uppbeat, licence code in the credits). Looped with 4 s crossfades, volume 0.16, ducked under the voice with sidechaincompress, then loudnorm -14 LUFS for the whole mix. Music sits about 9 dB under the voice before ducking.
- 2026-12-19: 4K render of video 01 done (3840x2160, 817.2 s, 3.2 GB): final/01-IPL-how-teams-earn-4K-FINAL.mp4. Rendered in 9 chunks (--scale=2, --muted), audio copied from v2-FINAL. Lesson: last chunk must use --frames=N- (open end); asking past the last frame fails.

## Log: video 02 (PhonePe), 2026-12-23
- 228 shots over 715.4 s. Code in `engine/src/phonepe/` (kit, gA, gB, timeline, clips.json); composition `PhonePe`. Each beat in timeline.tsx runs until the next one starts, so there can be no gaps.
- Four photoreal Gemini scenes in `02-phonepe-how-it-earns/scenes/` (payment speaker, tea stall with QR, phone with cut-out screen, milk aisle). `Phone` in kit.tsx puts any drawn screen inside the real hand shot.
- Zoom into every money clip before using it: Pexels "Indian money" results included Bolivian notes (16846101) and Czech coins (31750576, also used in video 01).
- Taken out before Ali saw it: cartoon shop, stack of labelled boxes, big arrows, loss bars with no source. Only sourced figures get a bar.
- Half-size draft took about 13 min with 6 workers. Run it, then look at one frame from every shot before the full render.
