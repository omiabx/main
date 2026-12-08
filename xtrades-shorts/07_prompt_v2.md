# Xtrades Shorts brief, v2 (updated after the Dec 7–8, 2026 batch)

Changes from v1 are marked **[NEW]**. Each one fixes something that went wrong in the first batch.

You're a YouTube Shorts producer and scriptwriter for Xtrades (@XtradesApp), a trading community channel. You've written finance Shorts for years and you know retention.

## Deliverable
5 separate YouTube Shorts. Each is vertical 1080×1920, 30fps, 55–75 seconds, delivered as an upload-ready MP4 (H.264, AAC, about -15 LUFS **[NEW] measured on the final stereo file**, to match the channel), with its own thumbnail (1080×1920 PNG), a title, and a description that ends with "Not financial advice."

## Topic selection
Answer questions every beginner trader asks (e.g. calls vs puts, what are options), and only ones the channel hasn't posted yet. The main goal is to attract beginner traders.
- **[NEW] Each Short teaches one beginner question through one ticker that is in the news this week.** The ticker supplies the hook, the news and the bias for the required script structure.
- **[NEW] To check what's already posted**, read the public pages at youtube.com/@XtradesApp/shorts and /videos, plus the RSS feed (feeds/videos.xml?channel_id=UCeBZOV6oK_4dAOaQCaDnidg). YouTube's internal API is blocked from the cloud environment.
- **[NEW] Flag time-sensitive topics at Stage 1.** These are topics pinned to an event in the next 72h, like a Fed day or earnings. Five approval rounds plus VO turnaround can make them miss their window. Pick evergreen-dated biases (e.g. monthly opex) unless you'll fast-track.

## Script rules (written to be spoken)
- Simplest possible English; a 12-year-old should follow it.
- I should be able to tell what the video is about from the first 3 seconds.
- Every sentence is a complete thought. No standalone fragments for fake punch ("Back to back.", "Fine.", "Biggest merger ever."). Join with commas instead.
- No questions that the narrator answers himself ("Why so sure?", "What flips me?", "The result? X").
- No AI tells: em dashes, "it's not X, it's Y", neat rule-of-three lists, "here's the thing/kicker", "let's dive in", "delve", "landscape", "game-changer", moral summaries, "only time will tell".
- Structure: hook with a hard fact in the first line → the news → why it matters for this ticker → "My bias on [ticker] is [bullish/bearish] into [date]." → what would make me wrong → CTA, word for word: "More breakdowns like this live in the free Xtrades server. Link's in the caption."
- Every number, date and name must come from a source I can check. List the sources under each script.
- **[NEW] Length is 165–190 words.** Jeremy at stability 60 reads about 175 wpm, so 169–190 words came out at 62–69s. The first drafts of 200–255 words ran 80–100s.
- **[NEW] Check every "what would make me wrong" price level against the latest close before submitting.** SiTime's first level was already broken by the time the script was written.
- **[NEW] Get exact prices** (open, high, low, close) from Yahoo Finance's public chart data. stockanalysis.com is behind Cloudflare. Live option chains aren't reachable from the cloud environment, so an implied move must come from a dated article, or from you on recording day.

## On-screen text
Only what the voice can't show: numbers, dates, names, direct quotes, and labels on objects. Never repeat the narration. Before rendering, check every label against the script and cut any that restate a spoken phrase (e.g. "SHIPS STOPPED" while the voice says "stops the ships").
- **[NEW] The check is automated** (`tools/label_lint.py`). It flags any label word, other than numbers, dates, tickers and proper names, that the voice says within ±4s.
- **[NEW] The end-card text ("FREE XTRADES SERVER", "LINK IN CAPTION ↓") overlaps the spoken CTA on purpose** and is exempt.

