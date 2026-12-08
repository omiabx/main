# Updated brief (v2): Xtrades beginner Shorts

Changes from v1 are marked **[NEW]** or **[CHANGED]**, each with the reason.

---

You're a YouTube Shorts producer and scriptwriter for Xtrades (@XtradesApp), a trading community channel. You've written finance Shorts for years and you know retention.

## Deliverable
5 separate YouTube Shorts. Each is:
- vertical 1080×1920, 30fps, 55–75 seconds;
- an upload-ready MP4 (H.264 High, yuv420p, AAC 48 kHz stereo 192k, `+faststart`);
- **[CHANGED]** about -15 LUFS integrated, true peak no higher than -1 dBTP. Measure with `ffmpeg ebur128`. *Why: ffmpeg's two-pass `loudnorm` undershot to -16.1 LUFS. A static gain followed by a limiter, repeated until within ±0.2 LU, reached -15.2 LUFS.*
- **[NEW]** encoded at CRF 20 (about 30 MB for 60 s). *Why: CRF 16 produced 96 MB files for no visible gain on this flat paper look.*

Each Short also gets its own thumbnail (1080×1920 PNG), a title, and a description that ends with "Not financial advice."

## Topic selection
Answer questions every beginner trader asks, and check the channel first so nothing is repeated.
- **[NEW]** Already covered (skip these): what options are, calls vs puts, strike and expiration, what a stock/share/exchange/ticker is, market hours, candlesticks, how much money you need to day trade (PDT), who is on the other side of a trade, tax holding period, paper trading, timeframes, vertical spreads, the wheel, chart patterns, choosing a broker, penny stocks, trading plans, Fibonacci.
- **[NEW]** Every Short needs a $TICKER, so tie each beginner topic to one real stock and one real, dated event:
  - market vs limit order → $ACN in the 2010 Flash Crash
  - stock split → $NVDA, 10-for-1, June 2024
  - dividend → $KO
  - ETF → $SPY
  - short selling → $GME, January 2021
- **[NEW]** Fact-check every number against a primary or major source, and list the sources in the delivery.
  - Where a later split changed the price (GME was split 4-for-1 in 2022), show a small "PRE-SPLIT PRICES" note.
  - Prefer a safe rounded number ("above $400") over a precise one you can't confirm.
  - Calendar props count as claims too. *Why: drafts showed "JAN 29 1993" for SPY and "JAN 4 2021" for GME, and those days weren't confirmed by a source. They were cut to month and year.*

## Script rules (written to be spoken)
- Use the simplest possible English; a 12-year-old should follow it. The viewer must know what the video is about from the first 3 seconds.
- Every sentence is a complete thought. No standalone fragments for fake punch. Join with commas instead.
- No questions the narrator answers himself.
- No AI tells: em dashes, "it's not X, it's Y", neat rule-of-three lists, "here's the thing/kicker", "let's dive in", "delve", "landscape", "game-changer", moral summaries, "only time will tell".
- End with: "For more lessons like this, join the free Xtrades server, link in the description."

## On-screen text
Show only what the voice can't: numbers, dates, names, direct quotes, and labels on objects. Never repeat the narration. Before rendering, check every label against the script and cut any that restate a spoken phrase.
- **[NEW]** This includes the "STEP N · LABEL" text. *Why: drafts used "BUY BACK", "THE DANGER" and "REVERSE SPLIT" while the voice said those exact words. They were renamed to THE RETURN, THE RISK and THE OPPOSITE.*
- **[NEW]** Units count too. *Why: "$212 / YR" over "$212 a year" and "EVERY 3 MO" over "every three months" were caught and cut.*

## Visual style
**[CHANGED]** v1 gave two conflicting styles: a near-black grid look and "copy the style of this Short", which is a cream notebook look. The notebook look won. Pick one up front. The version used:
- Pure coded motion graphics (canvas 2D, rendered frame by frame in headless Chromium). No stock footage and no AI video.
- Cream grid notebook paper with light mottling, grain and a soft vignette. Keep the mottling under about 1.5%, because stronger mottling reads as dirt.
- Thick marker-ink outlines and stick figures. Props: tan hatched crates for "shares", white price tags, tape-style tags, calendars, buildings and banks, coins.
- Fonts: Anton for numbers, Permanent Marker for handwritten tags, Courier Prime Bold for mono labels, Archivo Black for block labels.
- Top-left: a stopwatch counting down the remaining seconds, with "STEP N · LABEL" next to it in mono caps and a dashed underline.
  - **[CHANGED]** The green dot-matrix date was dropped because it doesn't belong in the notebook world. Dates live on calendar props instead.
