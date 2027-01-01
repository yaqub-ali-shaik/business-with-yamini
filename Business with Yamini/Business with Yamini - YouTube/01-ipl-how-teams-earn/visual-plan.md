# IPL video: how we make the visuals (plan, 2026-12-15)

Rules: 1920x1080, 30 fps. Long-video rules: no captions, no on-screen text, no sound effects, soft music only where it dips. Read ~/.claude/video-editing-guide.md before building.

## Hard rule: no real IPL match footage, team logos or player photos
Match clips belong to BCCI/JioStar. YouTube's Content ID would claim or demonetise the video, and repeat claims put the channel at risk. We show the idea, not the broadcast. Team colours (SRH orange, CSK yellow, RCB red, MI blue) are enough for people to recognise teams.

## Three sources

### 1. Real footage from Pexels (~50% of screen time)
Checked by eye on 2026-12-15.
- Good and Indian: night cricket stadium aerials, Mumbai/Agra maidan cricket, Indian fans at night, stadium aerials, Hyderabad city, Indian cash counting, city skylines (New York, Cape Town, Dubai, London) for the global part.
- Weak: packed IPL-style stadium with jerseys, rain stopping a cricket match, auction hall, Indian family watching cricket on TV. These go to Blender or AI.

### 2. Blender 3D (~30%): the money explainers, the heart of this video
Built from the Blender pipeline Ali liked on the reels (real references, real textures, calm camera, no shake, no floating objects). Every scene is different; none repeats a treatment.
1. **One ball = ₹49 lakh:** a ball leaves the bowler's hand in slow motion and lands on the pitch as a stack of ₹500 bundles.
2. **The money river (one world that grows through the video):** brands → TV tower → BCCI building → splits into 10 streams to 10 team houses in team colours. Comes back at the end as a full loop, with the viewer's TV at the start.
3. **10-second ad:** a living room at match time; when the over ends, a sand timer under the TV pours notes for exactly 10 seconds.
4. **Gaming ban:** a shelf of ad slots; the biggest block is pulled out, a gap appears, then many smaller blocks rush in and fill it.
5. **Trophy vs one player:** a balance scale with the trophy on one side and one player's money on the other; it tips to the player.
6. **Green's ₹25 crore vs ₹18 crore:** bundles slide towards a player; a slice stops and slides off to a separate box.
7. **Rain:** a stadium at night, rain starts, covers come out, lights on empty seats, the money pile beside it drains.
8. **SRH growth:** a small orange pile from 2012 grows into a tower.
9. **Global teams:** a 3D globe with threads from Hyderabad and Mumbai to Cape Town, New York, Dubai and London.
10. **Jubilee Hills land:** ten fixed plots on a hill; buyers keep arriving and the plots rise in value (height).

### 3. AI video shots (~15-20%), only where Pexels and Blender can't do it well
Packed Indian stadium at night with an orange crowd, rain covers pulled across a cricket ground, an auction hall with paddles, an Indian family watching a match on TV. Generic people only: no real players, no logos. HeyGen costs credits, so Ali approves before each batch.

## Steps after Ali sends the audio
1. Time every line (Whisper, short pieces).
2. Beat sheet: every line gets footage / 3D / AI / nothing, with the reason.
3. Download the Pexels clips (conformed to 1080p, 30 fps).
4. Build the Blender scenes; check stills and contact sheets before any render.
5. AI shots (after Ali's OK on credits).
6. Assemble, check frames across every part, send to Ali.

## Time (honest)
About 4-5 minutes of 3D = about 8,000 frames. At about 3 s a frame (enough samples so nothing flickers) that is about 6-7 hours of rendering, so it runs overnight. I'll measure on the first scene before promising a time. First video: about 3-4 days end to end; later videos get faster because the money river, people and rooms are reused.
