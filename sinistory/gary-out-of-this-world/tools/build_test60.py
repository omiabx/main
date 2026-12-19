"""Stage 3: 60-second style test of the cold open.

Renders renders/test60.mp4 (1920x1080, 30 fps, H.264, AAC, -14 LUFS).
Every shot is drawn frame by frame in PIL and piped to one ffmpeg encoder,
so zooms are sub-pixel smooth and graphics match the channel's look
(navy/parchment textures, polaroids, index cards, red stamps, episode bug).
Audio: ElevenLabs VO + the original episode line + synthesized SFX only.
"""
import os, sys, wave
if len(sys.argv) > 1 and not sys.argv[1].startswith('--'):
    os.environ['SIN_EP'] = sys.argv[1]
import numpy as np
from sinlib import *

# ---------------------------------------------------------------- timeline
# Every cut is anchored to a word in the VO take (ElevenLabs word timestamps),
# so a new take only needs a new words file. The VO is cut in three pieces:
# the episode clip goes in after "Then he says this." (+3.6 s) and a 0.4 s gap
# is opened after "shoes." for the record scratch (+4.0 s total).
VO_FILE = os.path.join(G, 'media', 'vo', 'test60_vo_v4.mp3')
WORDS = json.load(open(os.path.join(G, 'media', 'vo', 'test60_vo_v4_words.json')))

def _find(word, n):
    hits = [i for i, w in enumerate(WORDS) if w[0].strip('.,?!') == word]
    return hits[n - 1]

def ws(word, n=1): return WORDS[_find(word, n)][1]          # word start (VO time)
def we(word, n=1): return WORDS[_find(word, n)][2]          # word end (VO time)

CLIP_DUR, GAP = 3.6, 0.4
CUT1 = (we('this') + ws('Poriferan')) / 2
CUT2 = (we('shoes') + ws('And')) / 2
VO_CUTS = [(0.0, CUT1, 0.0), (CUT1, CUT2, CLIP_DUR), (CUT2, 999.0, CLIP_DUR + GAP)]
CLIP = ('s1d2.mp4', 8226.3, CLIP_DUR, CUT1)        # src, start, dur, out time

def T(word, n=1, d=0.0):
    """Output time of a word start, after the clip and gap are inserted."""
    t = ws(word, n)
    for a, b, off in VO_CUTS:
        if a <= t < b: return round(t + off + d, 3)

TOTAL = round(we('Gary', 6) + CLIP_DUR + GAP + 1.8, 2)

# ---------------------------------------------------------------- shot list
C1, G0 = CUT1, CUT2 + CLIP_DUR                    # clip in, scratch gap start (output)
BOUNDS = [0.0, T("He's"), T('But'), T('SpongeBob', 2, -0.03), T('and', 1, -0.01), T('reading', 1, -0.04),
          C1, C1 + CLIP_DUR, T('So', 1, -0.02), T('and', 2, -0.01), T('forgets', 1, -0.03),
          G0, T('In', 1), T('is', 4, -0.05), T('So', 2, -0.03), T('Part', 1, -0.02), T('Because', 1, -0.01), TOTAL]
