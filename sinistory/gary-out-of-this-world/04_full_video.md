# Stage 4: Full video

**Files:** `renders/full_upload.mp4` (sent; 3.0 Mbps two-pass, 366 MiB, to fit the 400 MiB chat limit) and `renders/full_master_crf17.mp4` (master, 613 MiB, not sendable here). Neither is in git. Subtitles: `full_video.srt` (290 cues, built by `tools/make_srt.py` from the VO word timings and the EDL; character lines use the verified script wording).
**Specs:** 15:41.8, 1920x1080, 30 fps, H.264 High, AAC 320k stereo 48 kHz, −13.8 LUFS integrated, −1.4 dBTP, LRA 3.9 LU
**Edit:** 215 shots, 28 original-audio clips, 62 synthesized SFX. No music, ambience or noise beds.
**Voiceover:** ElevenLabs eleven_v4, Jeremy (snODv2VnG1inLn1Ba0dk), stability 0.60, similarity 0.60, English. Nine section takes in `media/vo/full/`; the cold open is the approved style-test take.

## How it's built
- `tools/build_full.py` holds the edit list. Every shot, clip insert and SFX is anchored to a phrase in the voiceover's word timestamps (`media/vo/full/*.words.json`, aligned with `tools/align_vo.py`), so re-voicing a section only needs a new words file.
- `tools/sinlib.py` holds the shared helpers (textures, polaroids, index cards, footage reader, SFX synths, mastering). `tools/fullgfx.py` adds the new graphics: search windows, fact cards, the obituary clipping, the snail-eye diagram, the fake end screen, the ranking and FIGHT ME cards, the red-string board, the record pans, the word-by-word quote and concept-art stills.
- Render: `--chunk I 4` in four parallel processes, then `--assemble 4` concatenates the chunks, mixes the audio and masters it. Clips are matched to the voiceover's active-speech level; the master is gain plus an oversampled limiter.

## Chapters (for the description)
| Time | Chapter |
|---|---|
| 0:00 | Cold open |
| 0:49 | Part 1: Who actually runs the pineapple? |
| 3:35 | Part 2: He knows exactly what he's doing |
| 6:33 | Part 3: Is Gary even a snail? |
| 9:34 | Part 4: Where did Gary come from? |
| 11:34 | Part 5: The file |
| 14:44 | Ending: Chatterbox Gary |

## Sources on screen
- Episodes: DVD rips from the Internet Archive (as in Stage 2). **Have You Seen This Snail?** and **Karate Island** only exist there as copies with burned-in closed captions. Those shots are cropped from the top of the 4:3 frame, which keeps the caption line out of the 16:9 picture. The "Run!" clip is the photo shot at 1254.72–1256.28 (whisper: "Run!" at 1255.0).
- Archival: Universal Newsreel, 1958 Explorer I launch (Internet Archive, universal_newsreels, public domain), bug "UNIVERSAL NEWSREEL · 1958 · PUBLIC DOMAIN".
- Exhibits: the Copyright Office record screenshot (PRE000011276) and Kristina Vardazaryan's portfolio images, each with a source label.
- Cards cite their sources on screen: NPR / The Hollywood Reporter (Hillenburg), Natural History Museum London (snail eyes), NIH StatPearls and PubMed 27285461 (cone snails).
- No stock or AI footage. The cards, diagram, board and stars are drawn in PIL.

## Line I couldn't cover exactly
- "In the real movie, Gary still gets kidnapped". The snail-napping scene isn't in the Sponge on the Run files on hand (parts 1–10 checked, 3–5 included). That line plays over Plankton's lab (part 3) and the heralds in Poseidon's palace (part 6), and the Poseidon clips follow.

## Thumbnails
`tools/thumbs.py` builds both from Chatterbox Gary (2018) frames: Gary is keyed off the plain blue backdrop at 135.6 s.
- **A** (for "Gary is out of this world (LITERALLY)"): green alien Gary with glowing eyes in a tractor beam, text "NOT A SNAIL".
- **B** (for "Why Gary Isn't Really a Snail..."): giant Gary with red eyes and angry lids behind a burning Bikini Bottom (dream frame at 142.0 s), text "RUN.".

## Verification
- ffprobe: h264 High 1920x1080 30 fps yuv420p, AAC LC 48 kHz stereo, 941.83 s.
- ebur128 on the final file: −13.8 LUFS, true peak −1.4 dBTP.
- Each render chunk's frame count matched the edit list (7111 + 7030 + 7328 + 6786 = 28,255).
- Contact sheets of every shot (middle frame), re-checked after fixing about 30 B-roll picks.
- Clip loudness against the surrounding voiceover: all 28 within about ±1.5 dB of active-speech level, except the Treats! 4 a.m. line (VO before it is louder because of the stamp hit).
- Whisper (small.en) transcript of the final audio against the voiceover script: every voiceover word is there. The only two gaps are numbers Whisper writes as digits ("1,180", "27th, 2020").
