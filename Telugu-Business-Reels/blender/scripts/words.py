import sys, json, subprocess, tempfile, os
import mlx_whisper
wav, out = sys.argv[1], sys.argv[2]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
words = []; t = 0.0
while t < dur:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        p = f.name
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-t", "7", "-i", wav, "-ar", "16000", "-ac", "1", p])
    r = mlx_whisper.transcribe(p, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="te", word_timestamps=True, condition_on_previous_text=False)
    os.remove(p)
    for s in r["segments"]:
        for w in s.get("words", []):
            a = w["start"] + t
            # keep only words whose start lies in this chunk's own window (avoid overlap duplicates)
            if (t == 0 or w["start"] >= 0.25) and w["start"] < 6.5:
                words.append({"w": w["word"].strip(), "s": round(a, 2), "e": round(w["end"] + t, 2)})
    t += 6.5
json.dump({"duration": dur, "words": words}, open(out, "w"), ensure_ascii=False, indent=0)
print(dur); print(" ".join(f'{x["w"]}@{x["s"]}' for x in words))
