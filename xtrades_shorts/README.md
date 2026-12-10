# Xtrades beginner Shorts, batch of Dec 10, 2026

| # | MP4 | Title | Thumbnail | Length | YouTube (Cairo) | TikTok (Cairo) |
|---|-----|-------|-----------|--------|-----------------|----------------|
| 1 | final/01_bid_ask.mp4 | Why You Lose Money the Second You Buy $SPY | final/01_bid_ask_thumb.png | 61.9 s | Dec 12, 3:40 PM | Dec 11, 7:20 PM |
| 2 | final/02_iv_crush.mp4 | IV Crush Explained: The Earnings Trap $NVDA | final/02_iv_crush_thumb.png | 70.4 s | Dec 12, 6:50 PM | Dec 12, 7:20 PM |
| 3 | final/03_expiration.mp4 | What Happens When Your Option Expires $AAPL | final/03_expiration_thumb.png | 71.9 s | Dec 12, 10:05 PM | Dec 13, 7:20 PM |
| 4 | final/04_support_resistance.mp4 | Why Stocks Keep Bouncing at the Same Price $QQQ | final/04_support_resistance_thumb.png | 65.2 s | Dec 13, 3:40 PM | Dec 14, 7:20 PM |
| 5 | final/05_one_percent.mp4 | How Much Should You Risk Per Trade? $PLTR | final/05_one_percent_thumb.png | 70.4 s | Dec 13, 6:50 PM | Dec 15, 7:20 PM |

All five videos are 1080×1920, 30 fps, H.264 High with AAC 48 kHz, at -15.1 to -15.2 LUFS integrated. Descriptions are in `posts.py`.

The updated brief with lessons learned is in `PROMPT_v2.md`.

To rebuild a video, run `python3 build.py <key>`, then `python3 fix_loud.py <key>` and remux the audio. Run `python3 thumbs.py` for the thumbnails. Voice files (`vo_final/`) and build intermediates are not committed.
