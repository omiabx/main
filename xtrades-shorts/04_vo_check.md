# VO check (MP3s recorded Dec 7, 2026, 22:31–22:33 UTC, same day as the research, so no number re-check needed)

| File | Script | Length | Loudness (raw) |
|---|---|---|---|
| vo/vo_tsla.mp3 | 1 TSLA stop-loss | 62.4s | −18.8 LUFS |
| vo/vo_avgo.mp3 | 2 AVGO IV crush | 68.5s | −18.9 LUFS |
| vo/vo_wolf.mp3 | 3 WOLF short selling | 65.5s | −18.9 LUFS |
| vo/vo_spy.mp3 | 4 SPY VIX | 67.0s | −19.1 LUFS |
| vo/vo_sitm.mp3 | 5 SITM split | 62.4s | −19.2 LUFS |

Every file is inside 55–75s. The final mix will bring loudness up to about −15 LUFS.
Transcribed with Whisper medium.en (word timestamps in vo/*.words.json). Suspect spots were re-checked with small.en and large-v3.

## Misreads
1. **CTA "Xtrades server" → "X-Trade server" in all 5.** All three models hear "X-Trade server" in every file. The sibilant at "server" is the length of a single /s/ (~0.11s, vs ~0.13s for the "s" in "sold"), so the "s" of "trades" is gone. **Fix: re-record the CTA once and splice it onto all five.**
2. **SPY spoken as "S-P-Y" or "S and P-Y"?** ASR writes "S&P Y" at 0:35.0 and 0:52.1 in vo_spy. Timing fits letters (0.78s) but isn't conclusive. **Needs a quick listen.**
3. **WOLF read as the word "wolf"** at 0:46.4 in "My bias on WOLF". Traders say it that way, so I'd keep it.

## Not misreads (ASR artifacts)
- "Cytime / SciTime / Sightime" is the ASR spelling of "Sigh-time", which is the correct pronunciation.
- "server," after "October" in vo_wolf (p=0.03) is a Whisper hallucination. Both clip re-checks read "…in October, but it isn't signed yet."
- "Links in the caption" vs "Link's" are homophones.
- TSLA / AVGO / SITM come through as spelled-out tickers.

## Pacing notes (fine to keep)
- vo_wolf: Jeremy pauses after "at once" and after "down seven percent". It sounds like a full stop, but the words are all there.
- vo_avgo: there's a slight full stop before "and traders call this I-V crush".
