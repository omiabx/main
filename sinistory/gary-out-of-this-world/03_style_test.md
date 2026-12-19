# Stage 3: 60-second style test (cold open + start of part one)

**File:** `renders/test60.mp4` (git-ignored; I sent it to you directly)
**Specs (measured):** 57.6 s, 1920x1080, 30 fps, H.264 (CRF 17), AAC 320k stereo, **-13.9 LUFS integrated, -1.4 dBTP**.
**Built by:** `tools/build_test60.py`. Every frame is drawn in Python and piped to one encoder; the same pipeline will render the full video.

## What's in it
| Time | Shot | Source |
|---|---|---|
| 0:00 | Gary next to SpongeBob's shoes | Sleepy Time, s1d2 8056 |
| 0:03.6 | Gary and SpongeBob on the floor | Your Shoe's Untied, s2d1 666 |
| 0:06.1 | Polaroid "Sleepy Time, 2000" on navy (shutter) | s1d2 8150 |
| 0:07.9 | SpongeBob's spirit at Gary's dream bubble | s1d2 8155 |
| 0:10.3 | Dream Gary in his robe | s1d2 8180 |
| 0:13.4 | Gary reading from the book, slow push-in | s1d2 8195 |
| 0:17.4 | **Real line:** "Beware of your wandering eye, you little poriferan." | s1d2 8226.3 to 8229.9 (verified in Stage 2) |
| 0:21.0 | Dictionary index card, typed in, red underline on "the sponges." (typewriter, pop) | graphic |
| 0:24.9 | Gary raising a finger | s1d2 8210 |
| 0:28.1 | SpongeBob with his untied shoes, then a close-up | s2d1 680 and 683 |
| 0:33.2 | Record scratch, then inside Gary's shell | Pineapple Invasion, s9d4 4586 |
| 0:37.8 | Copyright record on navy, "U.S. GOVERNMENT RECORD" stamp on "government" (whoosh, stamp) | the real record screenshot |
| 0:43.7 | Close-up: "Gary the Snail" highlighted on "Gary's", then a pan to "ancient god Galcatacus" on "ancient" | same screenshot |
| 0:48.9 | Light bulb pops out of Gary's eye | s9d4 4463 |
| 0:52.1 | Chapter card "PART 1 / WHO ACTUALLY RUNS THE PINEAPPLE?" on parchment (whoosh) | graphic |
| 0:55.9 | Gary reading the paper in the armchair, red marker circle on "Gary" | s9d4 4318 (freeze, slow zoom) |

## Rules followed
- **Voiceover:** ElevenLabs, Jeremy (snODv2VnG1inLn1Ba0dk), **eleven_v4** (the model the channel's past videos used), stability 0.60, similarity 0.60, language en. One take, 51.7 s. Earlier tests on multilingual_v2 and v3 were rejected as not matching the channel.
- **Sound:** no music, ambience or noise beds. The episode footage under the voiceover is muted. The only episode audio is the quoted line. All the effects (shutter, typewriter, pop, record scratch, whoosh, stamp) are synthesized from scratch in the script.
- **On-screen look:** taken from Family Trees (navy and parchment textures, polaroid with a marker caption, index card, red stamp, typewriter labels, the small "EPISODE · YEAR" bug bottom-left, red marker circle). The fonts are Anton, Special Elite, Courier Prime and Permanent Marker, all open-licence.
- **Episode footage:** 4:3 episodes (seasons 1 and 2) are cropped to 16:9 and framed per shot. No stock or AI footage.

## Notes
- Whisper hears Jeremy's "Poriferan" and Gary's "poriferan" the same way ("Peripheron"), so the pronunciation should match the episode. Worth one listen.
- Each cut sits on a word boundary from ElevenLabs' word timestamps. The episode line is inserted after "Then he says this." and a 0.4 s gap opens before "And the more you dig…" for the record scratch. The renderer reads the word timestamps from `media/vo/test60_vo_v4_words.json` and derives every cut and SFX hit from them, so a new take only needs a new words file.
- ElevenLabs cost: 374 credits per 54-second take (same for v2 and v3).