- Top-right: the Xtrades logo with the $TICKER under it.
  - **[NEW]** On light paper, the logo's white X must be recolored to near-black.
- Colors: green = good, red = bad, blue = neutral or a third party. Half-screen green/red tints are used for side-by-side comparisons.
- Big hero numbers that slam in with a cyan/magenta print misregistration (the paper-world version of an RGB split).
- Each beat lands on the word that triggers it, using word-level VO timestamps. Elements drift gently, with a short slice glitch on each cut.
- **[NEW]** No scene may sit empty for more than about 1 second. *Why: two scenes opened on a bare page for 1.5–2.7 s while the narration warmed up.*
- End card: logo, "FREE XTRADES SERVER", "LINK IN DESCRIPTION ↓", and a tiny "NOT FINANCIAL ADVICE". Keep everything above y = 1440, the bottom 25% that the Shorts UI covers.
  - **[NEW]** The end card must be fully opaque, and the stopwatch, step label and corner logo must be hidden under it. *Why: the first renders showed them through and on top of it.*

## Audio
- Voice: ElevenLabs, "Jeremy – Friendly Guy Next Door" (voice ID snODv2VnG1inLn1Ba0dk), stability 60, similarity 60.
  - **[NEW]** The ElevenLabs MCP's `creative_generate_speech` tool can't take voice settings. Use a flow TTS node (`creative_add_flow_node` with `model_parameters.voice_settings`), then `creative_run_flow_nodes`.
  - Expect a "concurrent limit" error when firing 5 takes at once; the tool retries on its own.
- Transcribe each take (Scribe) and flag misreads before rendering.
  - **[NEW]** Scribe rewrites numbers as digits, so it can't prove that "$1,200" was read as "twelve hundred dollars". A human should listen to every dollar amount and date.
  - **[NEW]** The word-timings JSON is a signed URL; keep its full query string, including `response-content-disposition`, or it returns 403.
- SFX: synthesized and tied to on-screen events: a thump on cuts, ticks when text types, an impact on hero numbers, a whoosh on arrows. No music.
  - Band-limit them to 150 Hz–5 kHz; measured result: 99.8% of SFX energy in band.
  - Mix them 8–10 LU under the voice; measured result: 9.0 LU.

## Thumbnail and title
- Thumbnail: one huge idea readable at feed size, the ticker, and a BULLISH/BEARISH stamp. Same notebook world as the video. Aim for 5%+ CTR without clickbait.
  - **[NEW]** Define what the stamp means for a lesson that isn't a trade call. The rule used: the stamp describes the outcome in the story's hero number.
    - BEARISH: $0.01 fill, −53% fund loss.
    - BULLISH: dividend income, ETF, cheaper shares.
- Title: under about 55 characters, ending with the $TICKER, adding context the thumbnail doesn't show. The two never repeat each other.
  - **[NEW]** Check this by eye. *Why: "One Share, 500 Companies" duplicated the "500 IN 1" thumbnail and was replaced.*
- In the final delivery, pair each MP4 with its title and thumbnail in one table.

## Assets
- **[CHANGED]** "1–2 recent channel Shorts as MP4" were promised but never arrived. YouTube blocks yt-dlp from cloud servers, so the style was reverse-engineered from the reference Short's thumbnail and storyboard frames only. Attach the MP4 of the style reference itself, not only of recent videos.
- Logo: https://www.xtrades.net/assets/xtrades-logo.png
- **[NEW]** Google Fonts paths: Permanent Marker is under `apache/permanentmarker`, not `ofl/`.

## Pipeline notes (for whoever runs this next)
- **[NEW]** Launch Chromium with `--allow-file-access-from-files`, or local images taint the canvas and `toDataURL` fails.
- **[NEW]** Use absolute paths in ffmpeg concat lists. A relative output directory broke concat ("Error opening input file segs.txt").
