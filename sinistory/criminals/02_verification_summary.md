# Stage 2: fact-check summary

**Status:** the script is fully checked and ready for your approval. Voiceover chunks are in `03_voiceover_chunks.md`.

## How every line was checked
1. **Footage:** DVD rips from the Internet Archive, 27 source files in all. Clean (no burned-in subtitles) for every episode the script uses except *Potato Puff* (see below).
2. **Locate:** a fast speech pass over each episode to find where each quoted line sits.
3. **Word-for-word:** a precise pass on a window around each line, diffed against the script. Disputed words got a second, larger model, and where the DVD had subtitles, the official caption too.
4. **Who and what:** a 4-frame strip across every line and every visual claim, viewed and logged in `verify/manual_checks.json` (speaker, context, object).
5. **Absolute claims:** searched across all 660 main-series transcripts (Seasons 1–17).

Full table: `verify/report.md` (exact audio text, source file and timestamp, frame strip per ID). Evidence sheets: `verify/sheets/*.jpg`.

## Result
- **47 of 47** clips in the script are verified, audio and frames. 17 visual-only claims are verified from frames.
- **Mrs. Puff 8, Plankton 7** (on-screen arrests or jail time, main series) holds frame by frame. See `verify/sheets/tally_mrs_puff_8.jpg` and `tally_plankton_7.jpg`.
  - Puff: Hall Monitor, No Free Rides, Doing Time, Ditchin', Summer Job, Oral Report, Bumper to Bumper, Potato Puff.
  - Plankton: Goo Goo Gas, Krabby Road, Sweet and Sour Squid, Fiasco!, Jailbreak!, Call the Cops, The Krusty Slammer.
- **Only Pearl, Gary and Karen** never appear in cuffs (transcript search of all 660).

## What the checks changed (vs draft v1)
| Draft said | Footage showed | Now says |
|---|---|---|
| Plankton takes Sandy's fur "off the hook" | Hook not shown | "steals her fur" |
| Krabs sells "cheap yellow patties" | Customers turn yellow, the patty doesn't look yellow | "a knockoff patty… everybody who eats one turns yellow with green spots" |
| Squidward pulls the judge "around the restaurant" | It's outdoors, on a SpongeBob train | "driving the judge around on a little SpongeBob train" |
| Strangler "slips out of the back of the squad car" | Escape not shown, only the aftermath | Uses the real lines: "We got him chained up real good. He'll never get away." / "Oops, not again." / "Yep, he got away." over the empty car and pile of shackles |
| Krabs "doesn't let her finish" + handshake | Handshake not in frames | "Krabs takes the deal on the spot" |
| "a stack of cash for every delivery" | Only one truck and one line shown | Uses her line: "Yep, more money for more prisoners." |
| Mr. Lawrence "absolutely true" (Esquire) | Original not reachable (second-hand only) | Cut |
| "SpongeBob has never passed" (considered) | False: he passes in No Free Rides and SpongeBob LongPants | Never used |

Clip labels were also corrected to what's actually said, e.g. "Why, what'd he do, rob a bank?", "Worse. He tried to…", "Take **the** sicko away", "Sandy Claws" (per the DVD subtitle).

## Please listen (word-level disputes, all clip labels only; no narration depends on them)
Audio is in `verify/listen/`:
| File | Wiki / DVD text | Both speech models hear |
|---|---|---|
| KS08 | "The Krusty Krab is **a** prison now" (DVD subtitle) | "is **in** prison now" |
| OR01 | "the **boating** instructor" | "the **bowling** instructor" |
| KP01 | "Eugene **H.** Krabs" | "Eugene **A.** Krabs" |
| SS01 | "**There, there**, laddie" | "**Hey there**, laddie" (both models agree; label updated) |
| GS03 | "Santy Claws" (wiki) | "Sandy Claws" (DVD subtitle agrees; label updated) |

## Cut for runtime (all verified, kept as spares)
Professor Squidward ("impersonating a genius"), Patty Caper (grand theft → free-patty day), Life of Crime's Free Balloon Day, Helen the Felon.

## Production notes for Stage 3
- **Potato Puff** (PO01 "I know the drill") only exists here with burned-in subtitles. The plan is a ~1.35× crop that keeps Mrs. Puff's face and drops the caption band. You'll see it in the style test.
- The Seasons 11–13 PAL discs play at correct speed and pitch (theme-song timing matches NTSC within 0.02 s), but the script now uses clean NTSC DVD copies for those episodes anyway.
- **Runtime:** 1,757 narration words (about 11:30 at your pace) + 47 trimmed clips (about 2:30) + cards, which comes to about **14:00–14:30**.
