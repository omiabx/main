#!/usr/bin/env python3
"""QC of the final MP4: transcribe it back, compare narration windows word by word with the VO recordings,
confirm every show clip carries dialogue, measure loudness, and write a frame contact sheet.
Usage: s4qc.py OUTDIR final.mp4"""
import sys, os, json, subprocess, re, difflib, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4render import load_vo, WORDS, norm
from PIL import Image, ImageDraw
out, mp4 = sys.argv[1], sys.argv[2]
tl = json.load(open(f"{out}/timeline.json"))
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
from faster_whisper import WhisperModel
m = WhisperModel("small.en", compute_type="int8")
segs, _ = m.transcribe(x, word_timestamps=True, beam_size=5, vad_filter=False)
fw = []
for s in segs:
    for w in s.words:
        n = norm(w.word)
        if n: fw.append(((w.start + w.end) / 2, n, w.word.strip()))
json.dump(fw, open(f"{out}/qc_words.json", "w"))
load_vo()
report = []; bad = 0
for p in tl["audio"]:
    a = p["out_in"]; b = a + (p["src_out"] - p["src_in"])
    got = [w for w in fw if a <= w[0] < b]
    if p["kind"] == "vo":
        exp = [w[2] for w in WORDS[p["key"]] if w[0] >= p["src_in"] - 0.05 and w[1] <= p["src_out"] + 0.05]
        sm = difflib.SequenceMatcher(a=exp, b=[g[1] for g in got], autojunk=False)
        diffs = [(op, " ".join(exp[i1:i2]), " ".join(g[1] for g in got[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        ratio = sm.ratio()
        flag = ratio < 0.93
        bad += flag
        report.append(f"{'!!' if flag else 'ok'} VO {p['key']:4s} {a:7.2f}-{b:7.2f} match {ratio:.3f} " + ("; ".join(f"{o}: [{e}] -> [{g}]" for o, e, g in diffs[:6]) if diffs else ""))
    else:
        txt = " ".join(g[2] for g in got)
        flag = len(got) == 0
        bad += flag
        report.append(f"{'!!' if flag else 'ok'} CLIP {p['key']:5s} {a:7.2f}-{b:7.2f} heard: {txt}")
r = subprocess.run(["ffmpeg", "-nostdin", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]; TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
report.append(f"LOUDNESS integrated {I} LUFS, true peak {TP} dBTP")
pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,bit_rate:format=duration,size",
                     "-of", "compact", mp4], capture_output=True, text=True).stdout
report.append(pr.strip())
open(f"{out}/qc_report.txt", "w").write("\n".join(report) + "\n")
print("\n".join(report)); print("FLAGGED", bad)
# frame sheet: 40 evenly spaced frames
dur = tl["end"]; ims = []
for k in range(40):
    t = 3 + k * (dur - 6) / 39
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=384:216",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = Image.frombuffer("RGB", (384, 216), raw, "raw", "RGB", 0, 1).copy()
    ImageDraw.Draw(im).text((4, 200), f"{int(t // 60)}:{t % 60:04.1f}", fill=(255, 255, 0)); ims.append(im)
sh = Image.new("RGB", (8 * 384, 5 * 216))
for i, im in enumerate(ims): sh.paste(im, ((i % 8) * 384, (i // 8) * 216))
sh.save(f"{out}/qc_frames.jpg", quality=82)
