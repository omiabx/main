# Timeline machinery for the full render: frame-exact segments, footage/gfx rendering, audio events.
import os, sys, subprocess, math, re, json, functools
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import gfx, gfx2

S = "/tmp/claude-0/s/673349582849/scratchpad"
B = f"{S}/build"
SEG = f"{B}/seg2"; os.makedirs(SEG, exist_ok=True)
FPS = 30
W, H = 1920, 1080
E = f"{S}/clean/ep"

SRC = {  # key: (path, geometry, episode tag)
    "imit": (f"{E}/imitation.mkv", "43", "Imitation Krabs · 2001"),
    "kra": (f"{E}/kroad_a.mkv", "43", "Krabby Road · 2008"),
    "krb": (f"{E}/kroad_b.mkv", "43", "Krabby Road · 2008"),
    "army": (f"{E}/army.mkv", "43", "Plankton's Army · 2004"),
    "gkp": (f"{E}/gkp.mkv", "169", "Goodbye, Krabby Patty? · 2017"),
    "gpc": (f"{E}/gpc.mkv", "43", "The Great Patty Caper · 2010"),
    "par": (f"{S}/clean/tp/parade.mkv", "169", "SpongeBob on Parade · 2023"),
    "shopa": (f"{E}/shop_a.mkv", "169", "Shopping List · 2018"),
    "shopb": (f"{E}/shop_b.mkv", "169", "Shopping List · 2018"),
    "tpa": (f"{S}/clean/tp/tp_a.mkv", "169", "A Taste of Plankton · 2025"),
    "tpb": (f"{S}/clean/tp/tp_b.mkv", "169", "A Taste of Plankton · 2025"),
    "growth": (f"{E}/growth.mkv", "43", "Growth Spout · 2009"),
    "soow": (f"{S}/clean/soow/soow_love.mkv", "169", "The SpongeBob Movie: Sponge Out of Water · 2015"),
    "sotr": (f"{S}/clean/sotr/ch23.mp4", "169", "The SpongeBob Movie: Sponge on the Run · 2020"),
    "cops": (f"{E}/cops.mkv", "169", "Call the Cops · 2018"),
    "fof": (f"{E}/fof.mkv", "43", "Friend or Foe · 2007"),
    "fofc": (f"{E}/fof_card.mkv", "43", "Friend or Foe · 2007"),
    "sc": (f"{E}/singlecell.mkv", "43", "Single Cell Anniversary · 2009"),
    "pc": (f"{S}/clean/n01_pcB.mkv", "43i", "Patty Caper · 2008"),
    "tv": ("https://archive.org/download/spongebob-first-100-disc-06/spongebob%20first%20100%20disc%2007.mp4", "43",
           "Krusty Krab Training Video · 2002"),
}


def geom_vf(key, y=180):
    g = SRC[key][1]
    if g == "169":
        v = ["scale=1920:1080:flags=lanczos"]
    else:
        v = (["bwdif=mode=0"] if g == "43i" else []) + ["scale=1920:1440:flags=lanczos", f"crop=1920:1080:0:{int(y)}"]
    return v + ["setsar=1"]


def run(cmd):
    subprocess.run(cmd, check=True)


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-video_track_timescale", "15360", "-an"]


@functools.lru_cache(maxsize=None)
def grab(key, t, y=180):
    """One frame of a source at time t, as a 1920x1080 PIL image (same framing as the footage)."""
    p = f"{SEG}/grab_{key}_{t:.3f}_{y}.png"
    if not os.path.exists(p):
        vf = ",".join(geom_vf(key, y))
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", SRC[key][0], "-frames:v", "1", "-vf", vf, p])
    return Image.open(p).convert("RGB")


def lufs(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner"] + (["-ss", str(ss)] if ss is not None else []) + \
          (["-t", str(dur)] if dur is not None else []) + ["-i", path, "-map", "0:a:0", "-af", "ebur128", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    return float(m[-1]) if m else -30.0


class Timeline:
    def __init__(self):
        self.segs = []      # dicts with kind, n (frames), t0
        self.aud = []       # (path, ss, dur, at, gain_db, kind)
        self.frames = 0
        self.chapters = []  # (time, title)

    @property
    def t(self):
        return self.frames / FPS

    def _add(self, seg, n):
        n = max(1, int(n))
        seg["n"] = n; seg["t0"] = self.t
        seg["name"] = f"{len(self.segs):03d}_{seg['kind']}"
        if seg["kind"] == "foot":
            import hashlib
            h = hashlib.md5(repr((seg["key"], seg["in"], seg["y"], seg["speed"], seg["tag"], seg["cap"], seg["cap_at"])).encode()).hexdigest()[:6]
            seg["name"] += "_" + h
        self.segs.append(seg); self.frames += n
        for (dt, name, g) in seg.get("sfx", []):
            self.sfx(name, seg["t0"] + dt, g)
        return seg["t0"]

    def add(self, seg, dur):
        return self._add(seg, round(dur * FPS))

    def sfx(self, name, at, g=-12.0):
        self.aud.append((f"{S}/sfx/{name}.wav", None, None, at, g, "sfx"))

    # ---- visual segment constructors (no timing) ----
    @staticmethod
    def foot(key, tin, y=180, tag=False, cap=None, cap_at=0.0, speed=1.0, sfx=(), tag_dur=4.0):
        return {"kind": "foot", "key": key, "in": tin, "y": y, "tag": SRC[key][2] if tag is True else (tag or None),
                "cap": cap, "cap_at": cap_at, "speed": speed, "sfx": list(sfx), "tag_dur": tag_dur}

    @staticmethod
    def g(fn, sfx=()):
        return {"kind": "gfx", "fn": fn, "sfx": list(sfx)}

    # ---- blocks ----
    def vo(self, n, visuals, lead=0.2, tail=0.45):
        """visuals: list of (seg, until) where until is VO-relative seconds (None = end of block)."""
        p = f"{S}/vo/vo{n:02d}.mp3"
        L = VOLEN[n]
        t0f = self.frames
        start = self.t
        self.aud.append((p, None, None, start + lead, 0.0, "vo"))
        end_f = t0f + round((lead + L + tail) * FPS)
        for seg, until in visuals:
            if until is None:
                tgt = end_f
            else:
                tgt = t0f + round((lead + until) * FPS)
            if tgt - self.frames <= 0:
                raise ValueError(f"vo{n}: visual ending at {until} is not after the previous one")
            self._add(seg, tgt - self.frames)
        if self.frames < end_f:
            raise ValueError(f"vo{n}: visuals end early")
        return start + lead

    def clip(self, key, tin, tout, tag=True, y=180, cap=None, cap_at=0.0, gain=None):
        seg = self.foot(key, tin, y=y, tag=tag, cap=cap, cap_at=cap_at)
        t0 = self.add(seg, tout - tin)
        d = seg["n"] / FPS
        if gain is None:
            gain = clip_gain(key, tin, d)
        self.aud.append((SRC[key][0], tin, d, t0, gain, "clip"))
        return t0

    def gfxseg(self, fn, dur, sfx=()):
        return self.add(self.g(fn, sfx), dur)

    def chapter(self, word, title, dur=2.3):
        self.chapters.append((self.t, title))
        self.gfxseg(gfx2.chapter(word, title, dur), dur, sfx=[(0.02, "whoosh", -13), (0.34, "stamp", -15)])


VOLEN = {}
def load_volen():
    for n in range(1, 38):
        p = f"{S}/vo/vo{n:02d}.mp3"
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                 capture_output=True, text=True).stdout)
        VOLEN[n] = d
