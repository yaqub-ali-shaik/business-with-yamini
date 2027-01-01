# Video editing guide (every video, every client)

Read this before any edit. Ali's rules in ~/.claude/CLAUDE.md come first; they win over any source below.
Started 2026-12-12. Add to it every time Ali gives editing feedback.

## The core idea
Slop is editing without a reason. The machine picks "the average video": captions bouncing, a zoom on every
line, stock typing shots, flying icons, the same whoosh. Every choice here must have a reason specific to this video.

## Before touching the timeline
1. Read the whole script. Write in one line what the viewer should feel or do at the end.
2. Pick one real reference video. Note what to take: pacing, how often it returns to the face, how pictures are used.
3. Write a beat sheet: time, what is said, what is on screen, WHY. No reason = leave her face alone.

## Cut (this is most of the edit)
- Remove false starts, repeats and long pauses. Keep a small breath before a new point; zero pauses sounds robotic.
- Cut when the idea changes, not on a timer.
- Let the voice run over B-roll (J and L cuts).

## Framing
- Most of the time: the normal frame.
- Push in only when the point turns or lands. Never on every cut; at most about once in 3-4 cuts.
- The background must have depth and separate the person from the desk and wall. Never white on white.

## B-roll
- It shows the exact thing being talked about, or the idea behind it. It explains; it never decorates.
- Real footage first. No generic office or typing shots. No fake or staged drama for medical events.
- Generated pictures and clips: backgrounds, objects, diagrams. Not fake real people in B-roll.
- Short inserts (about 1.5-3 s), longer if the viewer needs to understand something. Then back to the face.
- Don't cover an emotional or personal line. The face is the content.

## Graphics
- Only when footage cannot explain it: how something works, a comparison, a number's meaning.
- Designed for this video, carrying the idea, not the literal word.
- Never repeat a treatment in one video or copy the last video's.
- No cards, boxes, tiles, badges, icons on flat colour, stick figures. No text that repeats the voice.

## Text and sound
- Reels: tiny captions, exact script, never over the face. Long videos and vlogs: their own rules.
- Voice clean and clear. No sound effects.
- Music: only if Ali asks (my default, not a rule he stated).

## Check before delivering
1. Go through the finished file, frame samples across every section.
2. For each item on screen ask: if I remove it, is anything lost? If not, remove it.
3. Does any part look like it came from a template? Redo that part.
4. Say honestly what was not checked (I cannot hear; frames are not the same as watching).
5. Don't send Ali editing choices to approve. Decide with this guide and show the result.

## Where this came from (2026-12-12)
Mostly agency and tool-maker blogs and two short YouTube talks, so it is informed advice, not proof.
Reddit could not be opened (blocked for both the search tool and Chrome). Nothing here is from Reddit.
- https://evgenymaximov.com/blog/talking-head-video-editing/
- https://x.com/stevenvan_/status/2120236886723592508
- https://ryandoser.com/ai-video-editing/
- https://www.usevyra.com/how-to/cut-a-talking-head
- https://www.markstudios.com/blog/best-ai-video-editing-tools
- https://www.youtube.com/watch?v=spd97GU-OUw
- https://www.youtube.com/watch?v=aOtasKeA7sU

## Ali's feedback log: 2026-12-12 (avatar reel v2, "good, but...")
- Too much B-roll. Keep a clip only if the moment is weaker without it. Stock that just matches a word (dancing, office, paper) goes.
- A talking-head reel still needs real motion graphics: explain the idea (how the organ, the problem, the test works) with animation built in code, realistic and well shaded, different for each moment.
- Do not rely on generated images (Nano Banana) for every video. First search the web and download relevant, licensed material; build the rest in code.
- 2026-12-12, avatar reel: Ali LOCKED v2 (studio backdrop, real footage above the presenter, two full-screen explainers, tiny captions) and rejected v3 ("not at all good"), which swapped most footage for code-drawn 3D anatomy, a monitor graphic and ECG paper. Start the next avatar reel from v2; do not swap its footage for code graphics unless he asks.

## Ali's feedback log: 2026-12-13 (vlogs)
- From now on his vlogs open with a hook: the line he names (lift that footage to the front), then ONE beep, then the vlog from the start. The beep is the one sound he asked for; no other effects.
- He names the hook line and may give timestamps; if not, find the line in the audio.
- Keep his voice exactly as recorded. No music unless he asks.
- 2026-12-13, vlog 2: he asked to remove the Telugu captions. Do vlogs without captions unless he asks for them.

## Ali's feedback log: 2026-12-13 (code-built 3D story reels)
- No captions on these 3D reels.
- Colours must be natural and colourful, like the real world: blue sky, white aeroplane, real stone. No pale washes, no orange/sunset grading, no house palette reused on every video.
- If the script describes a person doing something (clapping, guards listening, engineers testing), show people. Empty scenes feel fake.