SH = "YOUR SHOE'S UNTIED · 2001"
MAKERS = [
    lambda d: video_shot('s1d2.mp4', 8056.0, d, 'SLEEPY TIME · 2000', y=100),
    lambda d: video_shot("s2d1.mp4", 666.0, d, SH, y=60),
    lambda d: polaroid_shot('s1d2.mp4', 8150.0, 'Sleepy Time, 2000', d),
    lambda d: video_shot('s1d2.mp4', 8155.0, d, 'SLEEPY TIME · 2000', y=80),
    lambda d: video_shot('s1d2.mp4', 8180.0, d, 'SLEEPY TIME · 2000', y=40),
    lambda d: video_shot('s1d2.mp4', 8195.0, d, 'SLEEPY TIME · 2000', y=50, z=(1.0, 1.08)),
    lambda d: video_shot('s1d2.mp4', 8226.3, d, 'SLEEPY TIME · 2000', y=60, z=(1.0, 1.02)),
    lambda d: dictionary_shot(d, t_under=T('sponge') - BOUNDS[7]),
    lambda d: video_shot('s1d2.mp4', 8210.0, d, 'SLEEPY TIME · 2000', y=20),
    lambda d: video_shot("s2d1.mp4", 680.0, d, SH, y=120),
    lambda d: video_shot("s2d1.mp4", 683.0, d, SH, y=70, z=(1.0, 1.06)),
    lambda d: video_shot('s9d4.mp4', 4586.0, d, 'PINEAPPLE INVASION · 2016', z=(1.0, 1.10), anchor=(0.6, 0.5)),
    lambda d: record_wide_shot(d, t_stamp=T('government') - BOUNDS[12]),
    lambda d: record_close_shot(d, t_hl1=T("Gary's", 2) - BOUNDS[13], t_hl2=T('ancient') - BOUNDS[13]),
    lambda d: video_shot('s9d4.mp4', 4463.3, d, 'PINEAPPLE INVASION · 2016', z=(1.0, 1.06), anchor=(0.7, 0.6)),
    lambda d: chapter_shot(d, 'PART 1', ['WHO ACTUALLY RUNS', 'THE PINEAPPLE?']),
    lambda d: with_circle(video_shot('s9d4.mp4', 4318.3, d, 'PINEAPPLE INVASION · 2016', z=(1.0, 1.08), anchor=(0.45, 0.5), freeze=True),
                          T('Gary', 6) - BOUNDS[16], (830, 330, 1170, 720)),
]
SHOTS = [(BOUNDS[i], BOUNDS[i + 1], m) for i, m in enumerate(MAKERS)]

# ---------------------------------------------------------------- SFX (synthesized originals)
SFX = [  # (out time, sound, peak)
    (BOUNDS[2], norm(sfx_shutter(), 0.45)),
    (T('Poriferan', 1, 0.05), norm(sfx_typewriter(1.2), 0.30)),
    (T('sponge'), norm(sfx_pop(), 0.30)),
    (G0 - 0.02, norm(sfx_scratch(), 0.42)),
    (BOUNDS[12] - 0.02, norm(sfx_whoosh(), 0.30)),
    (T('government'), norm(sfx_stamp(), 0.65)),
    (T("Gary's", 2), norm(sfx_pop(), 0.25)),
    (T('ancient'), norm(sfx_pop(), 0.25)),
    (BOUNDS[15] - 0.02, norm(sfx_whoosh(0.5), 0.30)),
    (T('Gary', 6), norm(sfx_pop(), 0.25)),
]

# ---------------------------------------------------------------- audio
# ---------------------------------------------------------------- audio
def build_audio(path):
    mix = np.zeros(int((TOTAL + 0.5) * SR))
    def add(t, y):
        s = int(t * SR); e = min(len(mix), s + len(y)); mix[s:e] += y[:e - s]
    vo = decode(VO_FILE)
    vo = vo / np.abs(vo).max() * 0.8
    for a, b, off in VO_CUTS:
        seg = vo[int(a * SR):int(min(b, len(vo) / SR) * SR)]
        add(a + off, fade(seg, 8))
    name, st, du, at = CLIP
    clip = decode(os.path.join(EP, name), st, du)
    clip = clip / (np.sqrt(np.mean(clip ** 2)) + 1e-9) * np.sqrt(np.mean(vo[vo != 0] ** 2)) * 0.95
    add(at, fade(clip, 40))
    for t, y in SFX: add(t, y)
    mix = mix[:int(TOTAL * SR)]
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    vpath = os.path.join(OUT, '_test60_video.mp4'); apath = os.path.join(OUT, '_test60_mix.wav')
    if '--master-only' in sys.argv:
        build_audio(apath); master(vpath, apath, os.path.join(OUT, 'test60.mp4')); return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', vpath], stdin=subprocess.PIPE)
    done = 0
    for a, b, mk in SHOTS:
        n_target = int(round(b * FPS)) - done
        n, f = mk(b - a)
        for k in range(n_target):
            enc.stdin.write(f(min(k, n - 1)).convert('RGB').tobytes())
        done += n_target
        print(f'shot {a:5.2f}-{b:5.2f} ok', flush=True)
    enc.stdin.close(); enc.wait()
    build_audio(apath)
    final = os.path.join(OUT, 'test60.mp4')
    master(vpath, apath, final)
    print('wrote', final)

if __name__ == '__main__':
    main()
