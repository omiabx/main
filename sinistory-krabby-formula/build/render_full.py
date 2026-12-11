# Render the full video: segments in parallel -> concat -> audio mix -> loudness -> mux.
import os, sys, subprocess, json, time, re
import multiprocessing as mp
sys.path.insert(0, os.path.dirname(__file__))
import tl
from plan import T, COLD_END

def work(i):
    seg = T.segs[i]
    if tl.check(seg):
        return i, "cached"
    t = time.time()
    (tl.render_foot if seg["kind"] == "foot" else tl.render_gfx)(seg)
    ok = tl.check(seg)
    return i, f"{'ok' if ok else 'BAD'} {time.time()-t:.1f}s"

if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    print("segments", len(T.segs), "duration", round(T.t, 2), "cold open ends", round(COLD_END, 2), flush=True)
    for t0, title in T.chapters:
        print(f"  {int(t0//60)}:{int(t0%60):02d} {title}")
    if only == "dry":
        sys.exit()
    if only in ("all", "video"):
        # gfx (heavier in Python) first, footage interleaved
        order = sorted(range(len(T.segs)), key=lambda i: (T.segs[i]["kind"] != "gfx", -T.segs[i]["n"]))
        with mp.get_context("fork").Pool(4) as pool:
            for i, r in pool.imap_unordered(work, order):
                print(T.segs[i]["name"], r, flush=True)
        bad = [s["name"] for s in T.segs if not tl.check(s)]
        if bad:
            print("BAD SEGMENTS", bad); sys.exit(1)
        with open(f"{tl.SEG}/list.txt", "w") as f:
            for s in T.segs:
                f.write(f"file '{tl.SEG}/{s['name']}.mp4'\n")
        tl.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tl.SEG}/list.txt",
                "-c", "copy", f"{tl.B}/full_video.mp4"])
        print("video concat done", flush=True)
    if only in ("all", "audio"):
        tl.mix(T, f"{tl.B}/full_mix_raw.wav")
        json.dump({"aud": [(a[0], a[1], a[2], a[3], a[4], a[5]) for a in T.aud], "total": T.t,
                   "chapters": T.chapters}, open(f"{tl.B}/full_timeline.json", "w"), indent=0)
        print("mix done", flush=True)
