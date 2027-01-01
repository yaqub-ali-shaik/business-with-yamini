---
name: yamini-covers
description: Make Instagram reel covers and YouTube thumbnails for Business with Yamini. Use whenever a cover, thumbnail or cover photo is asked for. Use this instead of ig-cover's own design rules.
---

# Business with Yamini covers
`ig-cover` is only the renderer and checker here. Where its rules differ, this file wins. All paths are inside the main Yamini folder.

## Steps
1. **Always 3 options, side by side.** The person picks one and asks for changes. Never overwrite: new folder per round (`r1`, `r2`, ...), then `FINAL/`.
2. **Picture:** a photoreal Gemini scene of the topic (gemini.google.com in Chrome, Pro account). Ask for "no people's faces, no text". One prompt after another in the same chat, not in parallel tabs. Gemini refuses famous people and currency notes: add those in code.
3. **Remove the Gemini star** bottom-right on the original download. Reuse `clean()` in `Telugu-Business-Reels/covers/23-movie-ticket/build23.py`.
4. **Real logo** of the brand on top, and on the object in the scene when it fits.
5. **Title:** 2 short lines, white + gold, Anton with Noto Sans Telugu, usually a name or number, then a Telugu question. Only real numbers from the video. ₹, never $.
6. **Build:** copy the newest script, `Telugu-Business-Reels/covers/24-blinkit/build24.py`. It makes the HTML and renders it with `~/.claude/skills/ig-cover/scripts/cover.mjs` (brand `yamini`). Fix until it says READY, then look at the picture yourself.
7. **Final:** save in `covers/<reel>/FINAL/` and copy to `Telugu-Business-Reels/reels/Covers/COVER - NN - Topic.png`.

## What Ali picked (learn the pattern)
- **A person from behind + a question** wins most: RCB fan with hands on head (20), SRH fan with flag (11), rider in the rain "₹184 CRORES / profit ఎలా వచ్చింది?" (24), son with his father's passbook "నాన్న ACCOUNT / money ఎవరికి?" (19), auto driver "COMMISSION ₹0" (06).
- **Famous-name reels:** real faces and two numbers compared: Jadeja ₹18 CR vs Dhoni ₹4 CR (21); Nagarjuna photo "₹40 CRORES?" (22).
- **A clear object with real numbers:** torn ticket ₹28 / ₹72 (23), glowing bulb "+₹220" (16), LOAN paper hiding an INSURANCE sheet (17), one biryani split ₹200 / ₹220 (13), stopwatch and ball "10 SECONDS / ₹18 LAKHS" (08), phone with a 0% EMI tag (12).
- **Rejected:** frames from the reel, app screens, drawn or plastic 3D covers, strips, cards, pale colours, old photos of players.

## YouTube thumbnails
Reference: `extras/youtube-thumbnails/ipl-how-teams-earn/FINAL/`. Gemini makes only the background. Real current official photos big on left and right, logo top-centre, short title plus a Telugu question. Text never covers a face.
