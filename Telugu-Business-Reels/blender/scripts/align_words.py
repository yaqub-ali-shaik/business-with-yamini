"""Exact word times for a finished voice file from its script text (align venv).
~/.venvs/align/bin/python align_words.py <wav> <script.md> <section number> <out.json>"""
import sys, re, json, torch
from ctc_forced_aligner import (load_audio, load_alignment_model, generate_emissions, preprocess_text, get_alignments, get_spans, postprocess_results)
wav, md, sec, out = sys.argv[1:5]
t = open(md).read()
txt = re.search(r"(?ms)^## " + sec + r": [^\n]*\n\n(.*?)\n\nOther", t).group(1).strip()
model, tok = load_alignment_model("cpu", dtype=torch.float32)
wf = load_audio(wav, model.dtype, model.device)
em, stride = generate_emissions(model, wf, batch_size=4)
ts, tx = preprocess_text(txt, romanize=True, language="tel")
seg, sc, bl = get_alignments(em, ts, tok)
spans = get_spans(ts, seg, bl)
r = postprocess_results(tx, spans, stride, sc)
json.dump([{"word": w["text"], "start": round(w["start"], 2), "end": round(w["end"], 2), "score": round(float(w["score"]), 2)} for w in r], open(out, "w"), ensure_ascii=False, indent=0)
print(len(r), len(txt.split())); print(" ".join(f'{w["text"]}@{w["start"]:.2f}' for w in r))
