import re
src=open("script_src.txt").read()
secs=[]
for blk in src.strip().split("\n## "):
    head,*lines=blk.lstrip("# ").split("\n"); secs.append((head,[l for l in lines if l.strip()]))
out=[]
W=out.append
W("""# Who REALLY Runs Bikini Bottom? Stage 2: Script and fact-check

Angle A ("The Org Chart"), approved. Every character line below has been checked against the episode **audio** (Whisper `medium.en` or `small.en` on the actual clip), the **DVD subtitle track** where the rip has one, and the **frames** (who's speaking, what's on screen). The wiki transcripts were only used to find things, never as proof.

**Runtime estimate:** about 16 minutes 10 seconds (2,001 narration words plus about 540 words of character clips, at your reference videos' pace of about 157 words a minute). Your references run 12 to 16 minutes, so this sits at the long end. Optional cuts are listed in section 1.

---

## 1. Things you should know before approving

**Corrections to the wiki (the script uses what's actually said):**
1. **Sponge-Cano!:** the mayor says "**Your** government is working tirelessly...", not "The government" as the wiki has it. Confirmed by Whisper `small.en`, Whisper `medium.en` (word confidence 0.82 on "Your") and the DVD subtitles.
2. **SpongeBob's Last Stand:** the sign reads "Plan approved **and** sponsored by **Sheldon Plankton** Enterprises", not "approved by and sponsored by Sheldon J. Plankton". And the line "Seems as though the ayes have it" is said by **Plankton**, not the mayor. That's a better beat, so it's in the script.
3. **The movie:** Neptune doesn't just "hear" about the theft. He holds up the forged note himself, and later Squidward spells out the frame-up. Both are on screen.

**New finds that went into the script:**
- Last Stand: SpongeBob and Patrick are arrested for "Unlicensed use of a sitar."
- Banned in Bikini Bottom: Plankton is the one who phones the chief of police ("Cops, I need you!").
- Plankton's Old Chum: Plankton **invents** Chum Day on the spot to get out of a conversation with SpongeBob. The mayor who declares it is Ms. Mayor (a woman with purple hair and a MAYOR sash).
- What Ever Happened to SpongeBob?: the New Kelp City mayor is drawn with the same green, top-hat design as Bikini Bottom's mayor (see the crops).

**The mayor crops (your side-by-side rule):** `stage2_evidence/01_mayors_side_by_side.jpg`. What they show:
- **Green fish, top hat, mustache:** Doing Time (2002), The Great Snail Race (2003), the New Kelp City mayor (2008), Drive Thru (2011), Safe Deposit Krabs (2013).
- **Purple, slick black hair, grey suit, teal tie:** SpongeBob's Last Stand (2010).
- **Purple, blue quiff, navy suit, green tie:** Sponge-Cano! (2011).
- **Ms. Mayor, purple hair, MAYOR sash:** Plankton's Old Chum (2019).
- The two purple ones may be the same character redrawn, so the script doesn't give a number. It describes the looks and says "they just sort of rotate in."

**Source quality for the late episodes:**
- Kwarantined Krab and Big Top Flop only exist on the Internet Archive as 720x576 rips with **burned-in captions**, and Dailymotion has nothing usable. Both lines are verified by audio and frames; in Big Top Flop the burned-in caption also matches.
- **Zoom test result (your call: zoom only if it doesn't hurt):** Kwarantined Krab's clip (4876 to 4882) has no captions on screen at all, just a small logo at the right edge, so it runs full frame. In Big Top Flop, cropping above the captions (about 1.39x) cuts off the permit's ribbon seal and part of Mudcrab's face and goes soft, so that one runs **with captions**, uncropped. Both get the aspect ratio corrected. Everything else comes from clean DVD-derived rips.

**Real Bikini aside, sourcing:**
- **Primary (U.S. Navy, 1946)**, *Operation Crossroads: The Official Pictorial Record*:
  - King Juda "relaxes with some of his subjects" on Rongerik.
  - "On March 7, 1946, the population of Bikini was moved to Rongerik in LST 1108, a total of 161 persons making the trip."
  - "Rongerik affairs are watched over by military government officials."
  - That is why the script says **161**, not the 167 Wikipedia uses.
- **Footage:** NARA 428-NPC-18022 shows LST 1108 and the canvas-roofed huts the book describes.
- **Secondary (Wikipedia, *Bikini Atoll*):** "by early 1948 the people were close to starvation". I couldn't open the underlying sources from here. **Kept, per your call** (it's at the very end).
- *For the Good of Mankind* is the title of Jack Niedenthal's history (ISBN 978-982-9050-02-1). The script uses it only as a title.
- **Dropped:** the "good of mankind" quote attributed to Commodore Wyatt (I couldn't reach the primary source), the Mr. Lawrence 2024 quote (unverified) and anything about mutants or Tom Kenny (already used in the criminal video). You've okayed these cuts.

**Optional cuts if you want it closer to 14 minutes:**
- Big Top Flop beat (about 25 seconds).
- The Great Snail Race beat (about 25 seconds).
- The New Kelp City handover (about 35 seconds).
- The Mindy line is already cut.

**Verified but cut for time:**
- Safe Deposit Krabs bank speech (kept in the crops only).
- Potato Puff, Ride Patrick Ride, PL-1413, Pet the Rock, Food Con Castaways, Good Neighbors and the tax jokes.
- Plankton's "I'm in control" from the movie: he says it just as he's losing control, so using it as a victory line would misrepresent the scene.

**CTA:**
- Placement: about 9:48 of about 16:10 (61%), between the Law and Crown chapters, the natural pause before the royal half.
- Style: themed and starting "Quick thing...", like your references.

---

## 2. The script

Format: **VO** is the narration (Jeremy). **CLIP** is the character's real audio, cut in at that point. Clip times are the timestamps in the source file I verified against (for the "pair" rips and captioned discs, the time in that file, not in the episode). The `[V#]` tag points to the verification log in section 4.
""")
for h,ls in secs:
    title,t=[x.strip() for x in h.split("|")]
    W(f"\n### {title}  (approx. {t})\n")
    for l in ls:
        if l.startswith("VO:"): W(f"**VO:** {l[3:].strip()}\n")
        else:
            p=[x.strip() for x in l[5:].split("|")]
            W(f"> **CLIP** [{p[2]}] *{p[0]}*  \n> {p[1]}\n")
W("\n---\n\n## 3. Voiceover chunks for ElevenLabs (Jeremy)\n\nOne chunk per section, narration only. Each blank line is where a clip gets cut in, so pause there or I'll split in the edit. All numbers are spelled out as spoken.\n")
for h,ls in secs:
    title=h.split("|")[0].strip()
    W(f"\n**Chunk: {title}**\n\n```\n"+"\n\n".join(l[3:].strip() for l in ls if l.startswith("VO:"))+"\n```\n")
out.append(open("/tmp/claude-0/s/653417063694/scratchpad/verify_log.md").read())
open("/home/user/main/sinistory/who-really-runs-bikini-bottom/02_script_and_factcheck.md","w").write("\n".join(out))