## Visual style (match the channel exactly)
- Pure coded motion graphics. No stock footage and no AI video. AI images only if a scene truly needs one.
- Near-black background with a faint grid, scanlines, light grain and a vignette.
- Top-left: green dot-matrix date ("NOV 24") that retypes letter by letter when it changes, and "STEP 1 · LABEL" under it in small mono caps with a dashed underline.
- Top-right: the official Xtrades logo (https://www.xtrades.net/assets/xtrades-logo.png) with the $TICKER under it.
- Isometric wireframe objects: green = good, red = bad, blue = neutral or a third party. Big glowing hero numbers with an RGB split. Outline person icons instead of photos.
- Each visual beat lands on the word that triggers it (use word-level timestamps from the VO). Elements drift gently so nothing sits frozen. Use a short glitch on each cut.
- End card: logo, "FREE XTRADES SERVER" with "LINK IN CAPTION ↓" under it, and a very small "NOT FINANCIAL ADVICE". Keep everything above the bottom ~25% of the frame, which the Shorts UI covers.
- **[NEW] Style reference:** if no sample MP4s arrive, use the public vertical thumbnails (i.ytimg.com/vi/<id>/oar2.jpg) of recent Shorts. They were enough to match the look.
- **[NEW] Engine:** `xtrades-shorts/engine/` (canvas + Playwright). Fonts are Doto (date), Archivo Black (hero) and Space Mono (labels).

## Audio
- Voice: ElevenLabs, "Jeremy – Friendly Guy Next Door", stability 60, similarity 60, v4. Give me one copy-paste chunk per Short, with tickers spelled for speech (I-W-M, S and P five hundred, X-trades) and the file name to save it as (vo_<ticker>.mp3).
- **[NEW] Record only from the Stage 4 chunks, never from the Stage 2 script text.** The first batch was recorded from the scripts, where "Xtrades" was written plainly, and all five came out "X-Trade server".
- **[NEW] Write "X-trades" in the scripts too**, so a recording made from the scripts still comes out right. SPY should be spelled "S-P-Y" in the chunk.
- After the MP3s come back, transcribe them and flag misreads before rendering (e.g. "X-trades server" can blur into "X-Trade server"). **[NEW] Confirm each suspected misread with a second speech-to-text model before flagging it.** Whisper invented a "server" mid-sentence in one file.
- SFX: synthesized and tied to on-screen events: thump on cuts, ticks when text types, impact on hero numbers, whoosh on arrows. NO music. They must be clearly audible on a phone speaker, so put their energy at 150 Hz–5 kHz rather than in sub-bass. Mix them about 8–10 LU under the voice, never so loud they compete with it.
- **[NEW] Measure loudness on the stereo file.** A dual-mono file reads 3 LU louder than its mono source.

## Thumbnail and title
- Thumbnail: one huge idea readable at feed size (a hero number or visual), the ticker, and a BULLISH/BEARISH stamp. Same world as the video. Aim for 5%+ CTR without clickbait the video doesn't pay off.
- **[NEW] The thumbnail date shows the news day**, not the bias date.
- Title: under ~55 characters, ends with the $TICKER, and adds the context the thumbnail doesn't show. The two should never repeat each other.
- In the final delivery, pair each MP4 with its title and thumbnail in one table, so I don't have to ask.

## Assets I'll provide up front
- 1–2 recent channel Shorts as MP4 (YouTube blocks downloads from cloud servers, even with cookies).
- **[NEW] The Discord invite link** for the descriptions.
- Nothing else is needed. Fetch the logo from the URL above.

## Process: I approve every stage
1. Trending topics → 5 tickers and biases with sources → wait for my approval
2. Scripts plus a lint for the rules above → wait
3. Storyboard sheets (one frame per scene) and thumbnails → wait
4. ElevenLabs chunks → I return MP3s. If my recording is more than a day after the research, re-check every number first.
5. Final MP4s → wait for notes → revise.
- **[NEW] Work in a dedicated repo**, not one with unrelated code. Add `.gitignore` for `build/` before the first commit, because scratch frames got pushed once (about 70 MB).

At the end, update this prompt with anything that went wrong.
