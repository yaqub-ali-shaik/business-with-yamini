# START HERE: set up this Windows laptop (for Claude)

Do these steps yourself. Tell the person only when they must click or sign in. This was prepared on a Mac and **has not been run on Windows yet**, so check each step and fix what differs.

0. **Came from GitHub?** While the repository is public, no GitHub login is needed. If it is private, the person signs in to GitHub first (`gh auth login`, in the browser, an account Ali gave access to). Clone it to `C:\Yamini` with `git config --global core.longpaths true` set. Then get the big files: `python setup\get_media.py` (about 25 GB, safe to run again). If it says some packs are still being uploaded, carry on with the setup and run it again later; `check_files.py` lists those files as missing until then. Without this step there are no videos, voices or 3D textures. Do it after step 3 if Python is not installed yet; run step 3 again only if it showed errors.
1. **Folder.** It should be `C:\Yamini`. A short path avoids Windows path-length errors. Check about 60 GB free before the big download.
2. **Look at the laptop.** Graphics card, memory, Windows version. The 3D reels need a real graphics card for a good speed. Say plainly if it will be slow.
3. **Run the setup:** `powershell -ExecutionPolicy Bypass -File setup\setup-windows.ps1`. It installs Git, Node, Python 3.12, uv, FFmpeg, Chrome and Blender, makes the two Python folders, links the footage, and puts the skills, guide and 3D people in place. It is safe to run again. Programs just installed may need a new terminal.
4. **Blender must be 5.3** (the Mac used 5.3.1). If another version came, get 5.3.x from blender.org/download/releases.
5. **3D people add-on (MPFB 2.0.18).** The setup copies it. Test: step 9. If it does not load, install "MPFB" from Blender > Preferences > Get Extensions, then copy `setup\blender-addon\mpfb-user-data\data` again, because it holds our own Indian skins and hair.
6. **Number font.** The Mac used Apple's SF font, which may not be used on Windows. Montserrat is in place, so everything works. The closest match to the old look is **Inter**: ask the person, download the variable `Inter[opsz,wght].ttf` from github.com/google/fonts (ofl/inter), then run
   `.venvs\main\Scripts\python.exe setup\use_inter.py <the downloaded file>`
7. **`.env` file:** if it is missing, copy `.env.example` to `.env`. **Pexels key** (only for long videos). No key was copied. The person makes a free one at pexels.com/api and puts it in the `.env` file here after `PEXELS_API_KEY=`. Never ask for it in chat.
8. **Sign-ins, done by the person:** Cartesia (voice "yamini original" must be in that account), Gemini for cover pictures, Instagram / Meta Business Suite, YouTube Studio.
9. **Test picture:**
   `cd Telugu-Business-Reels\blender\scripts` then `..\..\..\.venvs\main\Scripts\python.exe render_reel.py still reel_blinkit24_v2.py --parts night table --out windows_test`
   Open `..\out\windows_test\sheet.jpg`. Good = a rider on a wet night street and a table with coins and chips packets, no pink or missing surfaces. Tell them the seconds per frame.
10. **Test a long-video picture:** in `Business with Yamini\Business with Yamini - YouTube\engine` run `npx remotion still src/index.ts PhonePe test.png --frame=2000 --scale=0.4`
11. **Optional frames** are not on GitHub (114 GB). Only if they were copied from a USB drive: Run `.venvs\main\Scripts\python.exe setup\restore_frame_links.py`. It rebuilds 23,517 repeated frames without using more space (C: must be NTFS, which is normal).
12. **Check the copy:** `.venvs\main\Scripts\python.exe setup\check_files.py`. It compares every file with the list made on the Mac.

Then read `CLAUDE.md` and tell the person, in simple words, what is ready and what is next.
