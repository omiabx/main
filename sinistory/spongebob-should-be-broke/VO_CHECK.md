# Voiceover check (ElevenLabs, Jeremy)

Every uploaded file was transcribed (faster-whisper medium.en, word timestamps) and aligned
word for word against the six VO chunks in SCRIPT.md. Flags were then re-listened with a
second, windowed transcription (tools/vo_spot.py).

| Uploaded file (ElevenLabs time stamp) | Chunk | Match | Length | Used |
|---|---|---|---|---|
| 29b82caf (20:59:24) | 1 | 92.8 % | 1:46.8 | yes |
| 85a9fc1d (21:00:38) | 2 | 98.1 % | 2:53.6 | yes |
| 66313ae9 (21:04:51) | 3 | 98.2 % | 1:42.2 | yes |
| c6c1fd82 (21:05:20) | 4 | 99.3 % | 2:08.6 | yes |
| 53bd79f5 (21:06:09) | 5 | 98.9 % | 1:16.8 | spare take |
| 303542bb (21:06:49) | 5 | 98.2 % | 1:16.7 | yes (later take) |
| 6c36af03 (21:07:18) | 6 | 98.4 % | 0:43.1 | yes |

No wrong or missing files: all six chunks are covered, chunk 5 twice.
The lower score on chunk 1 is numerals only ("2001" vs "two thousand one" and so on).

## Real differences
- **Chunk 1 at 0:14.36**: script "he **moves** straight on", read as "he **moved** straight on" (confidence 0.97).
  The meaning doesn't change. Re-generate the line only if you want the present tense back.

## Checked and fine (transcriber artifacts, not misreads)
- Chunk 3 at 0:57.9: "Decades! On a nickel!" is there (the full-file pass dropped it).
- Chunk 5 at 0:25.2: "for free" is there in both takes.
- Chunk 3 at 1:10.8 "cent" heard as "scent", chunk 2 at 0:42.3 and chunk 3 at 1:37.6 "Krabs's" written "Krabs'",
  chunk 4 at 0:57.1 "One Krab's Trash" written "Krabs' trash", chunk 3 at 0:03.4 "what ever" written "whatever": spelling only.
- All numbers are read the way the script spells them.