load_volen()

VO_LUFS = None
GAIN_CACHE = f"{B}/clipgain2.json"
_gc = json.load(open(GAIN_CACHE)) if os.path.exists(GAIN_CACHE) else {}

def clip_gain(key, tin, d):
    """Match each quote clip to the narration loudness (characters sit ~1 dB under the VO)."""
    global VO_LUFS
    if VO_LUFS is None:
        VO_LUFS = float(np.mean([lufs(f"{S}/vo/vo{n:02d}.mp3") for n in (5, 12, 19, 24, 30, 33)]))
    k = f"{key}@{tin:.2f}+{d:.2f}"
    if k not in _gc:
        _gc[k] = lufs(SRC[key][0], tin, d)
        json.dump(_gc, open(GAIN_CACHE, "w"), indent=1)
    return float(np.clip(VO_LUFS - 1.0 - _gc[k], -12, 18))


# ---------------------------------------------------------------- rendering
def render_foot(seg):
    key = seg["key"]; n = seg["n"]; out = f"{SEG}/{seg['name']}.mp4"
    src = SRC[key][0]
    sp = seg["speed"]
    vf = geom_vf(key, seg["y"])
    if sp != 1.0:
        vf.append(f"setpts={1/sp:.6f}*PTS")
    vf.append(f"fps={FPS}")
    inputs = ["-ss", f"{seg['in']:.3f}", "-t", f"{n / FPS * sp + 1.0:.3f}", "-i", src]
    ov = []
    if seg["tag"]:
        tp = f"{SEG}/{seg['name']}_tag.png"; gfx.tag(seg["tag"]).save(tp); ov.append((tp, 0, seg["tag_dur"]))
    if seg["cap"]:
        cp = f"{SEG}/{seg['name']}_cap.png"; gfx2.caption_layer(seg["cap"]).save(cp); ov.append((cp, seg["cap_at"], 999))
    fc = f"[0:v]{','.join(vf)}[v0]"
    for i, (p, a, b) in enumerate(ov):
        inputs += ["-i", p]
        fc += f";[v{i}][{i + 1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{i + 1}]"
    run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", f"[v{len(ov)}]",
         "-frames:v", str(n)] + ENC + [out])
    return out


def render_gfx(seg):
    out = f"{SEG}/{seg['name']}.mp4"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-"] + ENC + [out], stdin=subprocess.PIPE)
    fn = seg["fn"]
    for i in range(seg["n"]):
        im = fn(i / FPS)
        if im.size != (W, H):
            im = im.resize((W, H))
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError(out)
    return out


def check(seg):
    out = f"{SEG}/{seg['name']}.mp4"
    if not os.path.exists(out):
        return False
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    return r == str(seg["n"])


# ---------------------------------------------------------------- audio mix (numpy)
SR = 48000

def decode(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + ["-i", path] + \
          (["-t", f"{dur:.3f}"] if dur is not None else []) + ["-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def mix(tl, out):
    total = tl.frames / FPS
    buf = np.zeros((int(total * SR) + SR, 2), dtype=np.float32)
    for (p, ss, d, at, g, kind) in tl.aud:
        x = decode(p, ss, d)
        if kind == "clip":  # 15 ms fades so cuts don't click
            f = min(len(x) // 2, int(0.015 * SR))
            if f > 0:
                ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
                x = x.copy(); x[:f] *= ramp; x[-f:] *= ramp[::-1]
        i = int(round(at * SR))
        j = min(len(buf), i + len(x))
        buf[i:j] += x[: j - i] * (10 ** (g / 20))
    buf = buf[: int(round(total * SR))]
    raw = f"{out}.f32"
    buf.tofile(raw)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
         "-c:a", "pcm_s24le", out])
    os.remove(raw)
    return total
