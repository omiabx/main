# Stage 3 style test: the cold open, rendered at 1920x1080, 30 fps.
# Video: segments rendered to intermediates then concatenated.
# Audio: VO + original character audio + synthesized SFX, mixed and loudness-normalised.
import subprocess, json, os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import gfx

S = "/tmp/claude-0/s/673349582849/scratchpad"
B = f"{S}/build"; SEG = f"{B}/seg"; os.makedirs(SEG, exist_ok=True)
PC = f"{S}/clean/n01_pcB.mkv"           # Patty Caper, Next 100 disc 01 DVD image (no subtitles)
TV = "https://archive.org/download/spongebob-first-100-disc-06/spongebob%20first%20100%20disc%2007.mp4"  # First 100 disc 07 (IA derivative of the DVD image, no subtitles)
FPS = 30
W, H = 1920, 1080

def run(cmd):
    subprocess.run(cmd, check=True)

def enc_args(out, n=None):
    return (["-frames:v", str(n)] if n else []) + ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an", out]

# ---------- footage shots ----------
def shot(name, src, t_in, dur, y=180, deint=True, tag=None, tag_dur=None):
    """4:3 source -> fill 1920x1080 by scaling to 1920x1440 and cropping at vertical offset y (0..360)."""
    vf = []
    if deint:
        vf.append("bwdif=mode=0")
    vf += ["scale=1920:1440:flags=lanczos", f"crop=1920:1080:0:{y}", "setsar=1", f"fps={FPS}"]
    out = f"{SEG}/{name}.mp4"
    if tag:
        tp = f"{SEG}/{name}_tag.png"; gfx.tag(tag).save(tp)
        td = tag_dur or dur
        fc = f"[0:v]{','.join(vf)}[v];[v][1:v]overlay=0:0:enable='lt(t,{td})'[o]"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t_in), "-t", str(dur + 0.5), "-i", src, "-i", tp,
             "-filter_complex", fc, "-map", "[o]"] + enc_args(out, round(dur * FPS)))
    else:
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t_in), "-t", str(dur + 0.5), "-i", src,
             "-vf", ",".join(vf)] + enc_args(out, round(dur * FPS)))
    return out

# ---------- animated graphics (frames piped to ffmpeg) ----------
def pipe_frames(name, n, frame_fn):
    out = f"{SEG}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-"] + enc_args(out), stdin=subprocess.PIPE)
    for i in range(n):
        im = frame_fn(i / FPS)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    return out

