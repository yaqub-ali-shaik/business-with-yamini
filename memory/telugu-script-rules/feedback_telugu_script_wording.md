---
name: telugu_script_wording
description: "Word-choice conventions inside Telugu-track scripts — numbers spelled out 1-20, \"FREE\" never translated, no formal/Sanskrit-heavy words"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 0e0959f2-6897-49ba-ae7a-975243f2346e
  modified: 2026-08-23T08:28:05.050Z
---

Three standing word-choice rules for the Telugu-script text sent to HeyGen in this
track:

1. **Numbers 1-20 are spelled out as Telugu words, never digits.** E.g. "నాలుగు"
   (four), not "4". Ali corrected a draft that read "4 వారాల" (4 weeks) — should be
   "నాలుగు వారాల".
2. **"Free" is never translated** to ఉచితం/ఉచితంగా. Always keep the English loanword
   **FREE**, code-switched with a Telugu suffix where the grammar needs it (e.g.
   "FREEగా"), the same pattern as other loanwords already used in these scripts like
   లాంచ్ ("launch chesindi"). Ali corrected a draft that used "ఉచితంగా" — he was
   blunt that this had already come up before ("how many times should I say
   'UCHITANGA is not what you use'").
3. **No big, formal, Sanskrit-derived Telugu words** — e.g. "ప్రత్యామ్నాయం"
   (pratyamnayam, "alternative") or "న్యాయం"-type literary vocabulary. Use plain,
   everyday spoken Telugu instead — the same register as the loanword-heavy lines
   already in these scripts (లాంచ్ చేసింది, రన్ అవుతుంది), not textbook/formal Telugu.
   Ali flagged this as a repeat correction ("I already told you") during the
   "NVIDIA Magpie TTS" reel planning session (2026-08-12) — a script drafted with
   "ఇది ElevenLabsకి నిజమైన ప్రత్యామ్నాయం" got rejected for exactly this. In the
   same session he also corrected "సొంత కంప్యూటర్" (own computer) to use the
   English loanword **own** instead — "own కంప్యూటర్" / "own హార్డ్‌వేర్" — rather
   than the Telugu word సొంత, confirming the general "prefer the loanword a real
   speaker would actually say" instinct below.

**Why:** all three corrected live during reel-planning sessions ("Jio free AI
course" 2026-08-11 for numbers/FREE; "NVIDIA Magpie TTS" 2026-08-12 for formal
words) — each was called out as a *repeat* correction, meaning it's worth
checking scripts against this before Ali has to say it again.

**How to apply:** Before finalizing any Telugu script line for this track, scan for
(a) any digit 1-20 that should be spelled out, (b) any use of ఉచితం/ఉచితంగా and
replace with FREE, (c) any formal/literary/Sanskrit-heavy word — if it wouldn't
come up in casual spoken conversation, replace it with the plain everyday
equivalent (prefer a code-switched English loanword over a stiff Telugu one if
that's what a real speaker would say), (d) any "pay" line — it must read
"[thing] కోసం పే చేయడం ఆపేయండి", never any డబ్బు/పైసలు + కట్టడం construction.
Pairs with [[telugu_script_review]]
(Telugu is the only review artifact — get the wording right in that text, not in
an English aside) and [[telugu_hook_style]] (the same "keep it punchy and plain"
instinct applies to hook structure, not just individual words).

4. **Stat/speed-multiplier phrases can stay full English, code-switched into
   the sentence**, rather than being translated (numeral spelled as a Telugu
   word + Telugu adjective). Ali corrected a draft that had "ఇప్పుడు పద్నాలుగు
   రెట్లు వేగంగా రన్ అవుతుంది" (spelled-out "14 times faster") — he wants
   "14 times faster" kept in English inside the line, e.g. "ఇప్పుడు 14 times
   faster రన్ అవుతుంది" (OpenAI Ultrafast reel, 2026-08-14). This sits
   alongside rule 1 (numbers 1-20 spelled out) as an exception: when the
   whole stat phrase reads more naturally as an English chunk than a spelled-
   out Telugu one, code-switch the whole phrase rather than just the digit.

5. **Common English loanwords get written in Latin script, not Telugu
   transliteration** — e.g. "government" not "ప్రభుత్వం", "training" not
   "ట్రైనింగ్", "list" not "లిస్ట్", "apply" not "అప్లై", "process" not
   "ప్రాసెస్", "comment" not "కామెంట్". Ali corrected all of these live on
   the "Telangana 80K AI training" reel (2026-08-14) — same instinct as
   rule 3's "own కంప్యూటర్" example, just generalized: if the word is
   fundamentally English and a real speaker would say it in English anyway,
   write it in English/Latin letters inline with the Telugu suffix attached
   directly (e.g. "trainingలో", "listలో"), not spelled out phonetically in
   Telugu script. Applies broadly, not just to the specific words listed
   here — scan every script for Telugu-transliterated English words before
   finalizing.

6. **One fact per breath — don't cram two claims into one sentence with a
   comma splice.** On the "free-ai-tools-te" reel (2026-08-18), an early
   draft line read "OpenRouter లో 29 models FREE, Groq రోజుకి 14,400
   requests FREEగా ఇస్తుంది" (two separate facts joined by a comma) — this
   was split into two independent sentences (OpenRouter gets its own line,
   Groq gets its own line) before locking. Also prefer casual, high-frequency
   verbs over stiffer alternatives that still translate correctly but read
   less like natural speech — e.g. "వాడొచ్చు" (can use, casual contraction)
   over "వాడవచ్చు"/"ఉపయోగించవచ్చు", "దొరుకుతాయి" (are available/to be had)
   over a more literal "ఇస్తుంది" (gives) when the subject is "tools are
   available" rather than an entity actively giving something.

**Confirmed working (2026-08-18/19):** applying points 1-6 together (plus
[[telugu_number_rounding]]'s stat-rounding) on the "free-ai-tools-te" script
produced a HeyGen VO Ali called *"very natural and very very good i love
it"* — explicitly asked that this combination be applied "everytime" for
the same natural-sounding result. This is the strongest signal yet that the
project's "HeyGen Telugu TTS reads robotic" problem (logged in
`ALI-PREFERENCES.md`) is substantially a **script-writing** problem, not
(only) a TTS-engine problem — before assuming a voice/engine switch is
needed, first make sure every point in this memory was actually applied.

7. **"Pay" is always "పే చేయడం" — never "డబ్బు కట్టడం" or any other "money/పైసలు
   + కట్టడం" variant.** This was already logged once (from the NVIDIA Magpie
   TTS session) but got violated again on the "LTX 2.5" reel (2026-08-22)
   with "పైసలు కట్టడం" — a different noun (పైసలు instead of డబ్బు) but the
   same banned verb pattern (కట్టడం for "pay"). Ali was visibly frustrated at
   the repeat ("how many times should I tell you"). Ground truth,
   confirmed-good phrasing from `scripts/free-ai-tools-te.md`'s approved
   script: **"Claude కోసం పే చేయడం ఆపేయండి."** Always use this exact "[thing]
   కోసం పే చేయడం ఆపేయండి" template for the "stop paying for X" hook — do not
   substitute any other verb for "pay," ever, regardless of which noun
   (డబ్బు/పైసలు/money) would otherwise pair with it. Script for the word
   itself (Telugu పే vs Latin "pay") isn't the fixed part — Ali's own
   rewrite on the LTX 2.5 reel (2026-08-22) used Latin "pay చేయడం" — either
   rendering is fine since HeyGen TTS reads them the same; what's banned is
   the డబ్బు/పైసలు+కట్టడం construction, not the script of "pay" itself.

8. **Default to more English mid-sentence, not less — talk like a real
   bilingual Telugu speaker, not "achha" (pure/textbook) Telugu.** On the
   "LTX 2.5" reel (2026-08-22) Ali said explicitly: "use english words in
   middle talk as a native speaker not in achha telugu." Concretely this
   session: he wrote **"faces"** himself (not ఫేసులు), confirming even
   ordinary nouns should stay English where a real speaker would say them
   in English, not just the previously-listed action words. When in doubt
   between a Telugu word and its English equivalent, pick English — the
   bar is "would a real bilingual Telugu speaker actually say this word in
   Telugu," not "is there a Telugu word for this." Combined with rule 5,
   this generalizes rule 5 beyond the original word list (government,
   training, list, apply, process, comment) to essentially any noun.
   Also confirmed the "launch అయ్యింది" pattern (English verb + Telugu
   auxiliary, same shape as rule 3's "లాంచ్ చేసింది") is the natural way to
   say "just released/dropped" — prefer it over a pure-Telugu verb like
   వచ్చింది for that meaning.

9. **Rule 8 ("default to more English") is about which individual words
   code-switch, not about maximizing English density per sentence — cram too
   many English content-words into one line and it stops reading as Telugu
   at all.** On the "Claude 5 skills" reel (2026-08-23), a draft translated
   nearly every content word into English ("Claude usage ni 50% ... quality
   డ్రాప్ కాకుండా", "session లో ... projects, files", "codebase మొత్తాన్ని
   connect చేసి", "AI image workflows create చేస్తుంది") — Ali rejected the
   HeyGen VO outright: **"it is in english slang not at all telugu."** The
   fix was rewriting with full Telugu verbs/vocabulary as the sentence
   backbone (వాడకాన్ని, గుర్తుంచుకుంటుంది, తగ్గిస్తుంది, మారుస్తుంది,
   కలిపి) and English reserved for proper nouns (tool names) plus the odd
   word a real speaker genuinely wouldn't bother translating. Ali's own
   final edits on the corrected draft: "రెండో మెదడులా" → **"second
   brainలా"**, and "వర్క్‌ఫ్లోలను తయారు చేస్తుంది" → **"వర్క్‌ఫ్లోలన build
   చేస్తుంది"** — he left everything else (including Telugu-transliterated
   "క్వాలిటీ" rather than Latin "quality") untouched, confirming this is a
   per-word judgment call, not a blanket English-vs-Telugu-script rule.
   **How to apply:** when a line has multiple content words, translate the
   verbs and connecting vocabulary into real Telugu first, then pick at most
   one or two nouns/phrases per sentence that would genuinely stay English in
   real speech — don't let an entire clause's content words all be English
   with only Telugu grammar particles attached. If unsure, err toward more
   Telugu vocabulary and let Ali swap in the specific English words he wants,
   the way he did here.

Codified in `D:\Instagram telugu\CLAUDE.md` ("Content pipeline per reel" →
"Telugu word-choice conventions") as of 2026-08-11 — check it's still current
before relying solely on this memory.
