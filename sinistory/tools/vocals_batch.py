"""vocals_batch.py prepare|split
prepare: concatenate every clip window the edit uses (with 1.0 s context and 1.5 s silence between) -> audio_clean/batch_mix.wav + index
split:   cut the separated vocals file back into per-clip WAVs (exact edit span) -> audio_clean/<QID>.vocals.wav"""
import sys, json, re, subprocess, numpy as np, wave, glob, os
CR = "/home/user/main/sinistory/criminals/"; OUT = CR + "audio_clean/"; os.makedirs(OUT, exist_ok=True)
R = json.load(open(CR + "verify/results.json")); TRIM = json.load(open(CR + "verify/clip_trims.json"))
SEQ = json.load(open(CR + "edit/sequence.json")); SR = 44100; CTX = 1.0; GAP = 1.5; PRE, POST = 0.12, 0.30
def slug(t): return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")
def span(q):
    s0, e0 = (TRIM[q]["start"], TRIM[q]["end"]) if q in TRIM else (R[q]["ep_start"], R[q]["ep_end"])
    return s0 - PRE, e0 + POST
def rd(f):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels())
def wr(f, a):
    with wave.open(f, "wb") as w:
        w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
if sys.argv[1] == "prepare":
    qids = list(dict.fromkeys(x[2] for x in SEQ if x[0] == "clip")); parts, idx, pos = [], {}, 0
    for q in qids:
        s, e = span(q); cs = max(0, s - CTX); src = CR + "footage/episodes/" + slug(R[q]["ep"]) + ".mp4"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{cs:.3f}", "-t", f"{e + CTX - cs:.3f}", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2)
        idx[q] = {"start": pos + int((s - cs) * SR), "end": pos + int((e - cs) * SR), "dur": e - s}
        parts += [a, np.zeros((int(GAP * SR), 2), np.float32)]; pos += len(a) + int(GAP * SR)
    wr(OUT + "batch_mix.wav", np.concatenate(parts)); json.dump(idx, open(OUT + "batch_index.json", "w"), indent=1)
    print(len(qids), "clips,", round(pos / SR, 1), "s total")
else:
    idx = json.load(open(OUT + "batch_index.json"))
    whole = glob.glob(OUT + "batch_mix_(Vocals)*.wav")
    if whole: voc = rd(whole[0])
    else:   # batch was separated in parts (cut at clip gaps, see part_cuts.json): stitch them back in order
        cuts = json.load(open(OUT + "part_cuts.json")); pv = []
        for i in range(len(cuts) - 1):
            p = rd(glob.glob(OUT + f"part{i + 1}_(Vocals)*.wav")[0]); L = cuts[i + 1] - cuts[i]
            assert abs(len(p) - L) < 64, (i, len(p), L)
            pv.append(p[:L] if len(p) >= L else np.vstack([p, np.zeros((L - len(p), 2), np.float32)]))
        voc = np.concatenate(pv)
    mix = rd(OUT + "batch_mix.wav"); rep = {}
    db = lambda x: round(float(20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-9)), 1)
    for q, v in idx.items():
        a = voc[v["start"]:v["end"]]; m = mix[v["start"]:v["end"]]; wr(OUT + f"{q}.vocals.wav", a)
        rep[q] = {"original_db": db(m), "kept_db": db(a), "removed_db": db(m - a)}
    json.dump(rep, open(OUT + "report.json", "w"), indent=1); print("split", len(idx))
