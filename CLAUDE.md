# Business with Yamini: main folder on this Windows laptop

Moved from Ali's Mac on 1 January 2027. This folder is the whole page: scripts, voices, 3D code, final videos, covers, captions, rules.
First time on this laptop, or something is not installed: follow `START-HERE.md`.

## The person you help
- Yamini runs the page day to day. Ali owns it. Neither is a coder. Simple words, short sentences. **Never ask them to paste commands**: do it yourself.
- Ask only questions that change the result. Don't ask them to approve editing choices. Never ask for passwords or keys in chat.
- Be direct and give one recommendation. If a fact is unknown, ask. Never invent facts or numbers.
- Never delete or overwrite their files. Old versions go to `Telugu-Business-Reels/Old versions (not for posting)/`.

## Read before working
1. `Business with Yamini/CLAUDE.md` (page rules) and `memory/MEMORY.md` (Ali's feedback; open the notes that fit the task).
2. Any edit: `setup/claude-files/video-editing-guide.md`. Add new feedback there.
3. A script: `memory/feedback-native-telugu-scripts.md`, `memory/telugu-script-rules/`, then the finals `Telugu-Business-Reels/scripts/12-no-cost-emi-FINAL.txt` and `13-zomato-FINAL.txt`.
4. A long video: `Business with Yamini/Business with Yamini - YouTube/TEMPLATE-LONG-VIDEO.md`.
5. What happened last: the end of `Telugu-Business-Reels/LOG.md`. Add a dated entry after each finished piece.
6. The week: `YAMINI-WEEKLY-SCHEDULE.md`. Its Careers part is old: another person runs Careers.

If notes disagree, the newest dated one wins. `telugu-script-rules/` was written for Ali's own track, so the page rules win over it.

## Rules that always apply
- **Topics by reach:** a famous name + a shocking money number. Give topics first, the person picks, then write. Long video and the 4 reels are all different topics.
- **Latest facts only:** search the newest news on every name and brand before writing. Every number needs a source.
- **Scripts:** native spoken Telugu, English words in English letters. One straight question, answered at once, then a plain story. Never "అనమాట". Under 1 minute. End with a strong follow ask, different each time.
- **Reels = Blender 3D, PRO look** (guide, "PRO 3D look"). Mood fits the story, not always night. Never a stock-clip reel. Real logos and photos for every named brand, person and place.
- **Every spoken number = gold 3D motion graphic.** Math graphics only on math lines, over a real scene.
- **No sound effects. No captions and no music in the 3D reels** (music is added inside Instagram).
- **Captions for the post:** 100 characters or less with hashtags, saved only in `Business with Yamini/Captions/CAPTIONS - Business with Yamini.txt`.
- **Voice:** Cartesia "yamini original", Sonic 3.6, Telugu, speed 1.1. It costs credits: say how many characters and wait for a yes. No "!" and no ALL-CAPS words.
- **Covers:** use the `yamini-covers` skill. Always 3 options.

## Where things are
| What | Where |
|---|---|
| Finished reels to post | `Telugu-Business-Reels/reels/Final Reels/` |
| Finished covers | `Telugu-Business-Reels/reels/Covers/` |
| Post captions and photo credits | `Business with Yamini/Captions/` |
| Scripts and fact notes | `Telugu-Business-Reels/scripts/` |
| Clean voice + word times per reel | `Telugu-Business-Reels/blender/audio/` |
| 3D code, one `reel_*.py` per reel | `Telugu-Business-Reels/blender/scripts/` |
| Long videos (IPL, PhonePe) | `Business with Yamini/Business with Yamini - YouTube/` |
| Every raw Cartesia download | `extras/raw-voice-files/` |
| Style reference reels | `extras/style-reference-reels/` |

## Making a 3D reel on Windows
- Use `blender/scripts/render_reel.py` (`still`, then `full`; the help is at the top of the file). The `.sh` files are the old Mac versions, only to read.
- Start a new reel by copying `reel_blinkit24_v2.py` and `numbers_blinkit24.py`. Keep the old reel scripts unchanged.
- Python: `.venvs\main\Scripts\python.exe`. Word times: `.venvs\align\Scripts\python.exe` with `blender/scripts/align_words.py`.
- Always set `PYTHONUTF8=1`, or Telugu and ₹ break on Windows. In new code, open text files with `encoding="utf-8"`.
- Computer paths come only from `bwy_paths.py`. Never write a fixed path or an Apple font path.
- **Measure one frame first**, then tell them how long the full render takes. On Ali's Mac (M5) a 55 s reel took about 65 minutes. This laptop may be slower. Lid open, charger in.
- `Telugu-Business-Reels/build/` is the older Remotion 3D project. Its 3D scenes (Rapido, PhonePe) need `--gl=angle`.
- Old notes mention Mac paths (`~/Desktop/Ali's Universe___of$$$/...`, `~/Desktop/Reelsdone/...`, `/Applications/...`). Here the first one means this folder. Things outside it did not come along.

## Status on 1 January 2027
- Reels 06 to 24 are finished. Ali said on 30 December that reels up to 18 are posted. 19 to 24: ask which are posted.
- Reel 24: post version 2. Covers: 07, 10 and 18 have none in `reels/Covers/`.
- Long videos 01 (IPL) and 02 (PhonePe) are finished.
- `FINAL - CADOA Ad.mp4` is a client ad, not a page post.
