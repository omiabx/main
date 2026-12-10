# Xtrades Shorts brief, v2 (updated with what went wrong in the Dec 10, 2026 batch)

Act as Xtrades (@XtradesApp). Make **5 separate YouTube Shorts** for beginner traders on questions every beginner asks.

## 0. Before writing anything: check for repeats
- Check the published Shorts on https://www.youtube.com/@XtradesApp/shorts.
  - **Note:** youtube.com is usually blocked or limited from cloud sandboxes. If the page can't be fetched, ask for the list of published titles or use a search API. Don't guess.
- Check **every Buffer post on every channel** (scheduled, sent, draft and error), not only scheduled YouTube posts. Ideas in Buffer may already be made.
- Write the list of covered topics down before choosing new ones.

## 1. Deliverables, per video
- Vertical 1080×1920, 30 fps, 55–75 s MP4 (H.264 High, yuv420p, `+faststart`; AAC 48 kHz). Integrated loudness about **-15 LUFS** to match the channel (the reference measures -14.8).
- A thumbnail PNG at 1080×1920.
- A title under ~55 characters that ends with the `$TICKER`, adds context the thumbnail doesn't show and never repeats the thumbnail text.
- A description in the channel's Buffer format: summary paragraph, then the link block, then hashtags ending in `#shorts`, then **"Not financial advice."** as the last line.
- At the end, a table pairing each MP4 with its title and thumbnail.

## 2. Script rules
- Use the simplest English; a 12-year-old should follow it. The topic must be clear in the first 3 seconds.
- Every sentence is a complete thought. No questions the narrator answers himself.
- No AI tells: em dashes, "it's not X, it's Y", neat rule-of-three lists, "here's the thing/kicker", "let's dive in", "delve", "landscape", "game-changer", moral summaries, "only time will tell".
- **CTA wording:** "Join the free X-trades Discord server, the link is in the description."
  - "Join the free X-trades server" was misread as "X-Trade server" in **all five** takes. Adding "Discord" after it fixed the blur.
- **Tickers:** don't use a ticker as a possessive. "SPY's spread" was read as "S&P-wise spread". Write "the spread on SPY", or spell the ticker out (e.g. "Q-Q-Q").
- Check every number with real math before recording (e.g. Black-Scholes for option prices, compounding for loss streaks), and say "about" for rounded figures.

## 3. Voice (ElevenLabs MCP)
- Voice: Jeremy, Friendly Guy Next Door, `snODv2VnG1inLn1Ba0dk`, model v4, stability 0.6, similarity 0.6, one generation per take.
- Use a creative flow: `tts` node → Scribe `transcribe` node (connect_from the tts node) for word timestamps.
- **Scribe alone is not enough to catch misreads.** It "corrects" toward the script and missed the X-trades and SPY problems. Cross-check every take with an independent ASR, e.g. faster-whisper `medium.en`.
  - If two models disagree, trust medium.en over small.en.
  - Decode audio through ffmpeg into a numpy array, because faster-whisper's PyAV loader crashes on these MP3s.
- To fix one line, regenerate only that line and splice it at the quietest point before the word, aligned to the speech onset. Re-verify the join by ear and with ASR.

## 4. Visuals
- Pure coded motion graphics in the channel's world:
  - cream graph paper with vignette and grain
  - hand-drawn black strokes
  - Anton tags with drop shadows
  - Permanent Marker handwriting
  - a stopwatch countdown top-left
  - the navy X logo top-right
- No stock footage and no AI video.
- **On-screen text** is only what the voice can't show: numbers, dates, names, direct quotes, and labels on objects. Never repeat the narration. Before rendering, check every label against the script and cut any that restate a spoken phrase. This batch cut "EXERCISED" and "CLOSED" for that reason.
- **Keep everything above the bottom ~25%** (y < 1440). A stage transform (scale ~1.08 around the upper-middle) stops scenes from looking top-heavy.
- **End card:**
  - logo card
  - "FREE XTRADES SERVER"
  - "LINK IN DESCRIPTION ↓" under it
  - a tiny "NOT FINANCIAL ADVICE"
- Drive scene cuts from **phrase lookups** in the word timestamps, not word indexes like `T('the', 3)`. Those landed on the wrong occurrence.
- Make a contact sheet of every video before and after the final render, and look at it.

## 5. SFX (no music)
- Synthesize the sounds and tie them to on-screen events:
  - thump on cuts
  - ticks when text types
  - impact on hero numbers
  - whoosh on arrows
  - draw sound on lines
- High-pass at 150 Hz and keep energy in 150 Hz–5 kHz. Mix about **9 LU under the voice**.
- **Loudness:** two-pass `loudnorm` with `linear=true` and TP -1.5 landed about **1 LU low (-16)** because the true-peak ceiling capped the gain. Instead, apply gain plus `alimiter` and iterate until ebur128 reads -15 ±0.1. Then measure the **final MP4**, not just the WAV.

## 6. Thumbnail
- One huge idea readable at feed size, the ticker, and a BULLISH/BEARISH stamp, in the same world as the video.
- **Note:** a BULLISH/BEARISH stamp is awkward on evergreen education topics like spreads or position sizing. Either drop it for pure-education topics or tie it to the story ("BEARISH" when the example loses money). This batch did the latter.
- **Buffer can't attach a custom thumbnail image** to YouTube or TikTok posts. It only takes a `thumbnailOffset` (a frame from the video). Upload the PNG in YouTube Studio after the video publishes, or make the video's opening frame match the thumbnail.

## 7. Scheduling (Buffer MCP)
- Org "My organization". The timezone is **Africa/Cairo** (UTC+2), so build every `dueAt` with `+02:00`.
- Limits:
  - YouTube: max **3 per day** (count posts already scheduled on that Cairo day).
  - TikTok: max **1 per day**.
  - The plan allows **10 scheduled posts per channel**.
  - YouTube once refused a post with "daily posting limit for this channel has been reached", so don't stack more than 3 on one day.
- **Connect TikTok before starting.** It wasn't connected at the start of this batch and appeared mid-way.
- YouTube posts:
  - `customScheduled`, `schedulingType: automatic`
  - `metadata.youtube = {type: "short", title, categoryId: "27" (Education), madeForKids: false}`
- TikTok posts:
  - Same video asset, `metadata.tiktok.title`, and `isBrandOrganic: true` (it promotes our own server).
  - TikTok caption links aren't clickable, so keep its caption shorter.
- Upload with `upload_asset` (file name and exact byte size), PUT the bytes, then wait until `list_assets` shows `ready`.

## 8. Environment gotchas (cloud sandbox)
- GitHub raw downloads return 403. Get fonts through `npm pack @fontsource/<font>` and convert woff→ttf with fontTools.
- The Drive MCP can't return files of ~100 MB. Download from `drive.usercontent.google.com` with `confirm=t` instead.
- skia-python needs `apt-get install libegl1 libgl1`.
- When reading skia surfaces into numpy, pass `colorType=skia.kRGBA_8888_ColorType` explicitly. The default BGRA order turned the cream background blue.
