"""Full edit decision list for 'Who REALLY Runs Bikini Bottom?'.
Pieces of narration (VO file + phrase range) alternate with show clips.
Shots over narration start at a phrase; board elements appear at a phrase."""

CLIPS = {  # key: (source, in, out)  -- pinned from word timestamps (s4/clips_final.json)
 "C1": ("sc", 347.75, 356.25), "C2": ("sc", 360.78, 369.58), "C3": ("sc", 387.0, 394.64),
 "C4": ("dt", 63.9, 65.7), "C5": ("dt", 67.15, 72.75), "C6": ("sr", 383.75, 385.0),
 "C8": ("wh", 992.85, 1002.0), "C10a": ("sc", 517.7, 520.85), "C10b": ("sc", 526.4, 529.7),
 "C11": ("ls", 386.65, 392.0), "C12": ("ls", 470.4, 477.7), "C13": ("ls", 481.0, 497.4),
 "C13b": ("ls", 497.7, 502.7), "C14": ("ls", 502.95, 509.4), "C15": ("ls", 691.0, 695.7),
 "C15b": ("ls", 701.6, 712.6), "C16": ("dr", 491.0, 497.6), "C16b": ("dr", 506.1, 513.7),
 "C16c": ("dr", 521.0, 529.6), "C17": ("bn", 281.45, 287.0), "C18": ("kw", 27.3, 31.9),
 "C19": ("bt", 27.3, 35.9), "C20": ("mv", 912.55, 917.4), "C21": ("mv", 855.3, 866.9),
 "C22": ("mv", 1191.6, 1197.2), "C24": ("mv", 1233.5, 1237.1), "C25": ("rd", 107.3, 123.2),
 "C26": ("rd", 251.05, 256.6), "C27": ("rd", 545.2, 555.7), "C28": ("bn", 495.5, 499.9),
 "C29": ("oc", 212.0, 220.9), "C29b": ("oc", 521.3, 526.7), "C29c": ("oc", 584.2, 587.3),
 "C30": ("mv", 2337.25, 2346.7), "C31": ("mv", 4281.4, 4284.5), "C32": ("rd", 630.2, 638.4),
 "C32b": ("rd", 642.4, 648.3),
}
CLIP_Y = {"C1": .55, "C2": .7, "C3": .7, "C4": .35, "C5": .35, "C10a": .3, "C10b": .3, "C16b": .3,
          "C16c": .3, "C25": .3, "C26": .35, "C27": .3, "C32": .3, "C32b": .45, "C13": .2, "C14": .4}

def F(src, a, b=None, y=None, z=(1.0, 1.06), freeze=False, desat=False, over=None):
    return dict(type="foot", src=src, a=a, b=(a if freeze else b), y=y, zoom=z, desat=desat, over=over or [])
def B(name, *els, bg="navy"):
    return dict(type="board", name=name, els=list(els), bg=bg)
def CH(num, title): return dict(type="chapter", num=num, title=title)
# board elements: (kind, cue_phrase or None=shot start, params...)
def label(t, at=None): return ("label", at, t)
def date(t, at=None): return ("date", at, t)
def pol(src, t, cap, x, y, w=620, rot=-2.0, yb=.5, at=None): return ("pol", at, src, t, cap, x, y, w, rot, yb)
def img(path, x, y, w, rot=0.0, crop=None, at=None, pin=True): return ("img", at, path, x, y, w, rot, crop, pin)
def card(t, x, y, size=78, at=None): return ("card", at, t, x, y, size)
def stamp(t, x, y, size=70, rot=-6, at=None): return ("stamp", at, t, x, y, size, rot)
def redcard(before, barw, x, y, size=60, at=None): return ("redcard", at, before, barw, x, y, size)
def notice(lines, at=None): return ("notice", at, lines)
def circle(box, at=None): return ("circle", at, box)

