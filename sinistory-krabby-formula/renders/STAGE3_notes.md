# Stage 3: style test (cold open)

**File:** `renders/STAGE3_style_test_cold_open.mp4` (kept out of git; sent directly)
**Spec:** 1920×1080, 30 fps, H.264 High + AAC 320k 48 kHz, 80.0 s
**Loudness (measured on the final MP4):** −14.0 LUFS integrated, true peak −2.1 dBTP, LRA 2.6 LU

## What's in it
| Time | Picture | Sound |
|---|---|---|
| 0:00 | Pinned Polaroid on navy, "Patty Caper (2008)" | VO 1, shutter |
| 0:05 | SpongeBob opens the empty case; guard with the delivery case | VO 1 |
| 0:09 | "$1.99 per delivery" card | stamp |
| 0:11 | Patty Caper clip with the episode tag | Mr. Krabs + Policeman, original audio |
| 0:26 | Handcuffs, courtroom, Judge Trout, the chair, free patties, cops laughing | stamp, VO 2 |
| 0:39 | Guard wall, scanner, delivery truck under police helicopters | VO 3 |
| 0:46 | Training Video lead-in with the episode tag | VO 3 |
| 0:51 | "Okay, the secret formula is..." then black | original audio, record scratch |
| 0:55 | Transcript search typed, 150 pages stamped, film strip, 1999–2025 timeline | VO 4, typewriter, pops, shutter |
| 1:17 | Whoosh to the blurred SECRET FORMULA scroll, held two seconds with no voice | whoosh |

## Sources (no burned-in subtitles)
- Patty Caper: Internet Archive item `spongebob-next-100-disc-01`, "spongebob next 100 disc 01.iso" (DVD image), byte ranges 4,030,000,000 to 4,577,062,912, read straight from the image (VOB, MPEG-2, deinterlaced with bwdif).
- Krusty Krab Training Video: Internet Archive item `spongebob-first-100-disc-06`, "spongebob first 100 disc 07.mp4" (the Archive's own MP4 of that DVD image), 4,126.80 to 4,135.00 s. In the disc 07 image the episodes are stored out of play order, so I took this 8-second clip from the Archive's MP4 instead. The picture is slightly softer.
- Voiceover: ElevenLabs, Jeremy (snODv2VnG1inLn1Ba0dk), Multilingual v2, stability 0.60, similarity 0.60, one take per line.
- SFX: synthesized from scratch by `build/sfx.py`. No samples, no music, no ambience.

## Choices to confirm
1. 4:3 footage fills the 16:9 frame (cropped, framed per shot), like *Plankton vs Krabs*. The other option is pillarboxing on black.
2. Footage under the VO is muted. The only show audio heard is the quoted lines.
3. The test runs 80 s rather than 60. It ends on the silent scroll beat so you can judge the change you asked for.
