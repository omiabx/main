# Stage 4: full render

**File:** `who_really_runs_bikini_bottom_final.mp4` (kept out of git, 861 MB)

- **Picture:** 15:37, 1920x1080, 30 fps, H.264 (crf 19, maxrate 12M, about 7.1 Mbps).
- **Sound:** AAC 256k at 48 kHz.
- **Loudness:** −14.2 LUFS integrated, −1.3 dBTP true peak (measured on the final MP4).
- **Sent copy:** `who_really_runs_bikini_bottom_upload.mp4` (376 MiB) is a two-pass re-encode at 3.1 Mbps video, made to fit the chat upload limit. Same audio, same loudness. Also kept out of git.

## How it was built

- `tools/s4edl.py`: the edit list.
  - The nine narration files are cut at phrase boundaries, snapped to the quietest point.
  - 37 show clips play with their original audio.
  - 207 shots in total.
- `tools/s4render.py`: renders the frames.
- `tools/s4audio.py`: does the mix.
  - Each clip sits 1 LU under the narration.
  - The 2004 movie audio is mastered about 15 dB quieter than the episodes, so those clips get +13 to +15 dB.
  - Short synthesized SFX play on graphics only, with no music or beds.
- The two-pass loudnorm runs afterwards.

## Editorial changes against the approved script

- **Cut:** "A big purple fish walks up to a desk…" is out, because he is already seated in the episode.
  - Send a re-generated "is sitting at a desk with a little sign on it that says MAYOR" sentence and it can be spliced back in.
- **New archival shot:** the Universal Newsreel (July 8, 1946) mushroom cloud plays under "The Navy had picked his islands for atomic bomb tests."
  - It's a public-domain Universal Newsreel, so the sourcing rule allows it.
  - It's credited in the description.

## QC (`qc_report.txt`, `qc_frames.jpg`)

- **Narration:** the whole MP4 was transcribed back. Every narration piece matches its recording.
  - The one flag (ch2, 0.927) is a boundary effect: the clip's long "AYYY" runs into the narration's "Back in the present."
- **Clips:** each of the 37 clip windows was transcribed separately, and all carry the expected line.
  - All sit between −13 and −18 dB RMS.
  - Whisper mishears some cartoon voices ("health inspector… bribed" comes out as "to the heavens, Victor… pranked").
- **Chapter times** come from `timeline.json` and are used in the description.
