---
name: telugu_number_rounding
description: "Large stat numbers spoken in Telugu VO get rounded to spoken Telugu word-form (or cut entirely), not read out as exact digit strings, even when the number is well above 20"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 7491caf0-6424-47b4-805c-bca383487404
  modified: 2026-08-20T16:29:45.514Z
---

Refines [[telugu_script_wording]]'s "numbers above 20 stay as digits" rule.
On the "1,63,427 tech layoffs" reel (2026-08-12), Ali edited a draft that
had exact multi-digit stat numbers in the spoken VO lines:
- "1,63,427" → rounded to spoken word-form "లక్షా అరవై వేల" (one lakh sixty
  thousand)
- "16,756" → rounded to spoken word-form "పదహారు వేల" (sixteen thousand)
- "91,215" → cut from the line entirely (kept only "సగానికి పైగా" / "more
  than half," dropped the exact figure)

I additionally applied the same word-form rounding to a same-pattern number
he hadn't marked (TCS's 23,460 → "ఇరవై మూడు వేల") for internal consistency —
not yet confirmed as something he wants generalized, flag before assuming.

**Why:** a 5-6 digit exact number read aloud by TTS sounds robotic/unnatural
and is hard for a viewer to absorb by ear — a rounded spoken word-form (or
dropping the number and keeping just the comparative claim, like "more than
half") lands better in a punchy short-form VO. The exact digit still belongs
on the on-screen stat card/typecard — the visual is the receipt, the voice
is the punch.

**How to apply:** For any Telugu-track script with large stat numbers (the
kind common in news/data reels), don't default to reading exact digits just
because they're above 20. Prefer: (a) round to a natural spoken Telugu
word-form for numbers in the thousands/lakhs (వేలు/లక్షలు), or (b) cut the
exact figure from the VO line altogether if a comparative phrase carries the
point ("more than half," "over X thousand"). Keep the exact reported digit
on the matching on-screen typecard/specsheet regardless — on-screen text
still stays literal/exact per this project's English-visuals rule. Pairs
with [[telugu_script_wording]] and [[telugu_hook_style]].

**Confirmed generalized (2026-08-18/19), not just a live-evolving guess
anymore:** on the "free-ai-tools-te" reel, "14,400" (Groq requests/day) was
rounded to "పధ్నాలుగు వేలకు పైగా" (more than fourteen thousand) and
"1,000,000" (Cerebras tokens/day) was rounded to Indian-numbering "పది లక్షల"
(ten lakh) rather than "1 మిలియన్". Ali's own reaction to the resulting
HeyGen voice: *"this voice is very natural and very very good i love it make
sure you update this feedback so i get same slang or same natural voice
everytime"* — explicit confirmation this technique (plus the sentence-level
naturalness work in [[telugu_script_wording]]'s new point 6) is what makes
the TTS sound native rather than robotic. Apply on every script going
forward, not just when a number pattern obviously matches a past example.
