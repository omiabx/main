# Stage 5: Final delivery

| # | MP4 (upload this) | Thumbnail | Title |
|---|---|---|---|
| 1 | final/xtrades_tsla.mp4 | thumbnails/thumb_tsla.png | Tesla Gapped 10% Right Past Stop-Losses. $TSLA |
| 2 | final/xtrades_avgo.mp4 | thumbnails/thumb_avgo.png | Why Calls Lose Money After Earnings. $AVGO |
| 3 | final/xtrades_wolf.mp4 | thumbnails/thumb_wolf.png | How Short Sellers Make Money When Stocks Fall. $WOLF |
| 4 | final/xtrades_spy.mp4 | thumbnails/thumb_spy.png | What the Fear Gauge Says Before the Fed. $SPY |
| 5 | final/xtrades_sitm.mp4 | thumbnails/thumb_sitm.png | What a Stock Split Does to Your Money. $SITM |

Descriptions are in 05_storyboards.md (each ends with "Not financial advice.").

Spec: 1080×1920, 30 fps, H.264 (CRF 16, yuv420p), AAC 192k 48 kHz stereo, −15.0 LUFS integrated, peaks ≤ −1.4 dBFS.
SFX: synthesized thump/tick/impact/whoosh from engine events, 100% of their energy in 150 Hz–5 kHz, sitting 9 LU under the voice (−25 vs −16 LUFS before the final gain).

Rebuild one Short: `node engine/render.js <s> collect build/events_<s>.json` → `node engine/render.js <s> video build/video/silent_<s>.mp4 <dur>` → `python tools/sfx_mix.py <s> <dur>` → `tools/finalize.sh <s>`.
New CTA: save vo/vo_cta.mp3, run `python tools/splice_cta.py tsla avgo wolf spy sitm`, then rebuild all five.