def ease(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def polaroid_seg(dur):
    photo = Image.open(f"{B}/frames/pc_637.2.png")
    base = gfx.polaroid(photo, "Patty Caper (2008)")
    def f(t):
        # drop in over 0.25 s, then a slow push-in
        k = ease(t / 0.25)
        z = 1.0 + 0.035 * (t / dur)
        im = base.resize((int(W * z), int(H * z)), Image.BICUBIC)
        l, tp = (im.width - W) // 2, (im.height - H) // 2 - int((1 - k) * 60)
        tp = max(min(tp, im.height - H), 0) if k >= 1 else tp
        canvas = gfx.navy_bg().copy()
        canvas.paste(im.crop((l, max(tp, 0), l + W, max(tp, 0) + H)), (0, 0))
        if k < 1:
            canvas = Image.blend(gfx.navy_bg(), canvas, k)
        return canvas
    return pipe_frames("g_polaroid", round(dur * FPS), f)

def price_seg(dur):
    bg = gfx.navy_bg(9)
    card = gfx.paper_card(940, 500, 4)
    d = ImageDraw.Draw(card)
    d.text((60, 46), "SECRET INGREDIENT", font=gfx.font("SpecialElite-Regular.ttf", 66), fill=gfx.INK)
    d.line((60, 138, 880, 138), fill=gfx.RED, width=6)
    d.text((60, 160), "$1.99", font=gfx.font("Anton-Regular.ttf", 230), fill=gfx.RED)
    d.text((560, 380), "PER DELIVERY", font=gfx.font("SpecialElite-Regular.ttf", 44), fill=(90, 90, 90))
    def f(t):
        c = bg.convert("RGBA")
        s = 1.25 - 0.25 * ease(t / 0.14)  # stamp-down scale
        cc = card.resize((int(card.width * s), int(card.height * s)), Image.BICUBIC)
        gfx.paste_rot(c, cc, (W / 2, H / 2), -3)
        return c
    return pipe_frames("g_price", round(dur * FPS), f)

TITLES = ["The Great Patty Caper", "Plankton's Army", "Krabby Road", "Imitation Krabs", "Friend or Foe",
          "Goodbye, Krabby Patty?", "Call the Cops", "Shopping List", "Enemy In-Law", "F.U.N.",
          "Chum Bucket Supreme", "Bottle Burglars", "Plankton!", "The Other Patty", "Married to Money",
          "Single Cell Anniversary", "Growth Spout", "A Taste of Plankton", "Jailbreak!", "Plankton Paranoia",
          "Free with Every Meal", "Drive Thru", "The Krusty Bucket", "Patty Caper"]
STRIP = ["pc_66.5", "pc_84.5", "pc_92.0", "pc_111.0", "pc_134.5", "pc_650", "pc_662", "pc_672.5", "pc_683"]
YEARS = [2001, 2002, 2004, 2007, 2008, 2009, 2010, 2015, 2017, 2018, 2020, 2023, 2025]

def search_seg(vo_off, dur):
    """Timed to VO04 word times (+vo_off): search typed on 'formula', 150 pages, frame by frame,
    twenty-plus years, then a whoosh to the blurred scroll held in silence."""
    bg = gfx.navy_bg(11)
    tw_font = gfx.font("SpecialElite-Regular.ttf", 50)
    small = gfx.font("SpecialElite-Regular.ttf", 30)
    tab_font = gfx.font("SpecialElite-Regular.ttf", 29)
    strip_imgs = [Image.open(f"{B}/frames/{n}.png").convert("RGB").resize((560, 420), Image.LANCZOS) for n in STRIP]
    scroll_img = gfx.scroll_frame()
    tabs = []
    for i, title in enumerate(TITLES):
        tc = gfx.paper_card(420, 76, 20 + i)
        dd = ImageDraw.Draw(tc)
        dd.line((0, 3, 420, 3), fill=gfx.RED, width=6)
        dd.text((18, 22), title, font=tab_font, fill=gfx.INK)
        tabs.append(tc)
    T = lambda x: x + vo_off
    query = '"formula"'
    head = "SPONGEBOB WIKI  /  ALL TRANSCRIPTS"

    def search_card(t):
        card = gfx.paper_card(1160, 250, 2)
        d = ImageDraw.Draw(card)
        nh = int(len(head) * ease((t - T(0.1)) / 1.2))
        d.text((50, 34), head[:nh], font=small, fill=(110, 110, 110))
        d.rectangle((50, 110, 1110, 196), outline=gfx.INK, width=3)
        nq = max(0, min(len(query), int((t - T(3.35)) / 0.11) + 1)) if t >= T(3.35) else 0
        d.text((80, 122), "SEARCH:  " + query[:nq] + ("_" if int(t * 2) % 2 == 0 else ""), font=tw_font, fill=gfx.INK)
        return card

    def f(t):
        c = bg.convert("RGBA")
        if t < T(7.75):
            # search card, then results
            yc = 470 if t < T(5.0) else 470 - 310 * ease((t - T(5.0)) / 0.35)
            gfx.paste_rot(c, search_card(t), (W / 2, yc), 0, shadow=True)
            if t >= T(5.05):
                n_show = min(len(TITLES), int((t - T(5.05)) / 0.06) + 1)
                for i in range(n_show):
                    col, row = i % 4, i // 4
                    x = 165 + col * 455 + 210; y = 420 + row * 100
                    gfx.paste_rot(c, tabs[i], (x, y), ((i * 37) % 5 - 2) * 0.6, shadow=False)
                if t >= T(6.2):
                    s = 1.9 - 0.4 * ease((t - T(6.2)) / 0.12)
                    stamp = Image.new("RGBA", (560, 150), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(stamp)
                    sd.rounded_rectangle((6, 6, 554, 144), radius=16, outline=gfx.RED + (235,), width=10)
                    sd.text((48, 14), "150 PAGES", font=gfx.font("Anton-Regular.ttf", 104), fill=gfx.RED + (235,))
                    stamp = stamp.resize((int(560 * s), int(150 * s)), Image.BICUBIC)
                    gfx.paste_rot(c, stamp, (W / 2 + 330, 690), -8, shadow=False)
        elif t < T(14.45):
            # frame by frame: a strip of stills sliding left, one shutter per new frame
            x0 = 60 - (t - T(7.75)) * 230
            for i, im in enumerate(strip_imgs + strip_imgs):
                x = x0 + i * 610
                if -600 < x < W:
                    fr = Image.new("RGBA", (584, 444), (240, 238, 232, 255)); fr.paste(im, (12, 12))
                    gfx.paste_rot(c, fr, (x + 292, H / 2), 0)
            d = ImageDraw.Draw(c)
            for xx in range(0, W, 60):  # sprocket holes, film-strip feel
                d.rounded_rectangle((xx + 15, H / 2 - 285, xx + 45, H / 2 - 260), radius=4, fill=(230, 230, 230, 70))
                d.rounded_rectangle((xx + 15, H / 2 + 260, xx + 45, H / 2 + 285), radius=4, fill=(230, 230, 230, 70))
        elif t < T(21.75):
            # twenty-plus years: a timeline drawn left to right, dots pop on evidence years
            d = ImageDraw.Draw(c)
            p = ease((t - T(14.45)) / 3.2)
            x_a, x_b, y = 200, 1720, 560
            d.line((x_a, y, x_a + (x_b - x_a) * p, y), fill=(238, 234, 224, 255), width=12)
            fy = gfx.font("Anton-Regular.ttf", 120)
            d.text((x_a - 40, y + 60), "1999", font=fy, fill=(238, 234, 224, 255))
            if p > 0.98:
                d.text((x_b - 230, y + 60), "2025", font=fy, fill=(238, 234, 224, 255))
            for yr in YEARS:
                fx = (yr - 1999) / 26
                if fx <= p:
                    k = ease((t - T(14.45) - 3.2 * fx) / 0.15)
                    r = 26 * (0.6 + 0.4 * k)
                    xx = x_a + (x_b - x_a) * fx
                    d.ellipse((xx - r, y - r, xx + r, y + r), fill=gfx.RED + (255,))
        else:
            # whoosh in the blurred scroll, then hold with no voice
            k = ease((t - T(21.75)) / 0.35)
            si = scroll_img.convert("RGBA")
            dx = int((1 - k) * W * 0.6)
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
            if dx:
                c = Image.blend(bg.convert("RGBA"), si, k)
                c = c.transform(c.size, Image.AFFINE, (1, 0, -dx, 0, 1, 0), fillcolor=gfx.NAVY)
                c = c.convert("RGBA")
            else:
                c = si
        return c
    return pipe_frames("g_search", round(dur * FPS), f)

def black_seg(dur):
    out = f"{SEG}/black.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}", "-t", str(dur + 1)] + enc_args(out, round(dur * FPS)))
    return out

if __name__ == "__main__":
    plan = json.load(open(f"{B}/edl.json"))
    files = []
    for seg in plan["video"]:
        k = seg["kind"]
        if k == "shot":
            files.append(shot(seg["name"], PC if seg["src"] == "PC" else TV, seg["in"], seg["dur"], seg.get("y", 180),
                              deint=(seg["src"] == "PC"), tag=seg.get("tag"), tag_dur=seg.get("tag_dur")))
        elif k == "polaroid":
            files.append(polaroid_seg(seg["dur"]))
        elif k == "price":
            files.append(price_seg(seg["dur"]))
        elif k == "search":
            files.append(search_seg(seg["vo_off"], seg["dur"]))
        elif k == "black":
            files.append(black_seg(seg["dur"]))
        print("ok", seg.get("name", k), flush=True)
    with open(f"{SEG}/list.txt", "w") as fl:
        for p in files:
            fl.write(f"file '{p}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/list.txt", "-c", "copy", f"{B}/video_only.mp4"])
    print("video done")
