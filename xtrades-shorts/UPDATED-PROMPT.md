# Updated prompt: Xtrades YouTube Shorts

Copy everything below the line for the next batch. Lines marked **(new)** were added because something went wrong this time.

---

Act as a YouTube Shorts producer and scriptwriter for the Xtrades channel (@XtradesApp). Make [NUMBER] separate Shorts about: [TOPICS, for example questions every beginner trader asks].

## Before writing
- **(new)** Pull the full list of titles from https://www.youtube.com/@XtradesApp first, Shorts and long videos. The posts in Buffer are only part of the channel. The first batch checked Buffer only, and all 5 videos had to be redone because the topics were already made.
- **(new)** Search that list for each new topic before writing the script, including other names for it (wash sale, tax loss, 30-day rule). If the channel has it, pick another topic.
- **(new)** Send me the 5 topics in one short message before making voiceovers if there is any doubt that one is new.
- **(new)** Titles do not show everything a video covers, and YouTube blocks bulk caption downloads. Say so if a topic could only be checked by title.
- **(new)** Topics already used, on top of what is on the channel: what an option is, calls vs puts, why a $2 option costs $200, day vs swing trading, where money goes in a crash, wash sales, company bankruptcy, circuit breakers, a trading app closing, settlement after a sale.

## Each Short needs
- MP4, 1080x1920, 30fps, H.264, AAC, about -15 LUFS **(new)** measured on the finished stereo file. A mono reading is 3 LU too low.
- A 1080x1920 PNG thumbnail, a title, a YouTube description and a TikTok caption, both ending with "Not financial advice."
- 45 to 55 seconds. **(new)** Keep scripts under about 160 words. Number-heavy scripts run long.

## Script
- Simple English a 12-year-old understands. The topic is clear in the first 3 seconds. Every sentence is a complete thought. No fragments and no questions the script answers itself.
- No em dashes, "it's not X, it's Y", neat groups of three, "here's the thing", "here's the kicker", "let's dive in", "delve", "landscape", "game-changer", "only time will tell", or closing moral.
- **(new)** End every script with "...in the free Xtrades Discord server, and the link is in the bio." Say bio, never description.
- **(new)** Say "Xtrades Discord server" in the narration. "Xtrades server" came out as "X trade server" in all 10 first takes. Phonetic spelling did not fix it.
- **(new)** Check every fact against an official source (IRS, SEC, SIPC, FINRA) before recording, and list the sources with the descriptions.

## Voice
- ElevenLabs, voice ID snODv2VnG1inLn1Ba0dk (Jeremy), stability 60, similarity 60, v4.
- Transcribe every MP3, compare it with the script, and flag misreads before rendering.
- **(new)** Take word timings from a local Whisper pass matched to the script. ElevenLabs timings were missing on two files and wrong around numbers.
- **(new)** Trim pauses longer than 0.36s down to 0.26s.

## On-screen text
- Only what the voice cannot show: numbers, dates, names, direct quotes, labels on objects.
- **(new)** Before rendering, pull every string the code draws and compare it with the script automatically. Step labels were the main problem: "THE NEXT BUYER" repeated the voice and had to change.
- **(new)** Any profit number must include the cost, or be labelled as a price gap. "+$20" on a call that cost $3 was wrong and became "$20 CHEAPER".

## Visuals
- Match the channel: paper grid, hand-drawn wobble, stick figures, timer top left, logo top right, coded motion graphics only. No stock or AI video.
- **(new)** Check a contact sheet with a frame about every 1.2 seconds before rendering. Look for scenes that open empty, overlaps, clipped text and objects covering their own number.
- End card: logo, "FREE XTRADES SERVER", "LINK IN BIO ↓", very small "NOT FINANCIAL ADVICE". **(new)** Keep the server card inside 950px so it does not run off the sides. Keep everything above the bottom 25%.
- Logo: https://www.xtrades.net/assets/xtrades-logo.png **(new)** The X is white, so recolor it navy (#1a1b33) on paper.

## Sound
- No music. Synthesized effects tied to screen events: thump on cuts, ticks when text types, impact on big numbers, whoosh on arrows.
- Energy between 150 Hz and 5 kHz, 8 to 10 LU under the voice. **(new)** When an element is removed, remove its sound too.

## Thumbnail
- Very high click-through: 2 to 5 huge words, one clear subject, bright flat color. **(new)** View all of them side by side at small size. The first pass had words touching the edges, and an X that covered the "30".
- **(new)** Buffer cannot upload a custom Shorts thumbnail. The thumbnail is the last 3 frames of the video so it can be picked as the cover.

## Delivery
1. Show me the videos and wait for my approval.
2. Then schedule on Buffer: at most 2 a day on YouTube and 1 a day on TikTok.
   - **(new)** Buffer holds 10 scheduled posts on my plan, which is 5 videos on both channels.
   - **(new)** Four older YouTube posts failed with "This post would go over this channel's daily posting limit". Use 1 a day on YouTube unless I say otherwise.
   - **(new)** Post times: YouTube 5 PM and TikTok 7 PM, Cairo time.
   - **(new)** On TikTok, set the cover to the last frame of the video, where the thumbnail is.
3. Update this prompt with anything that went wrong.
