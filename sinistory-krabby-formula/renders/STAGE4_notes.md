# Stage 4: full render, thumbnails, upload kit

## Master
- `renders/sinistory_krabby_formula_FINAL.mp4` (kept out of git; sent directly)
- 1920x1080, 30 fps, H.264 High (two-pass 2900 kb/s, preset medium, tune animation), AAC 320 kb/s 48 kHz, faststart
- Length 15:36. Loudness and true peak are in the measurement block at the end of this file.

## How it was built (all scripts in `build/`)
- `plan.py`: the whole edit. Cold open is the approved Stage 3 edit, rebuilt frame-for-frame; the only change is that its final scroll is now the same scroll graphic the rest of the video uses.
- `tl.py`: frame-exact timeline, footage/graphics rendering, numpy audio mix.
- `gfx2.py`: chapter cards, scroll beats, red-circle freezes, quote card, CTA, harmful-label card, R to X letters.
- `render_full.py`: renders the 182 segments in parallel and concatenates them.
- `finish.py`: loudness (integrated to -14 LUFS, 4x oversampled limiter for true peak), final encode.
- `thumb.py`: thumbnails.

## Sources
- Episode footage: Internet Archive DVD images and their derived MP4s only (no subtitles burned in). SpongeBob on Parade and A Taste of Plankton came from the Season 13 and Season 15 DVD images (byte-range cut of the VOB, then verified with whisper and contact sheets).
- No stock, AI or newsreel footage was needed.
- Audio: Jeremy VO (ElevenLabs, stability 0.6, similarity 0.6), original character audio on every quoted line, synthesized SFX only (whoosh, pop, stamp, typewriter, ding, hit, record scratch, shutter). No music or beds.
- Footage under the VO is muted. Each quote clip is loudness-matched to sit about 1 LU under the narration.

## Verification
- Every VO take was transcribed back (faster-whisper) and matches the approved script (`research/vo_word_times/`).
- Every quote clip in the final mix was transcribed back from the mix itself. Five clips were found trimmed a little off on the first pass (two Patty Caper lines started/ended about a second early; three endings clipped the last word) and were re-timed from word timestamps (`research/clip_word_times/`).
- Contact sheets of every footage segment and every graphic were reviewed.

## Thumbnails (`thumbnails/`)
Real Patty Caper frame (Krabs' claw from the "ran out of the secret ingredient" scene). The bottle he holds is replaced by the SECRET FORMULA scroll with blurred lines; the front pincer is keyed from the same frame so it grips the scroll.
- A: scroll only
- B: scroll + red SOLVED stamp
- C: scroll + "IT'S NOT LOVE." (ragebait variant)

## Measurement (final MP4, ffmpeg ebur128, peak=true)
- Integrated: -14.1 LUFS
- True peak: -1.3 dBTP
- Loudness range: 3.6 LU
- 1920x1080, 30 fps, H.264 High, AAC LC 320 kb/s, 48 kHz stereo, 15:36.27, 353 MiB
