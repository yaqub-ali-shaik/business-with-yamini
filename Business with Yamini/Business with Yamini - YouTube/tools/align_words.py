"""Word timings for a Telugu+English voiceover from its exact script.
Usage: ~/.venvs/align/bin/python align_words.py voice.wav script.txt out.json
Uses Meta MMS forced alignment (ctc-forced-aligner). Output: [{word,start,end}] in seconds."""
import sys, json, re, torch
from ctc_forced_aligner import (load_audio, load_alignment_model, generate_emissions,
    preprocess_text, get_alignments, get_spans, postprocess_results)
wav, txt, out = sys.argv[1:4]
text = open(txt).read()
text = re.sub(r"<[^>]+>", " ", text)          # drop any break tags
text = re.sub(r"\s+", " ", text).strip()
dev = "cpu"
model, tok = load_alignment_model(dev, dtype=torch.float32)
audio = load_audio(wav, model.dtype, model.device)
em, stride = generate_emissions(model, audio, batch_size=8)
ts, tx = preprocess_text(text, romanize=True, language="tel")
seg, sc, blank = get_alignments(em, ts, tok)
spans = get_spans(ts, seg, blank)
words = postprocess_results(tx, spans, stride, sc)
json.dump([{"word": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in words],
          open(out, "w"), ensure_ascii=False, indent=0)
print(len(words), "words; last ends", words[-1]["end"])
