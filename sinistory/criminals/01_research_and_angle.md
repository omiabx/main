# The Sinistory: "Why Is Everyone in Bikini Bottom a Criminal?"
## Stage 1: Research, angle, outline, titles, thumbnails

Status: **waiting for your approval.** Nothing has been scripted or rendered yet.

---

## 0. How I checked things (read this first)

| Mark | Meaning |
|---|---|
| **T** | Checked against the episode transcript, pulled from the SpongeBob wiki API (the full 1,143-page transcript corpus is saved in `research/transcripts/`) |
| **D** | Air date and season taken from the Wikipedia season page (`research/wikipedia/s1–s17.json`) |
| **A/F** | Checked against the episode's **audio and frames**. **Nothing in this document has A/F yet.** That happens in Stage 2, before you get any voiceover chunks. |

Everything below is marked **T + D** unless I say otherwise. Wiki wording is treated as a lead. Stage directions in particular ("handcuffs him", "looking drunk") will get checked against the frames. Quoted lines will get checked word for word against the audio.

**Corpus:** 667 main-series segments listed on Wikipedia for Seasons 1 to 17 (through *Upturn's Bunch*, Nov 20 2026). 660 of them matched a wiki transcript. The 7 without one are clip-show specials, not episodes.

---

## 1. Style analysis of the reference video

File: `ref/reference.mp4`, 12:12, 1920×1080, 30 fps, AAC 48 kHz. Measured **−14.0 LUFS integrated, −2.0 dBTP**, LRA 3.5 LU.
Transcript with word timings: `ref/ref_transcript.txt` / `.json`. Contact sheets every 4 seconds: `ref/gsheet_01–06.jpg`.

### Writing and voice
- **Pace:** 1,859 narrated words in 12:08, about **153 wpm**. Median pause between lines is about 0.46 s. Fast, but it breathes.
- **Cold open recipe:** an exact date plus a deadpan literal description of the premise ("On July 31st, 1999, a guy about the size of a sesame seed walked into a burger place..."), then the **character's real line dropped in with original audio**, then a stack of absurd true facts, then a **reframe** ("This rivalry is a breakup."), then a **promise** ("And one of them is the bad guy. I'll tell you which one at the end.").
- **First person and confessional:** "I went back and rewatched a stupid number of Plankton episodes. More than a grown adult should." You admit the obsession, which makes you credible.
- **Modern analogies as punchlines:** "opening a lemonade stand in the Costco parking lot and calling it strategy", "checking your ex's Instagram from a second account".
- **Production trivia** used as texture (Hillenburg, Mr. Lawrence, Nickelodeon wanting a celebrity voice).
- **Opinions stated plainly:** "I'm choosing to ignore that. Because this version is better."
- **Planted callbacks:** "Remember the balloon. It comes back." The ending returns to the opening image and closes on the character's own line ("I WENT TO COLLEGE!").
- **No CTA at all** in the reference, and no sponsor read.
- **Where your rules overrule the reference:** the reference leans on stacked fragments ("Badly. Historically badly.", "Same door. Same crab.") and lists of three. Your banned list wins. I'll keep the callback device but write it in full sentences.

### Visual language (from the frames)
- **Two backgrounds:** dark navy evidence board (about `#111828`, with a soft vignette) and cream paper with grain (about `#e1daca`, darker at the edges).
- **Chapter cards:** small typewriter "PART 1" in grey over a heavy condensed sans headline in near-black, with a hand-drawn **red underline** (about `#c92325`). Five parts in a 12-minute video.
- **Polaroids** pinned with a red pushpin, slightly rotated, with a slow push-in. Captions are handwritten small caps: "Friend or Foe (Season 5, 2007)".
- **Episode tag** in the lower left: a dark translucent box with typewriter caps, "ENEMY IN-LAW · 2005".
- **Paper props:** index-card grids with red check marks (episodes watched), name cards with red "?", a **tally sheet on lined notebook paper** with red handwritten scores and an asterisk footnote, box-and-arrow diagrams, a joke pie chart ("About Krabs: 100%"), a fake phone story screen.
- **Footage:** mostly cropped to fill 16:9. It's sometimes left **4:3 pillarboxed** and sometimes **desaturated to black and white** for "the past" or "versions". Ken Burns zooms throughout. Simple red graphic motifs (a balloon, falling coins) on navy as visual callbacks.
- **Pacing:** about 365 detected visual changes in 12 minutes. Many are punch-ins on the same image, so the real cut rate is roughly one every 2 to 4 seconds.

### Sound
- **No music bed:** about 12% of 100 ms windows sit below −50 dB, so the gaps really are silent. That matches your spec.
- Character lines are inserted with their original audio, ducked by nothing because nothing else is playing.

---

## 2. Verified facts (T + D), grouped by what they prove

### A. The jail is literally full (the spine of the video)
**The Krusty Slammer**, S12, aired **Jan 27, 2019**
- Plankton is arrested for vandalism. Plankton: "Arrest? For what? I didn't even steal anything this time." Mr. Krabs: "Vandalism's a crime too."
- Lady officer: **"Oh no, the prison is full!"** The stage direction says the jail is "completely overcrowded with criminals" (needs a frame check). "Looks like we'll just have to set you free."
- Lady officer: **"Well, you know what they say. Don't stop the crime if you can't enforce the time."**
- Plankton: **"Eat it, Krabs! I'm off to re-offend."**
- The officer offers money to anyone who'll hold the overflow. Krabs: "We can lock him up at my place, the Krusty Krab." He's paid on the spot.
- Krabs: "The Krusty Krab is a prison now." Squidward: **"Oh, big deal. I've been a prisoner here for years."**
- The police bring more prisoners and more cash. Prisoner #1: "Aye, the Krusty Krab. I used to eat here." Prisoner #2: **"What a coincidence! I used to rob here."**
- Krabs sells a "Prison Patty" to the customers. Plankton leaves at the end: "I hope it's worth what you're paying for it."

### B. Every core character has been handcuffed or jailed on screen
Search: every main-series transcript, for arrest, handcuff and jail wording plus police wording near each name.

| Character | Episode (air date) | What happens (T) |
|---|---|---|
| **Squidward** | Good Ol' Whatshisname (Jul 23, 2007) | Grabs a man's wallet only to read his name. Cop: "Tell it to the judge, lawbreaker." In his cell: "Only 364 days and 9 years left..." |
| | Professor Squidward (Feb 19, 2009) | "Squidward Q. Tentacles, I'm placing you under arrest for impersonating a genius." |
| | Squid Defense (Jan 1, 2013) | Ends in cuffs: "Am I under arrest?" "You sure are!" *(reason to confirm in the episode)* |
| **Sandy** | Someone's in the Kitchen with Sandy (Jul 19, 2009) | Plankton breaks into her treedome and steals her fur to wear as a disguise. The police arrive, and Sandy says "Take this sicko away!" Cop: "Actually, we're referring to you, ma'am. Public nudity is against the law in this county." *She gets cuffed. Nothing on the page shows the thief being taken.* |
| **Patrick** | The Smoking Peanut (May 12, 2001) | Booked over a peanut. Patrick: "I was looking for me all the time! It's the perfect crime!" |
| | Driven to Tears (Feb 19, 2007) | Sentenced to 90 days for littering (SpongeBob takes his place). |
| | Call the Cops (Sep 27, 2018) | Officer: "One too many Goofy Goobers again, eh, Patrick?" He pulls the **cell key out of his own belly button.** |
| **SpongeBob** | Doing Time (Jan 21, 2002) | Tries to rob the First Nautical Bank with a sock on his head, so he can get into jail and break Mrs. Puff out. Teller: "Umm, you're facing the wrong way, sir." |
| | Driven to Tears (Feb 19, 2007) | Judge: "Well, considerin' there's no legal precedent... oh, what the heck. 90 days!" |
| | Party Pooper Pants (May 17, 2002) | Caught tunneling into his own house in a bunny suit. The cops accept "I live here!" and leave, then come back: "if you're throwing a party... why weren't we invited?" Cuffed, taken away in a pillory. Next day: "All night in the stony lonesome... in a bunny outfit." |
| | Cave Dwelling Sponge (Sep 23, 2017), Bubbletown (Oct 28, 2018), SpongeBob's Last Stand (Apr 22, 2010) | Arrested or jailed (details in Stage 2) |
| **Mr. Krabs** | The Krusty Sponge (Jul 24, 2007) | "People of Bikini Bottom vs. Mr. Krabs." The jury is made up of the customers he made sick: "guilty of all charges." |
| | Patty Caper (Aug 5, 2008) | Stole his own secret-ingredient delivery to dodge a $1.99 charge. Judge Trout: "the crime of grand theft". The sentence is giving away Krabby Patties for free all day. |
| | The Wreck of the Mauna Loa (Oct 9, 2010) | Cuffed for "operating a danger to public safety". Cop, whispering: "Honestly, I think you'll be safer in prison." |
| | Teacher's Pests (Oct 21, 2017) | "You cause a little 300 boat pile-up, and they send you to boating school." |
| **Plankton** | 7 on-screen arrests or jail stints | Goo Goo Gas, Krabby Road, Sweet and Sour Squid, Fiasco!, Jailbreak!, Call the Cops, The Krusty Slammer. He's also "on probation" in Girls' Night Out (Nov 4, 2018). |
| **Mrs. Puff** | 8 on-screen arrests or jail stints | See section C. |

**Absolute-claim check:** I also searched Pearl, Gary and Karen. **None has an on-screen arrest** (Gary's closest is a mass "you animals are under arrest?" in *Gary & Spot*, and he escapes). So the safe wording is **"every main character except Pearl, Gary and Karen"**, or "the whole main cast" if we define it as SpongeBob, Patrick, Squidward, Krabs, Sandy, Plankton and Mrs. Puff.

### C. The law goes after the nearest adult: Mrs. Puff
| # | Episode (air date) | Why she's arrested (T) |
|---|---|---|
| 1 | Hall Monitor (Aug 28, 1999) | SpongeBob wrecks the town and says "Wait a minute, Patrick, **I'm the maniac!**" Cop: "We'll take that as a confession." Puff: "I'm the one who gave him the uniform... He's my responsibility." She teaches class from jail: "I'd like to see you after class... 6 months from now!" |
| 2 | No Free Rides (Apr 14, 2001) | Puts on a ski mask to steal back the boat she gave SpongeBob, then crashes into a police car. *(A genuine crime of her own.)* |
| 3 | Doing Time (Jan 21, 2002) | "Hold it, you can't arrest him! He's just a student driver!" Officer Nancy: **"We're not talking about him!"** |
| 4 | Ditchin' (Nov 28, 2008) | Cuffed for ditching jury duty. |
| 5 | Summer Job (Mar 23, 2010) | Crashes into the Krusty Krab: "Oh no! Not again!" |
| 6 | Oral Report (Mar 26, 2011) | Cop: "Under penal code 26-1 quote, 'The boating instructor is responsible...'" SpongeBob finishes it: "...for any minor delinquent actions under that teacher's care." |
| 7 | Bumper to Bumper (Nov 17, 2012) | "You, ma'am, are a **parole violator**." She crossed a county line. |
| 8 | Potato Puff (Apr 22, 2022) | Holds out her fins: **"I know the drill."** |
| + | Move It or Lose It (Oct 21, 2012) | "I can't afford to go back in the slammer!" |
| + | Student Driver Survivor (Dec 17, 2024) | Opens a desk full of weapons, then: "No. I am not going back to the slammer." |

**Tally: Mrs. Puff 8, Plankton 7.** It's close enough that one reclassification flips it. I've run three search passes, but this is **provisional until the A/F check in Stage 2.** I won't put it in a title or thumbnail unless it survives.

### D. The courts and cops are a joke (and the show knows it)
- **Life of Crime** (May 5, 2001): Krabs on a barrel: **"There ain't nothing worse than a thief! Thieves need to be locked up forever!"** Later SpongeBob and Patrick turn themselves in for stealing a balloon. Officer Rob: "If you can't do the time, don't do the crime!" A few seconds later: "Okay, time's up." It was Free Balloon Day.
- **SpongeBob Meets the Strangler** (Oct 11, 2004): the Strangler escapes from the squad car. Officer Nancy: **"Oops, not again."**
- **Call the Cops** (Sep 27, 2018): Plankton: "But I'm innocent!" Officer: **"No one is innocent!"** Plankton: **"Whoa. Things got dark fast."** The cop seizes the secret formula as "evidence". Krabs dresses as a cop ("the navy is sort of like the cops...of the sea"). SpongeBob arrests a little girl for selling cookies without a license, and she turns out to be "the most notorious criminal in Bikini Bottom", Helen the Felon.
- **Nasty Patty** (Mar 1, 2002): Krabs and SpongeBob think they killed the health inspector and bury him. When Officer Nancy pushes, Krabs: **"Okay! I confess! SpongeBob killed him!"**

### E. Follow the money: the law protects Krabs
- **Krabby Road** (Mar 3, 2008): Plankton is the jail's "number one inmate" in maximum security. Officer: "What he'd do? Rob a bank?" Guard: **"Worse! He'd tried to steal the Krabby Patty formula."**
- **Sweet and Sour Squid** (Jul 20, 2011): Plankton gets taken away for something SpongeBob says he didn't do. Krabs covers SpongeBob's mouth: **"Just let the legal system run its course."**
- **Fiasco!** (Apr 5, 2012): the officer jails Plankton and says "Thanks for clearing this whole mess up, Mr. Krabs."
- **Growth Spout** (Jul 19, 2009): Squidward starts dialing the police. Krabs: "if I go to prison, who's gonna feed Pearl?" Krabs then hands over his gold tooth so Squidward won't make the call.
- **The Krusty Slammer** (above): the police pay Krabs per prisoner.

### F. The nuclear fan theory (real-world, archival footage beat)
- Wikipedia (*SpongeBob SquarePants*, Setting): Bikini Bottom is "located in the Pacific Ocean beneath the real-life coral reef known as Bikini Atoll". **Also: "In 2015, Tom Kenny... denied a fan theory claiming that the series' characters are mutants who were exposed to nuclear testing at Bikini Atoll."** *(I'll trace the 2015 primary source in Stage 2.)*
- Wikipedia (*Bikini Atoll*): the U.S. detonated **23 nuclear devices there between 1946 and 1958**, and 167 residents were relocated in 1946.
- Wikipedia (*Operation Crossroads*): test Able, **July 1, 1946**. Test Baker, **July 25, 1946**.
- **Public-domain footage on the Internet Archive:** Universal Newsreel *Operations Crossroads Underway* (1946-07-01) and *First Pictures Atomic Blast!* (1946-07-08), both marked public domain, plus National Archives reel NPC-18514 ("A Day... Operation Crossroads", Public Domain Mark).

### G. Big-picture number (transcript-based, will be shown as "by my count")
- Police, jail, arrests or handcuffs come up in **167 of 660 transcripts (about 1 in 4)**. That's a word search, so it counts mentions, not arrests. On screen it would be worded as "cops or jail come up in about one in every four episodes."

---

## 3. Angle options

### Angle A: "The Rap Sheet"
Book every character one at a time, with a mugshot polaroid, charges and sentence, ending with the overflow jail.
- **For:** easy to follow, fits your polaroid look, lots of clip insertions.
- **Against:** it's a list, and it doesn't really answer *why*.

### Angle B: "The System Is the Criminal" ⭐ *recommended*
Everyone in Bikini Bottom is a criminal because the town's law punishes whoever's nearest and pays whoever's richest. Cops, courts, laws, prisons: each part uses the characters as case studies. Payoff: the jail is full, so the overflow gets handed to Mr. Krabs for cash.
- **For:** it answers the title, has a real dark twist (a privately run burger prison), and has a natural "I'll tell you at the end" promise (who has the longest record, and who profits).
- **Against:** it needs the A/F checks to hold, especially Mrs. Puff's count.

### Angle C: "Follow the Sponge" (ragebait)
SpongeBob is Bikini Bottom's crime wave. He's at the scene of most arrests, and the law explicitly exempts him ("He's just a student driver." "We're not talking about him!").
- **For:** provocative title and comments ("SpongeBob belongs in prison").
- **Against:** it needs a full count of the arrests SpongeBob caused (Stage 2 work), and Sandy and Squidward don't fit.

**My recommendation:** B as the spine, A's rap sheet as a fast Part 1 montage, and one ragebait line from C ("the most dangerous driver in the ocean is protected by law") in Part 3.

---

## 4. Timed outline (Angle B), target about 13:45

About 1,950 narrated words at your ~150 wpm, plus about 60 to 70 s of inserted character lines.

| Time | Section | Beats |
|---|---|---|
| 0:00–1:10 | **Cold open** | Jan 27, 2019: Plankton cuffed for vandalism. "Oh no, the prison is full!" "Don't stop the crime if you can't enforce the time." "I'm off to re-offend." Reframe: the jail isn't full of Planktons. Quick cuff montage (Sandy, Squidward, Patrick, SpongeBob, Krabs, Puff). Method line: I went through 660 transcripts. **Promise:** the longest record in town isn't Plankton's, and someone is making money off all of it. |
| 1:10–3:00 | **Part 1: The Usual Suspects** | Mugshot polaroids with stamped charges: Squidward (wallet, "364 days and 9 years"; "impersonating a genius"), Sandy (her fur gets stolen and *she* gets arrested), Patrick (the peanut; owns a key to the cell), SpongeBob (sock-on-head bank robbery facing the wrong way), Krabs (convicted by a jury of his poisoned customers). Line: the only main characters with no arrest are Pearl, Gary and a computer. |
| 3:00–4:00 | **Part 2: It's Not the Nukes** | Bikini Atoll, 23 tests from 1946 to 1958, Operation Crossroads newsreel. Fan theory: mutants. Tom Kenny shot it down in 2015. And radiation doesn't explain why the cops keep arresting the victim. |
| 4:00–6:40 | **Part 3: Wrong Person, Every Time** | Mrs. Puff's record in order. "I'm the maniac." "We're not talking about him!" Penal code 26-1. Parole violator. "I know the drill." The 2024 weapons desk. **Tally sheet: PUFF 8, PLANKTON 7.** (Ragebait line here.) |
| ~6:30 | **CTA** (about 10 s) | In-world and dry, right after the tally reveal while attention peaks. Example of the *tone*: "Subscribing is still legal in Bikini Bottom. I checked penal code 26-1." With an index card stamped SUBSCRIBED. One line, no begging, no end-screen beg. |
| 6:40–8:20 | **Part 4: The Court of "Oh, What the Heck"** | "No legal precedent... oh, what the heck. 90 days!" Jury of the poisoned. Grand theft punished with a free-patty day, which is basically a marketing campaign. |
| 8:20–10:10 | **Part 5: To Protect and Serve** | "Oops, not again." Free Balloon Day ("If you can't do the time..."). "No one is innocent!" / "Things got dark fast." The cop seizes the formula as evidence. Helen the Felon. |
| 10:10–12:50 | **Part 6: Follow the Money** | "Worse! He'd tried to steal the Krabby Patty formula." "Just let the legal system run its course." "Thanks for clearing this whole mess up, Mr. Krabs." The gold-tooth bribe. Back to the Krusty Slammer: paid per prisoner, Prison Patty, "I used to rob here." Krabs's own line from 2001: "Thieves need to be locked up forever!" |
| 12:50–13:45 | **Ending** | Pay off both promises (longest record: Mrs. Puff; who profits: Krabs). Callback to the cold open. End on a character line, Squidward's **"Oh, big deal. I've been a prisoner here for years."** No moral. |

---

## 5. Title options
1. **Why Is Everyone in Bikini Bottom a Criminal?** (your working title; the question works as a curiosity gap)
2. **Bikini Bottom's Jail Is Full** (short, concrete, intriguing; pairs with thumbnail 3)
3. **Mrs. Puff Has Been Arrested More Than Plankton** (strongest hook. **Only if the 8 to 7 count survives Stage 2.** Otherwise "Mrs. Puff Has a Longer Record Than Plankton" fails too, and we fall back to 1 or 2.)

---

## 6. Thumbnail concepts (aiming for 5%+ CTR)
All in the channel palette (navy, cream paper, red), with 3 words of text or fewer.

1. **"PUFF'S MUGSHOT"** ⭐ Mrs. Puff in prison stripes (frame from *Doing Time* or *Potato Puff*) against a height-chart wall, holding a booking placard reading **"8"**. A small Plankton mugshot polaroid pinned beside her reads "7", with a red "?". Text: **"WORSE THAN PLANKTON?"** Why it works: a familiar face, a number, and a surprise. *(Depends on the count.)*
2. **"THE LINEUP"** The whole cast lined up against a height chart, each holding a placard: SpongeBob, Patrick, Squidward, Sandy in her suit, Krabs, Mrs. Puff. Plankton is a speck below the 1-foot line with a big red circle around him. Text: **"ALL GUILTY"**. Why it works: instantly readable, and the circle on the tiny guy is the hook.
3. **"THE KRUSTY SLAMMER"** The Krusty Krab at night wrapped in barbed wire under a searchlight (frame from *The Krusty Slammer*), with Krabs in his money coat in front. Text: **"JAIL IS FULL"**. Why it works: a weird image and an obvious question, but less face-driven, so I'd expect it to trail options 1 and 2.

I'll build 2 or 3 mockups at Stage 4 so you can A/B test them in YouTube's Test & Compare.

---

## 7. Footage sourcing (Internet Archive, checked today)
| Seasons | Source | Format | Notes |
|---|---|---|---|
| 1, 2 | `spongebob-disc-2.-title-17`, `spongebob-squarepants-complete-second-season-disc-1` | NTSC DVD rip, 480p | Good |
| 3, 4 | `sb-s-3-d-1` | NTSC, 480p | Good |
| 5 | `sb-season-5-disc-1`, `sb-season-5-disc-3_202604` | NTSC, 480p | Good |
| 8 | `sponge-bob-square-pants-season-8-disc-2` | NTSC, 478p | Good |
| 9, 10 | `sb-s-10-d-1` | NTSC, 480p widescreen | Good |
| 6, 7, 11–13 | `spongebob-first-100-disc-01-1-8_202605` ("Best 300") | **PAL 576p / 25 fps** | PAL runs about 4% fast, so voices may be pitched up. I'll check against an NTSC copy and correct by 24/25 before any line goes in. |
| 14–17 | `spongebob-complete-first-season-1-20` (zipped per season) | PAL, inside zips | The zips won't seek, so these mean full downloads. Only *Student Driver Survivor* (S15) is in the outline from here. |
| Archival | Universal Newsreels and National Archives (Operation Crossroads) | Public domain | As listed in 2F |

Dailymotion stays a fallback only. YouTube isn't used.

---

## 8. Open items for Stage 2 (before any voiceover chunks)
- A/F check of every quote and stage direction above: who says it, the context, the object (e.g. that Patrick's key really comes from his belly button, and that the "completely overcrowded" jail really is shown).
- Re-count Mrs. Puff against Plankton from the footage itself.
- Confirm the reason for Squidward's arrest in *Squid Defense*, and the arrests in *Cave Dwelling Sponge*, *Bubbletown* and *SpongeBob's Last Stand*.
- Trace Tom Kenny's 2015 denial to a primary source.
- PAL pitch test.

---

## Your decisions needed
1. **Angle:** B (recommended), A or C?
2. **Length:** about 13:45 OK? (The reference is 12:12.)
3. **Title direction:** 1, 2 or 3 (3 only if the count holds)?
4. **Thumbnail:** which concept(s) should I mock up?
5. **CTA:** placement right after the Mrs. Puff tally (~6:30) with an in-world joke. OK?
