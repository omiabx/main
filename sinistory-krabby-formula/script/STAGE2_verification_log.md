# Stage 2 verification log

Every quote and episode claim in `STAGE2_script.md`, checked three ways:
- **T**: the Fandom transcript (MediaWiki API).
- **A**: the episode audio, transcribed with Whisper (small.en) from an Internet Archive rip.
- **F**: frames pulled at the same moment, to see who is speaking, in what scene and with what object. The contact sheets are in `research/verify_sheets/`.

Sources:
- "Best 300" = IA item `spongebob-first-100-disc-01-1-8_202605`.
- "Seasons zip" = IA item `spongebob-complete-first-season-1-20` (members range-downloaded).
- Disc times are seconds into that file. Whisper timestamps can drift by up to about 15 s on long windows, so exact in/out points get set by eye in the edit.

✅ = T + A + F all agree · ⚠ = verified with a note · ✏️ = script changed because a check failed

## Quotes (▶ lines)

| # | Episode (air date, Wikipedia) | Line in script | Source and time | T | A | F | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Patty Caper (Aug 5, 2008) | Krabs: "A dollar ninety-nine is a lot to pay… So I… took it. To avoid paying, you know." | Best 300 "next 100 disc 01", ≈9,889–9,899 | ✅ | ✅ | ✅ | Krabs holds the X bottle while he says it (sheet `patty_caper.jpg`) |
| 2 | Patty Caper | Policeman: "I think Judge Trout will be very interested…" + handcuffs | ≈9,899–9,905 | ✅ | ✅ | ✅ | |
| 3 | Patty Caper | Punishment: strapped to a chair, police hold his eyes open | ≈9,938 | ✅ | n/a | ✅ | Judge's line "grand theft… give away Krabby Patties for free, all day tomorrow" ✅ at ≈9,912 |
| 4 | Patty Caper | Delivery with alarm and police helicopters | ≈9,349–9,356 | ✅ | ✅ "It's time!" | ✅ | Transcript says SWAT; frames show helicopters, so the script says helicopters |
| 5 | Krusty Krab Training Video (May 10, 2002) | Narrator: "Okay, the secret formula is..." then cut | Best 300 "first 100 disc 07", ch. 6, ≈4,130–4,135 | ✅ | ✅ | ✅ | ✏️ Wiki writes "i–"; the audio and subtitle say "is...". This rip cuts to black, not credits |
| 6 | Imitation Krabs (Jan 27, 2001) | SpongeBob's legal disclaimer | "first 100 disc 03", ch. 16, ≈10,262–10,292 | ✅ | ✅ | ✅ | ✏️ Plankton is in a **fish robot with a fake mustache** offering a **million dollars**, not a robot Krabs. Script fixed |
| 7 | Krabby Road (Mar 3, 2008) | SpongeBob: "Mr. Krabs makes me censor out all the patty ingredients from my lyrics." | "next 100 disc 01", ≈2,149–2,152 | ✅ | ✅ | ✅ | Plankton is hiding in the guitar box |
| 8 | Krabby Road | Formula on screen in gibberish | ≈2,617–2,620 | ✅ | n/a | ✅ | Paper reads "SECRET FORMULA for Krabby Patties", then xuogfjeil 1 tsp / gdsgehsg 4 cups / dhfhgh chopped / …ds 2TBSP. Crop `10_krabby_road_formula_gibberish.png` |
| 9 | Plankton's Army (Jan 19, 2004) | Book: pinch of salt / three teaspoons of chopped onions / cup of love / four heaping pounds of freshly ground… Plankton | "first 100 disc 08", ch. 6, ≈4,085–4,105 | ✅ | ✅ | ✅ | Plankton reads it aloud; the pages show a salt shaker, "1", a heart, "3", then Plankton's picture |
| 10 | Plankton's Army | Squidward: "Mr. Krabs, is this really the secret ingredient…?" / Krabs: "Of course not!" | ≈4,136–4,141 | ✅ | ✅ | ✅ | Squidward is holding the book |
| 11 | Goodbye, Krabby Patty? (Feb 20, 2017) | SpongeBob: "That'll be $1.99, please." / "Anyone can have a secret formula. We sell them in the gift shop." / paper: "This page intentionally left blank." | "next 100 disc 16", ≈972–989 | ✅ | ✅ | ✅ | There is also a price sign on the rack: "SECRET FORMULA $1.99" (crop 12). The paper reads "THIS PAGE INTENTIONALLY LEFT BLANK" (crop 13) |
| 12 | The Great Patty Caper (Nov 11, 2010) | Krabs: "We always start with… flour." "Next, we add barnacle shavings." | "next 100 disc 07", ch. 7, ≈4,055–4,062 | ✅ | ✅ | ✅ | |
| 13 | The Great Patty Caper | Sea salt vs. turmeric; "SCABS… salt comes after barnacle shavings… Or was it LESIONS?"; fetch the formula; Plankton flies out on a rocket | ≈4,070–4,110 | ✅ | ✅ | ✅ | Krabs holds sea salt and SpongeBob holds turmeric (frame 4,071) |
| 14 | SpongeBob on Parade (Mar 31, 2023) | Krabs: "Salt." / Plankton: "That's right, baby. Salt! It's got salt in it." | "third 100 disc 11", ≈4,044–4,059 | ✅ | ✅ | ✅ | Charred scrap reads SALT. Context: SpongeBob wrote the real formula on the parade float's prop paper, and the float crashed and burned |
| 15 | Shopping List (Sep 24, 2018) | SpongeBob: exotic list, won't find it at Barg'N-Mart; Krabs: "real ingredients at the Barg'N-Mart" | "third 100 disc 04", ≈10,048–10,052 and ≈10,499–10,505 | ✅ | ✅ | ✅ | The list shows "Hair from a Yeti Crab / Milk from Giant Fang Toothed Fish / Ghost Dandruff" |
| 16 | A Taste of Plankton (Feb 28, 2025) | SpongeBob: "A little secret ingredient A..." / Plankton: "Secret ingredient A?" | Seasons zip, S15 disc 2, ≈1,023–1,028 | ✅ | ✅ | ✅ | The cabinet holds rows of green jars: A B C D / E F G H / I J K L / M N O P… The Z jar is used. **No X jar is visible**, so the script doesn't claim one. Plankton is in SpongeBob's mouth. Crop `11_taste_of_plankton_lettered_jars.png` |
| 17 | A Taste of Plankton | Plankton ends on Patrick's tongue at the chum-eating contest | ≈1,346–1,381 | ✅ | ✅ | ✅ | |
| 18 | Growth Spout (Jul 19, 2009) | Krabs: "what was that secret ingredient…?" / SpongeBob: "It was love, Mr. Krabs. It was love." / Krabs laughs, then sighs | "next 100 disc 05", ≈2,000–2,014 | ✅ | ✅ | ✅ | |
| 19 | Sponge Out of Water (2015) | Fish: "It's love! The secret ingredient is love!" + swings a weapon at the camera, static | Seasons zip, movies, ≈1,486–1,493 | ✅ | ✅ | ✅ | ✏️ The weapon is a spiked ball on a stick, so the script says "spiked club" instead of "flail". Ticker: "STATUS OF MOB HAS BEEN UPGRADED FROM 'IRRITATED' TO 'ANGRY'" |
| 20 | Sponge on the Run (2020) | Krabs: "…more than just a list of ingredients and flavor-capturing methods… The real secret formula is sitting right here, SpongeBob SquarePants." | Seasons zip, movies, ≈4,204–4,223 | ✅ | ✅ | ✅ | Krabs on stage, Sandy and Squidward behind him |
| 21 | Call the Cops (Sep 27, 2018) | SpongeBob: "I can't cook without that formula! … The Krabby Patties are gonna taste like ch-ch-ch-chum!" | "third 100 disc 05", ≈2,761–2,775 | ✅ | ⚠ | ✅ | The last word is screamed through the chimney. Whisper renders it as a scream, and the burned-in DVD subtitle reads "ch-ch-ch-ch-ch-ch-ch-- chum!". The officer had just taken the formula bottle ("Well, now it's evidence", ≈2,752). **Add the on-screen caption "...chum!" in the edit** |
| 22 | Friend or Foe (Apr 13, 2007) | Plankton's scrap: "AND A PINCH OF CHUM" | S5 disc 1, ≈993 | ✅ | ✅ | ✅ | End of **Plankton's** version |
| 23 | Friend or Foe | Karen: "That's because it isn't." / "You're both liars. That's not how it happened at all." | ≈1,002–1,009 | ✅ | ✅ | ✅ | ✏️ About 10 s after the chum scrap, not "a minute". Script fixed |
| 24 | Friend or Foe (Karen's version) | Newspaper: "'Plab Patty' KO's Old Man Jenkins"; Krabs: "I can't believe we poisoned that sweet old guy!" | ≈1,071–1,078 | ✅ | ✅ | ✅ | *Bikini Bottom Weekly* front page |
| 25 | Friend or Foe | Krabs: "too much seaweed sauce" / Plankton: "You let it sit out too long!" | ≈1,085–1,091 | ✅ | ✅ | ✅ | |
| 26 | Friend or Foe | Door slam → shelf → seven containers into the pot | ≈1,103–1,111 | ✅ | n/a | ✅ | Stage 1 crops 02, 03, 06 |
| 27 | Friend or Foe | Krabs: "Well, that's ruined. But no use lettin' this go to waste. These kids'll eat anything." … "I've done it! I discovered the perfect patty batter!" | ≈1,110–1,123 | ✅ | ✅ | ✅ | Whisper skipped the batter line on the long pass; a short re-pass caught it (≈1,119.5) |
| 28 | Friend or Foe | Karen: "Plankton had pieced together his own creation, using memory and science." / Big Johnny spits the Chum Burger | ≈1,165–1,176 | ✅ | ✅ | ✅ | He spits it over both friends (frame 1,175.3) |
| 29 | Friend or Foe | "Do you think it was a good idea to open in the dump?" (used for "sold out of a dump") | ≈1,033 | ✅ | ✅ | ✅ | |
| 30 | Patty Caper | Plankton: "After thousands of failed attempts… all but one ingredient… on the R's… raw sewage." | ≈9,525–9,545 | ✅ | ✅ | ✅ | He reads from a long handwritten list |
| 31 | Patty Caper | SpongeBob sniffs Plankton's patty: "Yuck!" | ≈9,545 | ✅ | ✅ | ✅ | Patty with green stink lines |
| 32 | Patty Caper | Krabs in the dark office: "midway through today's lunch rush, we ran out of the secret ingredient… to the secret formula!" | ≈9,318–9,330 | ✅ | ✅ | ✅ | X bottle in one claw, formula scroll-in-bottle in the other (frame 9,329) |
| 33 | Patty Caper | SpongeBob: "isn't that the stolen secret ingredient?" / Krabs: "I'm not holding any... secret ingredient!" | ≈9,867–9,876 | ✅ | ✅ | ✅ | |
| 34 | Single Cell Anniversary (Jun 3, 2009) | Karen orders a Krabby Patty, scans it, prints the formula | "next 100 disc 04", ≈7,459–7,469 | ✅ | ✅ | ✅ | ✏️ Stage 1 said she "prints it, then explodes". The print happens in a flashback early in the episode, and the short-out happens at the end. Script now only claims the scan and print. Her screen reads "SECRET FORMULA" (crop 16) |

## Non-episode facts

| Claim | Source | Status |
|---|---|---|
| Vincent Waller: "The one thing I can tell you that Steve Hillenburg has let slip is there is absolutely no meat in the Krabby Patty. There is no animal product in there." | CinemaBlend, Mick Joest, July 22, 2017 (interview with Waller) | ✅ The archived Waller **tweets** cited by Fandom could not be opened (web.archive.org is unreachable from this machine), so the "gibberish on purpose" tweet is **not** used |
| A black X (St Andrew's cross) on an orange square was the EU symbol for "harmful" | EUR-Lex Directive 67/548/EEC Annex II (Stage 1); BAuA and the European Commission: black symbols on orange squares, replaced by red-bordered diamonds from June 1, 2015 | ✅ Script says "for decades in Europe" without a start year |
| Chum is chopped-up fish used as bait | General definition | ✅ |

## Absolute-claim searches (all 1,147 transcripts)

| Claim | Search | Result |
|---|---|---|
| "About a hundred and fifty pages" mention the formula | transcripts containing "formula" | 150 ✅ (wiki transcript pages, including specials, movies and games) |
| $1.99 next to the formula | "1.99", "ninety-nine", "ninety nine" | Only Patty Caper (secret ingredient) and Goodbye, Krabby Patty? (gift-shop fake). The script doesn't claim "only"; it just links the two |
| "Secret ingredient" scenes | "secret ingredient" | 13 transcripts. The bottle only appears in Patty Caper. Kelpshake's "secret ingredient" (Best Frenemies) is a different product |
| Softened absolutes | | "every time it cuts away" → "the show loves cutting away"; "the most detail we ever get" → "the most detailed cooking scene I found"; "only ever reorders one" → "the one Krabs has delivered"; "the only thing Plankton has never had" → "the one thing Plankton says he's missing"; "never in that cabinet" → "didn't come out of a cabinet. It came on a truck" |

## Visual claims and crops

- **01** Friend or Foe flame bottle vs. Patty Caper X bottle: NOT the same bottle. The script says so out loud.
- **10** Krabby Road gibberish formula (new).
- **11** A Taste of Plankton lettered jars (new).
- **12** Gift-shop sign "SECRET FORMULA $1.99" · **13** "This page intentionally left blank" · **14** Krabs holding the X bottle and the formula bottle · **15** Parade "SALT" scrap · **16** Karen's "SECRET FORMULA" scan (all new).
- The 02–09 crops from Stage 1 still stand.

## Source footage problem (for Stage 3)

Every rip found so far has **burned-in subtitles**: the Best 300 discs, the Seasons zip discs, *Sponge Out of Water* and *Sponge on the Run*. They're fine for checking, but they'd put subtitles on screen in the video. See the note to you in chat.