- 2026-12-13, 3D reels v2 lessons: use real CC0 textures (Poly Haven) and a real sky HDRI for light; AgX tone mapping looked washed out, ACES gave the rich natural colours Ali wants; a photo sky's grey lower half reads pale in air shots, so use a deep blue gradient behind planes and keep the photo sky only for lighting. Put people in every shot where the script describes a person; frame them big enough (camera 7-15 m away in portrait), keep cameras out of walls, and always check stills before the full render.
- 2026-12-13, 3D reels v3 (Ali's feedback): every 3D person must be complete. Headwear and props are parented to bones, never floated at a position; check each character close up before rendering. Camera work follows Zack D Films: hold and push in on the element the voice names, then a fast eased move (0.4-0.8 s) to the next element right on that word; pull wide when the line is about distance or the whole system. Ambient occlusion (N8AO) and SMAA make code-built 3D look less "game-like".

## 2026-12-15 (careers channel)
- Ali asked for a faceless job-update template. Built "the desk": code-built 3D, real printed notices, a rubber stamp lands on the key word, no captions, no cards. Sample: Telugu-Careers-Channel/template/out/job-update-sample-v1.mp4 (made-up data, placeholder voice).

## 2026-12-15 (Yamini business reels, 3D)
- Built Rapido and PhonePe reels on one continuous 3D world per reel with a BeatCam key per voice beat (no hard scene cuts), so it feels like one camera.
- "The company" as a glass tower at the end of the street (always visible down the road) works better than placing it behind buildings. Check portrait framing: the frame is narrow, so keep subjects within ~10° of the camera's line.
- Whisper on Telugu: run it on short overlapping pieces (7 s); the whole-file run drifts and repeats.

## Ali's feedback log: 2026-12-15 (Yamini Rapido/PhonePe v1, "very very disappointing")
- Not realistic: auto, buildings, city aerial, speaker and people all looked like a toy game. Characters are "so weak".
- Visuals did not follow what she says closely enough.
- Basics he expects: before building any object, look at real reference photos (a real Hyderabad auto, how a driver holds the handlebar, a real payment soundbox) and recreate it closely. Small outside assets are fine (real brand logos, downloaded models/textures).
- Zack D camera (zoom in/out) was not done right; study real Zack D videos before the next build.
- Do not ship primitive-built objects again. Build from references, or use real 3D models / AI-generated realistic shots.

## 2026-12-15: Blender pipeline for the Yamini 3D reels (after Ali rejected the toy look)
- Reference photos first (Wikimedia Commons), then model to real dimensions. People: MPFB (CC0) with Indian skins, black hair, strand moustache, IK posing. Environment: Poly Haven textures with paint colour blended in, pure-sky HDRI, mist haze.
- Speed: build many small parts as one merged mesh (never bpy.ops per box: it was 10+ min). EEVEE at 16 samples: ~3 s per 1080x1920 frame.
- Camera: track with the subject, ease between keys, end on the face through an open side (not through glass or posts).
- Blender render speed (2026-12-15): EEVEE 6 samples + motion blur looks the same as 12 samples on a phone and is ~2x faster (~2 s per 1080x1920 frame). Never run two renders at once (each halves). Real numbers: 40 s reel = ~1,220 frames = ~40 min at 6 samples. My first estimate (10-25 min) was wrong - measure before promising Ali a time.

## 2026-12-15 feedback from Ali on the Blender 3D reels (Rapido v2, PhonePe v2)
- Overall good, but: **zooms feel bad.** Do not copy the Zack D Films style; use my own calm camera language (steady holds, slow dolly/follow on real motion, cut on action).
- **Shaking/flicker is a major problem.** Cause found: random per-frame camera jitter (gauss shake every frame) plus low EEVEE samples (6) making shadows/light shimmer. Never add per-frame random shake; render with enough samples/stable lighting so nothing flickers.
- **No floating/overlapping objects.** E.g. cash floating in the air near the hand. Handoffs must be physical (both hands meet, object attached to a hand). Check contact sheets for intersections and floaters before rendering.
- Ali wants **some text** on screen and is fine with **soft BGM**.
- Make it a **template**: reuse people, autos, shops; a new script should only need a shot list. Fast build, fast render (no 2-3 hour waits), no errors, no quality loss.
- (2026-12-15, later) **No captions on these 3D reels. Final.** Text only as a component when there is nothing to show, max ~5% of the reel. The story carries the reel: scripts must be story-based with solid storytelling.
- (2026-12-15) **Music for Business with Yamini 3D reels:** none in the render. Ali adds music inside Instagram at posting. Do not mix BGM in.
- (2026-12-15) **Blender render settings that work (measured):** EEVEE without ray tracing, 12 samples, no motion blur = about 6x less shimmer than ray tracing at 6 samples, same look. Subdivide people only when they are within 14 m of the camera, and hide people more than 70 m away: about 20% faster. Never render two reels at once. About 2.1 s per 1080x1920 frame, so a 42 s reel takes about 45 min.
- (2026-12-15) **Camera rules for these reels:** one fixed lens per shot (no zooming inside a shot). Gentle push-ins only. Hard cuts instead of whip pans and snap zooms. Phone screens are shot with a long lens (60-85 mm) so the text reads.

## Business with Yamini long videos (Ali, 2026-12-15)
- Exception to "no on-screen text": show the big numbers, and animate the math as premium motion graphics (numbers/equations only, never spoken sentences). Visuals are everything: best B-roll and images, everything must feel premium.
- (2026-12-16, IPL v1 feedback) **Make it real, not just B-roll.** The audience must recognise what is talked about: real logos (teams, BCCI, IPL, Tata, Dream11, channels, leagues), team names, the real person's photo when a person is named (e.g. Cameron Green), the real team's jersey (SRH/RCB, not a generic shirt), real stadiums (Chepauk, Uppal, Chinnaswamy). Generic stock alone feels disconnected. Source only copyright-safe material: Wikimedia Commons photos with a free licence (credit them in the description), logos used editorially. Never rip YouTube clips or Getty/BCCI press photos (Content ID and copyright risk).
- (2026-12-16) **BGM is allowed on Business with Yamini long videos** (Ali asked). Only from copyright-safe libraries (YouTube Audio Library first). Low under the voice, and Ali picks the track.

## Numbers on screen (Ali, 2026-12-16)
- Business with Yamini reels AND long videos: every spoken number (₹, crores, lakhs, seconds, years) appears as a premium 3D motion graphic at the moment it is said. Only the number and a tiny unit ("/ MATCH"), never the sentence.
- Give each number its own move (count-up, flip, drop, slide, push-in, slam). Place it where it does not cover the action (usually top third), with a soft shadow so it reads on any background.

## Ali's feedback log: 2026-12-21 (Yamini reel 12 "No cost EMI" v1, rated 2/10)
- v1 = 3D man on a sofa staring at his phone, phone screens held 5-6 s, only two 3D number labels. "You cannot visually explain what you're doing." "Not at all engaging."
- **The math IS the visual.** When the script explains money, animate the mechanism on the words: equations that build (₹30,000 + 1,500 − 1,500 = ₹30,000), percentages that compute (18% × 1,500 = 270), money moving between bank, seller and buyer, a bill that grows.
- **Variation every beat.** Each line gets a new idea that relates to it and hooks. No repeating "person, then phone, then person".
- **Code-built motion graphics first; Blender only when a shot really needs 3D.**
- **v2 (same day) also rejected:** the whole reel was numbers on a dark screen, no people, no background. "That's just numbers." CORRECT MIX: real, varied scenes (people, places, shop, bank, home) carry the reel; math motion graphics appear ONLY on math lines, layered over the scene. Never all-scene-no-math, never all-math-no-scene.

## Ali's feedback log: 2026-12-21 (gold making-charges reel, script + plan stage)
- "Your visual planning is so poor." A plan that says "bill close-up", "person at counter", "phone with app" is not a plan.
- Script first, visuals later: never send a visual plan until Ali locks the script. Ali rejected a numbers-scene hook ("same gold, bill 1 lakh vs 1.25 lakh") as not a real question.
- Plan every beat as: line, what the viewer sees (the mechanism as motion graphics), and why. Each beat a different idea; give one beat stillness on purpose.

## Ali's feedback log: 2026-12-22 (doctor health tips reel, his own face)
- Do not retouch or smooth his face. No pore or skin smoothing: keep the face natural, exactly as filmed. (A test smoothing looked plastic; he said leave that part alone.)
- 2026-12-22, doctor health tips v1 -> v2: "the first 5 seconds there is no edit, just me speaking." Samples Ali shows his audience must look worth it from second 1-2. Open with strong real visuals right after the first spoken words (v2: full-screen weighing scale and belly tape from 0.7 s), and no plain face stretch longer than about 2 s early on. Export at high quality (cut-out VP9 crf 10, final crf 13) so the picture stays clear.

## Ali's feedback log: 2026-12-22 (vlog 4 / Meta ad)
- When he names a platform or brand (Instagram, YouTube, Reelsdone), show its real logo on the word, in clean space beside him, never over his face.
- When he says an action like "approve", he wants a small matching animation (a tick) on the word.

## Ali's feedback log: 2026-12-23 (Yamini reel 17 "Loan insurance" v1, stock clips: rejected)
- "Edit like before reels, Rapido, IPL. Don't use your own instructions." Business with Yamini reels = the Blender 3D style (3D people and sets, gold 3D numbers, real photos only for real named places). No stock B-roll. Match the earlier reels' style before inventing a new one.

## Ali's feedback log: 2026-12-23 (Yamini reel 16 "Current bill" v1, stock clips + captions: rejected)
- Same feedback as reel 17: "Edit like before reels, Rapido, IPL... don't use your own instructions." The new voice file does not mean a new style. Yamini reels: open the earlier 3D reels' code first and copy that method.

## 2026-12-29: Ali on the 3D reels: "we need to be good at this, but we aren't"
- He sent six "say these 10 words" reels (rainy street, bird, Kashmir rally, racing game, fighter jet, night train). The words are real 3D techniques, and most of them are about LIGHT and SURFACE, not modelling: lit signs, wet reflective road, fog, bloom, motion blur, colour grade.
- Why ours looked weak: flat midday light in every scene, ray tracing off (no real reflections or bounced light), no motion blur, no grade, empty black shops, people with blank faces and stiff hands.
- Tested on the reel 24 opening (same scene, same camera): `Telugu-Business-Reels/blender/scripts/quality.py` (wet_night_street, rain, headlight, evening_room, engine) and `quality_test.py`. Clip: `blender/out/quality/before_after.mp4`.
- Working settings: EEVEE, 32 samples, ray tracing at full scale, motion blur .45, shadow pool 1024. Keep shadows on for only a few lights: too many gives "Shadow buffer full", missing shadows, and renders about 2.5x slower.
- Measured on an idle M5, 1080x1920: old look 0.6-1.2 s a frame; new look 2.4-3.7 s indoors, about 8 s on the wet street. Cycles (the most real) 8-20 s a frame, so use it for covers and single stills only.
- Lighting gives a big gain on streets, a medium gain on people, and almost none on table scenes. Table scenes need better objects and closer cameras. People need expressions, better poses and better models.
- One look per reel, chosen for the story (rainy night, golden evening, bright store). Not rainy night every time.
- Reach still follows the topic first (famous name + shocking number). Better 3D helps people stop and stay; it does not replace the topic.

## PRO 3D look: the steps for every Blender reel (Ali made this global, 2026-12-29)
1. **Moods first.** Split the reel into parts and give each part its own light (example, reel 24 v2: rainy night ride, blue evening doorway with warm light from inside, morning window sun on the table, golden street, bright store, evening home). Mix them; never one mood for the whole reel, never night by default.
2. **Light:** one strong warm key + weak cool fill. No flat midday light. Outdoors: low sun or lit signs, windows and street lamps.
3. **Surfaces:** ray tracing on, wet road or polished floor, uneven roughness. Skin less shiny. No blocky shapes: smooth profiles for round objects.
4. **People (MPFB):** `face` targets for a smile (`mouth-corner-puller`, eye slits), mixed race weights, weight .42-.5, long hair for women, curled fingers around held objects, heads turned to what matters. Never blank faces looking at the camera.
5. **Camera:** objects in the lower two thirds, numbers in the top third, no big empty table or floor.
6. **Finish:** motion blur (position START, so a cut never smears), light bloom, grade at encode (contrast 1.07, saturation 1.12, soft vignette).
7. **Speed:** one process per mood, two at a time (`render_blinkit24_v2.sh` is the template). Check stills at 40% with the numbers on top before the full run (`still_v2.sh`, about 1.5 minutes for all scenes).
- Traps: a lamp made by a helper may sit at the wrong place; clearing an object's animation keeps its last hidden state (set hide_render back to False).
- Learned on reel 24 v2: polished floors show area lights as an ugly blob (set the light's specular_factor to 0); check where every face looks (tilt the head to the task); grade slightly up (brightness .02, gamma 1.06) or it looks dull. A full 55 s reel in this look takes about 65 minutes to render, so tell Ali that at the start and keep rain/wet road to the opening shot.

## Ali's feedback log: 2026-12-31 (vlog 5)
- "I don't want captions" on vlogs, even when he pastes the full script or says "add all of those texts". Text on vlogs = the Reelsdone logo on the word and "Follow for more" at the end.
- "B-roll on the part where I am not there" = replace the background around him with a scene (cut-out method, `vlogs/vlog-05-dec31/src/edit.py`), using clips with no other people.
- Vlog 5: he rejected the gym scene placed behind him in the coffee cup selfie shot ("not good"). Leave face-to-camera shots like that with their real background.