C = "Sponge-Cano! (Season 7, 2011)"
EDL = [
 # ---------------- COLD OPEN ----------------
 ("sec", "COLD OPEN", None),
 ("vo", "co", None, "say something", [
   (None, B("date", date("JANUARY 28, 2011"), pol("sc", 313.6, C, 900, 290, 780, -2.5))),
   ("a volcano", F("sc", 311.15)),
   ("half the town", F("sc", 330.85, y=.45)),
   ("everybody is packed", F("sc", 339.15, 340.80, y=.65)),
   ("waiting for", F("sc", 377.45, 380.05, y=.2)),
 ]),
 ("clip", "C1"),
 ("vo", "co", "your government caught", "drag him away", [
   (None, F("sc", 355.3, freeze=True, y=.5, z=(1.0, 1.05), desat=True,
            over=[card("“YOUR GOVERNMENT”", 960, 470, 96, at="your government")])),
   ("so i went", B("search", label("TRANSCRIPTS SEARCHED"), card("667 EPISODES", 470, 330, 78, at="667"),
                   stamp("1 EPISODE", 760, 520, 72, at="only one"))),
   ("and look how", F("sc", 352.75, y=.6, z=(1.0, 1.08))),
   ("somebody smashes", B("shelter", label("VOLCANO SHELTER · 2011"),
        pol("sc", 356.45, "The nameplate", 50, 240, 560, -4, .8, at="smashes"),
        pol("sc", 362.5, "One guy in the crowd", 650, 340, 560, 3, .5, at="one guy"),
        pol("sc", 367.8, "Bikini Bottom P.D.", 1250, 220, 560, -2, .5, at="the police"))),
 ]),
 ("clip", "C2"),
 ("vo", "co", "then spongebob gets", "natural disaster", [
   (None, F("sc", 380.15, 382.25, y=.7)),
   ("one question", F("sc", 382.35, y=.75)),
   ("in the middle", F("sc", 316.25, y=.5)),
 ]),
 ("clip", "C3"),
 ("vo", "co", "so who actually", None, [
   (None, B("chain", label("CHAIN OF COMMAND"),
        card("THE CROWN", 420, 250, 64, at="up to the crown"), card("THE LAW", 420, 410, 64, at="up to the crown"),
        card("THE VOTE", 420, 570, 64, at="from the mayor"), card("THE MAYOR", 420, 730, 64, at="from the mayor"),
        pol("mv", 1194.5, "The SpongeBob SquarePants Movie (2004)", 900, 170, 560, 3, at="somewhere along"),
        pol("rd", 104.5, "Rule of Dumb (Season 4, 2007)", 1180, 520, 560, -3, .35, at="official document"),
        stamp("REDACTED", 1000, 880, 70, -8, at="you wont guess"))),
   ("also keep an eye", B("name", label("THE PAPERWORK"),
        redcard("SPONSORED BY", 430, 960, 470, 70, at="keep an eye"))),
 ]),
 # ---------------- CHAPTER 1 ----------------
 ("sec", "1. The Mayor", None),
 ("vo", "ch1", None, "worried at all", [
   (None, CH(1, "THE MAYOR")),
   ("the mayor first", B("first", label("FIRST APPEARANCE"), pol("dt", 2.0, "Doing Time (Season 3, 2002)", 600, 220, 760, -2))),
   ("mrs puff is giving", F("dt", 28.0, y=.4)),
   ("theres a whole line", F("dt", 60.2, 63.85, y=.4)),
 ]),
 ("clip", "C4"),
 ("vo", "ch1", "up ahead", "scissors", [
   (None, F("dt", 69.5, freeze=True, y=.35, z=(1.0, 1.15))),
 ]),
 ("clip", "C5"),
 ("vo", "ch1", "mind you", "expectations", [
   (None, F("dt", 75.6, freeze=True, y=.5, z=(1.0, 1.1), over=[stamp("UNFINISHED", 1180, 330, 96, -7, at="unfinished")])),
   ("and he announces", F("dt", 68.6, y=.35)),
   ("then he cuts", F("dt", 72.75, y=.35)),
   ("thats the first thing", F("dt", 77.3, y=.4)),
 ]),
 ("vo", "ch1", "a year later", "torch with him", [
   (None, B("snail", pol("sr", 336.0, "The Great Snail Race (Season 3, 2003)", 600, 220, 760, 2, .3))),
   ("hes supposed to wait", F("sr", 345.0, y=.4)),
   ("to crawl over", F("sr", 376.3, freeze=True, y=.5, z=(1.0, 1.12))),
   ("two hours later", F("sr", 371.3, freeze=True, y=.5, z=(1.0, 1.0))),
   ("the mayor checks", F("sr", 380.6, 383.74, y=.3)),
 ]),
 ("clip", "C6"),
 ("vo", "ch1", "as far as this show", "rotate in", [
   (None, B("job", label("THE MAYOR'S ENTIRE JOB"),
        pol("dt", 73.4, "Cut a ribbon", 180, 260, 700, -3, .35, at="cutting ribbons"),
        pol("sr", 384.6, "Light a torch", 1000, 300, 700, 3, .3, at="lighting torches"))),
   ("now put the mayors", B("lineup", label("MAYORS OF BIKINI BOTTOM"),
        pol("dt", 70.0, "Doing Time (2002)", 60, 190, 540, -3, .2, at="in doing time"),
        pol("sr", 336.0, "Snail Race (2003)", 680, 170, 540, 2, .2, at="snail race"),
        pol("ls", 487.0, "Last Stand (2010)", 1300, 200, 540, -2, .3, at="last stand"),
        pol("sc", 518.3, "Sponge-Cano! (2011)", 60, 600, 540, 2, .2, at="in spongekano"),
        pol("dr", 529.0, "Drive Thru (2011)", 680, 620, 540, -3, .2, at="six months later"),
        pol("oc", 524.0, "Plankton's Old Chum (2019)", 1300, 600, 540, 3, .3, at="and by 2019"))),
   ("i searched every", B("search2", label("TRANSCRIPTS SEARCHED"), card("“ELECTION”", 470, 330, 78, at="election"),
        stamp("0 RESULTS", 760, 520, 80, at="zero results"))),
   ("we never see", B("lineup2", label("MAYORS OF BIKINI BOTTOM"),
        pol("dt", 70.0, "Doing Time (2002)", 60, 190, 540, -3, .2), pol("sr", 336.0, "Snail Race (2003)", 680, 170, 540, 2, .2),
        pol("ls", 487.0, "Last Stand (2010)", 1300, 200, 540, -2, .3), pol("sc", 518.3, "Sponge-Cano! (2011)", 60, 600, 540, 2, .2),
        pol("dr", 529.0, "Drive Thru (2011)", 680, 620, 540, -3, .2), pol("oc", 524.0, "Plankton's Old Chum (2019)", 1300, 600, 540, 3, .3),
        stamp("ELECTED: 0", 960, 560, 110, -8, at="never see"))),
 ]),
 ("vo", "ch1", "if youre wondering", "mayor back home", [
   (None, B("weh", label("TRANSFER OF POWER"), pol("wh", 990.0, "What Ever Happened to SpongeBob? (Season 5, 2008)", 560, 220, 800, -2, .3))),
   ("spongebob hits his head", F("wh", 413.5, 417.4, y=.5)),
   ("and wanders into", F("wh", 570.0, y=.3)),
   ("where he gets rid", F("wh", 850.0, y=.3)),
   ("the citys mayor", F("wh", 984.0, y=.3)),
   ("and he looks exactly", B("twins", label("SPOT THE DIFFERENCE"),
        pol("dt", 70.0, "Mayor of Bikini Bottom", 120, 240, 760, -3, .2),
        pol("wh", 990.0, "Mayor of New Kelp City", 1000, 260, 760, 3, .2, at="exactly like"))),
 ]),
 ("clip", "C8"),
 ("vo", "ch1", "after 20 years", "car window", [
   (None, F("wh", 1001.4, freeze=True, y=.3, z=(1.0, 1.08), desat=True,
            over=[card("20 YEARS IN OFFICE", 960, 380, 90, at="after 20"), stamp("HANDED OVER", 1180, 600, 80, at="hands the city")])),
 ]),
 ("vo", "ch1", "which takes us back", "supervising", [
   (None, F("sc", 513.0, y=.5)),
   ("later in spongekano", F("sc", 406.0, y=.3)),
   ("is to sacrifice", F("sc", 418.0, y=.3)),
   ("the town decides", F("sc", 466.0, y=.3)),
   ("hoists him up", F("sc", 486.0, y=.4)),
   ("and carries him", F("sc", 489.2, 491.0, y=.5)),
   ("edge of the crater", F("sc", 513.0, 516.0, y=.5)),
   ("the mayor is right", F("sc", 515.0, 517.65, y=.3)),
 ]),
 ("clip", "C10a"),
 ("vo", "ch1", "then spongebob runs", "squidwards place", [
   (None, F("sc", 520.9, 526.35, y=.4)),
 ]),
 ("clip", "C10b"),
 ("vo", "ch1", "thats the full extent", "i dont care", [
   (None, F("sc", 529.2, freeze=True, y=.3, z=(1.0, 1.08), desat=True,
            over=[card("THE FULL DELIBERATION", 960, 380, 84), stamp("“WORKS FOR ME”", 960, 600, 80, -6, at="full extent")])),
   ("the guy the police", B("honest", label("MOST HONEST MAN IN BIKINI BOTTOM"),
        pol("sc", 362.5, "Sponge-Cano! (Season 7, 2011)", 520, 190, 880, -2),
        stamp("FIGHT ME", 1450, 820, 90, -9, at="fight me"))),
 ]),
 # ---------------- CHAPTER 2 ----------------
 ("sec", "2. The Vote", None),
 ("vo", "ch2", None, "fine print", [
   (None, CH(2, "THE VOTE")),
   ("in spongebobs last stand", B("ls", pol("ls", 214.0, "SpongeBob's Last Stand (Season 7, 2010)", 560, 220, 800, -2, .3))),
   ("a superhighway", F("ls", 212.4, 216.0, y=.3)),
   ("and mr krabs", F("ls", 336.0, y=.3)),
   ("until spongebob shows", F("ls", 360.0, y=.3)),
   ("the road goes", F("ls", 374.0, y=.5)),
   ("does a", F("ls", 379.4, y=.5)),
   ("and ends at", F("ls", 381.8, y=.5)),
   ("then spongebob reads", F("ls", 384.55, 386.6, y=.3)),
 ]),
 ("clip", "C11"),
 ("vo", "ch2", "they march over", "too late", [
   (None, F("ls", 461.0, y=.4)),
   ("and plankton tells", F("ls", 464.0, y=.4)),
 ]),
 ("clip", "C12"),
 ("vo", "ch2", "and here it is", "calls the vote", [
   (None, F("ls", 476.0, 481.0, y=.3)),
   ("the purple mayor", B("hall", label("TOWN HALL MEETING"), pol("ls", 487.0, "SpongeBob's Last Stand (Season 7, 2010)", 560, 220, 800, -2, .3))),
 ]),
 ("clip", "C13"),
 ("vo", "ch2", "he never asks", "their reasoning", [
   (None, F("ls", 494.5, freeze=True, y=.3, z=(1.0, 1.08), desat=True,
            over=[card("“ALL THOSE AGAINST?”", 960, 380, 88), stamp("NEVER ASKED", 1150, 600, 80, at="never asks")])),
 ]),
 ("clip", "C13b"),
 ("vo", "ch2", "back in the present", "is plankton", [
   (None, F("ls", 470.5, y=.4)),
   ("and the one who", B("result", label("RESULT ANNOUNCED BY"), pol("ls", 508.0, "SpongeBob's Last Stand (Season 7, 2010)", 560, 220, 800, 2, .3))),
 ]),
 ("clip", "C14"),
 ("vo", "ch2", "i searched every transcript for votes", "and protest", [
   (None, B("search3", label("TRANSCRIPTS SEARCHED"), card("“VOTE”", 470, 330, 78, at="votes and voting"),
        stamp("1 TOWN VOTE", 780, 520, 72, at="only time"))),
   ("so spongebob and patrick", F("ls", 646.0, y=.4)),
   ("they put on headbands", F("ls", 658.0, y=.2)),
   ("get out a sitar", F("ls", 643.0, y=.5)),
   ("and protest", F("ls", 664.0, y=.4)),
 ]),
 ("clip", "C15"),
 ("vo", "ch2", "the whole town chants", "out of town", [
   (None, F("ls", 696.0, y=.4)),
 ]),
 ("clip", "C15b"),
 # ---------------- CHAPTER 3 ----------------
 ("sec", "3. The Law", None),
 ("vo", "ch3", None, "at the window", [
   (None, CH(3, "THE LAW")),
   ("in drivethru", B("dr", pol("dr", 465.0, "Drive Thru (Season 8, 2011)", 560, 220, 800, -2, .3))),
   ("has the whole town", F("dr", 455.0, y=.3)),
   ("shows up at the window", F("dr", 463.0, y=.3)),
 ]),
 ("vo", "ch3", "krabs takes care", "takes care of it", [
   (None, F("dr", 481.0, y=.3)),
 ]),
 ("clip", "C16"),
 ("vo", "ch3", "the officer takes", "keeping track", [
   (None, F("dr", 497.6, 506.0, y=.3)),
 ]),
 ("clip", "C16b"),
 ("vo", "ch3", "krabs fixes this", "own restaurant", [
   (None, F("dr", 516.4, y=.3)),
 ]),
 ("clip", "C16c"),
 ("vo", "ch3", "the cop got paid", "works out why", [
   (None, B("books", label("DRIVE THRU · THE BOOKS"),
        pol("dr", 497.0, "Paid in Krabby Patties", 140, 250, 760, -3, .3),
        pol("dr", 528.0, "Approved by the mayor", 1000, 290, 760, 3, .3, at="and the mayor signed"))),
   ("banned in bikini bottom", B("bn", pol("bn", 90.0, "Banned in Bikini Bottom (Season 5, 2007)", 560, 220, 800, -2, .3))),
   ("a group of old ladies", F("bn", 84.0, y=.3)),
   ("of fish against", F("bn", 125.0, y=.3)),
   ("wants krabby patties", F("bn", 133.0, y=.3)),
   ("krabs calls their leader", F("bn", 229.0, y=.3)),
   ("and threatens her", F("bn", 247.0, y=.3)),
   ("not long after", F("bn", 268.5, y=.4)),
   ("and krabs works out", F("bn", 278.0, 281.4, y=.3)),
 ]),
 ("clip", "C17"),
 ("vo", "ch3", "later when krabs", "revealing way possible", [
   (None, F("bn", 433.0, y=.3)),
   ("somebody tips off", B("tip", label("ANONYMOUS TIP"), pol("bn", 485.5, "Banned in Bikini Bottom (Season 5, 2007)", 560, 220, 800, -2, .5),
        stamp("CALLER: ?", 1350, 780, 80, -7, at="just keep note"))),
   ("then theres quarantined", B("kw", pol("kw", 24.0, "Kwarantined Krab (Season 12, 2022)", 560, 220, 800, 2, .5))),
   ("a health inspector", F("kw", 24.3, 27.3, y=.5)),
   ("and krabs panics", F("kw", 27.3, freeze=True, y=.5, z=(1.0, 1.06))),
 ]),
 ("clip", "C18"),
 ("vo", "ch3", "that means that", "need a bribe", [
   (None, F("kw", 31.0, freeze=True, y=.5, z=(1.0, 1.06), desat=True,
            over=[card("BRIBES: BILLED YEARLY", 960, 380, 88), stamp("SUBSCRIPTION", 1150, 600, 80, at="subscription")])),
   ("the word bribe", B("search4", label("TRANSCRIPTS SEARCHED"), card("“BRIBE”", 470, 330, 78, at="bribe shows up"),
        stamp("2 EPISODES", 760, 520, 72, at="exactly two"))),
   ("and in big top flop", B("bt", pol("bt", 14.0, "Big Top Flop (Season 13, 2023)", 560, 220, 800, -2, .5))),
   ("a ringmaster crab", F("bt", 19.5, y=.5)),
   ("parks a whole", F("bt", 12.5, y=.5)),
   ("when krabs objects", F("bt", 24.0, 27.3, y=.5)),
 ]),
 ("clip", "C19"),
 # ---------------- CTA ----------------
 ("sec", "CTA", None),
 ("vo", "cta", None, None, [
   (None, B("notice", notice([("NOTICE TO VIEWERS", None), ("Subscribing remains legal in every", "subscribing"),
                               ("kingdom under the sea.", "subscribing"), ("It is the only vote in this video", "and its about"),
                               ("that actually gets counted.", "and its about")]),
            stamp("SUBSCRIBED", 1180, 760, 96, -8, at="actually gets counted"))),
 ]),
 # ---------------- CHAPTER 4 ----------------
 ("sec", "4. The Crown", None),
 ("vo", "ch4", None, "one sentence", [
   (None, CH(4, "THE CROWN")),
   ("the sea does have", F("mv", 820.0, 826.0)),
   ("in the spongebob", B("movie", pol("mv", 901.0, "The SpongeBob SquarePants Movie (2004)", 560, 220, 800, -2))),
   ("king neptune explains", F("mv", 898.0, 910.6)),
 ]),
 ("clip", "C20"),
 ("vo", "ch4", "he runs things", "is his job", [
   (None, F("mv", 830.0)),
   ("hes sentencing", F("mv", 838.0)),
   ("and the man points", F("mv", 850.0, 855.2)),
 ]),
 ("clip", "C21"),
 ("vo", "ch4", "later he rides", "sentenced to death", [
   (None, F("mv", 1175.0)),
   ("takes one look", F("mv", 1185.0, 1191.5)),
 ]),
 ("clip", "C22"),
 ("vo", "ch4", "and when the crown", "keep that note in mind", [
   (None, F("mv", 1222.0)),
   ("i stole your crown", F("mv", 1236.3, freeze=True, z=(1.0, 1.25))),
   ("he freezes krabs", F("mv", 1526.0)),
   ("keep that note", B("note", label("EVIDENCE"), pol("mv", 1236.3, "Exhibit A: the note", 560, 220, 800, -2))),
 ]),
 ("clip", "C24"),
 ("vo", "ch4", "then theres the royal", "family tree", [
   (None, F("rd", 63.0, y=.3)),
   ("in rule of dumb", B("rd", pol("rd", 66.0, "Rule of Dumb (Season 4, 2007)", 560, 220, 800, 2, .3))),
   ("a man from the ministry", F("rd", 99.0, 107.25, y=.3)),
 ]),
 ("clip", "C25"),
 ("vo", "ch4", "patrick gets a crown", "read out the rules", [
   (None, F("rd", 90.0, y=.3)),
   ("and spongebob dressed", F("rd", 229.0, y=.3)),
   ("gets to read", F("rd", 247.0, 251.0, y=.3)),
 ]),
 ("clip", "C26"),
 ("vo", "ch4", "patrick takes that", "full tyrant", [
   (None, F("rd", 296.0, y=.3)),
   ("a mans comic", F("rd", 266.0, y=.3)),
   ("a diamond", F("rd", 302.0, y=.3)),
   ("lollipops", F("rd", 313.5, y=.3)),
   ("somebodys dentures", F("rd", 329.5, y=.4)),
   ("a baby", F("rd", 317.5, y=.3)),
   ("and a few seconds", F("rd", 321.0, y=.3)),
   ("when spongebob finally", F("rd", 527.0, y=.3)),
   ("patrick goes full", F("rd", 536.0, 545.15, y=.3)),
 ]),
 ("clip", "C27"),
 # ---------------- THE REAL BIKINI ----------------
 ("sec", "The Real Bikini", None),
 ("vo", "bik", None, None, [
   (None, B("bik1", label("THE REAL BIKINI"), card("BIKINI ATOLL", 960, 470, 120, at="bikini atoll"),
        card("MARSHALL ISLANDS", 960, 650, 72, at="marshall islands"))),
   ("and the real bikini", B("book", label("U.S. NAVY · OFFICIAL PICTORIAL RECORD · 1946", at="the us navys"),
        img("archival/book/juda_p17.jpg", 330, 150, 620, -2, (0.03, 0.08, 0.98, 0.93)),
        img("archival/book/caption_p16.jpg", 1000, 380, 840, 0.0, (0.505, 0.695, 0.975, 0.779), at="prints a photo", pin=True),
        circle((1500, 451, 1880, 509), at="some of his subjects"))),
   ("the navy had picked", F("ab", 368.0, y=.65)),
   ("according to that same", B("move", date("MARCH 7, 1946", at="march 7"),
        card("161 PEOPLE", 960, 400, 96, at="161"), card("NAVY LANDING SHIP → RONGERIK", 960, 580, 68, at="navy landing ship"),
        card("“MILITARY GOVERNMENT OFFICIALS”", 960, 760, 68, at="military government"))),
   ("this is the navys own", F("na", 482.0, y=.5)),
   ("shot on", F("na", 266.0, y=.5)),
   ("rongorik couldnt", F("na", 158.0, y=.5)),
   ("and by 1948", F("na", 302.0, y=.5)),
   ("the best known", B("mankind", label("THE BEST-KNOWN HISTORY OF THE BIKINI PEOPLE"), card("FOR THE GOOD OF MANKIND", 960, 520, 96, at="for the good"))),
   ("ok back under", F("mv", 820.0)),
 ]),
 # ---------------- CHAPTER 5 ----------------
 ("sec", "5. The Strings", None),
 ("vo", "ch5", None, "on the phone", [
   (None, CH(5, "THE STRINGS")),
   ("in his very first", B("pk", pol("pk", 366.0, "Plankton! (Season 1, 1999)", 560, 220, 800, -2, .3))),
   ("he climbs inside", F("pk", 343.0, y=.4)),
   ("unrolls a blueprint", F("pk", 357.0, y=.4)),
   ("plugs in a box", F("pk", 361.0, y=.4)),
   ("and steers spongebob", F("pk", 379.0, y=.3)),
   ("with a lever", F("pk", 391.0, y=.4)),
   ("over the years", B("strings", label("THE PAPERWORK"),
        pol("ls", 388.6, "Sponsored by Sheldon Plankton Enterprises", 60, 200, 600, -3, .3, at="the highway everyone"),
        pol("ls", 508.0, "“The ayes have it”", 680, 330, 600, 2, .3, at="and he announced"),
        pol("bn", 490.0, "The phone call", 1290, 200, 600, -2, .3, at="hes the one"))),
 ]),
 ("clip", "C28"),
 ("vo", "ch5", "in planktons old chum", "excuse fast", [
   (None, B("oc", pol("oc", 203.0, "Plankton's Old Chum (Season 12, 2019)", 560, 220, 800, -2))),
   ("spongebob catches him", F("oc", 182.0)),
   ("and plankton needs", F("oc", 203.0, 211.95)),
 ]),
 ("clip", "C29"),
 ("vo", "ch5", "spongebob starts celebrating", "makes it official", [
   (None, F("oc", 478.0)),
   ("the whole town joins", F("oc", 450.0)),
   ("and the mayor makes", F("oc", 515.0, 521.25)),
 ]),
 ("clip", "C29b"),
 ("vo", "ch5", "a holiday plankton", "credit for it", [
   (None, F("oc", 555.0)),
   ("is now on the calendar", F("oc", 561.0)),
   ("and he cant even", F("oc", 580.0, 584.15)),
 ]),
 ("clip", "C29c"),
 ("vo", "ch5", "and then theres that note", "works it out", [
   (None, B("note2", label("EVIDENCE"), pol("mv", 1236.3, "Exhibit A: the note", 560, 220, 800, -2),
        stamp("FORGED", 1250, 700, 96, -8, at="never stole"))),
   ("and squidward works", F("mv", 2327.5, 2337.2)),
 ]),
 ("clip", "C30"),
 ("vo", "ch5", "planktons answer", "bucket on his head", [
   (None, F("mv", 2361.0)),
   ("hes been giving away", F("mv", 2375.0)),
   ("by the end of the movie", F("mv", 4269.0)),
   ("has a bucket", F("mv", 4278.0, 4281.35)),
 ]),
 ("clip", "C31"),
 ("vo", "ch5", "the smallest guy", "some ribbons", [
   (None, B("score", label("MEANWHILE"),
        pol("mv", 4282.5, "The king of the sea", 140, 250, 760, -3),
        pol("dt", 73.4, "The mayor", 1000, 290, 760, 3, .35, at="the mayor meanwhile"))),
 ]),
 # ---------------- ENDING ----------------
 ("sec", "Ending", None),
 ("vo", "end", None, "family tree", [
   (None, B("answer", label("THE PAPERWORK"), card("PLANKTON?", 960, 420, 110, at="plankton"),
        stamp("OVERRULED", 1150, 640, 90, at="not according"))),
   ("lets go back", B("rd2", pol("rd", 66.0, "Rule of Dumb (Season 4, 2007)", 560, 220, 800, 2, .3))),
   ("the man from the royal", F("rd", 599.0, y=.3)),
   ("because he found", F("rd", 611.0, y=.3)),
 ]),
 ("clip", "C32"),
 ("vo", "end", "so by the only", None, [
   (None, F("rd", 640.3, freeze=True, y=.4, z=(1.0, 1.12))),
   ("and after a mayor", F("sc", 529.2, freeze=True, y=.3, z=(1.0, 1.08), desat=True,
        over=[card("“WORKS FOR ME”", 960, 420, 96, at="works for me")])),
   ("id vote for him", B("gary", label("THE RIGHTFUL KING"), pol("rd", 640.3, "Rule of Dumb (Season 4, 2007)", 560, 200, 820, -2, .4),
        stamp("VOTE GARY", 1500, 880, 96, -8, at="id vote"))),
 ]),
 ("clip", "C32b"),
]
