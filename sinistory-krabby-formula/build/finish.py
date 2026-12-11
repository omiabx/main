# Loudness to -14 LUFS integrated, true peak <= -1 dBTP, then the final H.264 1080p30 + AAC master.
import subprocess, re, sys
B = "/tmp/claude-0/s/673349582849/scratchpad/build"
RAW = f"{B}/full_mix_raw.wav"; MIX = f"{B}/full_mix_final.wav"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{B}/final.mp4"


def meas(path, extra=()):
    out = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *extra, "-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", out)[-1])
    return I, tp


def render(gain):
    af = f"volume={gain:.3f}dB,aresample=192000,alimiter=limit=0.83:attack=2:release=60:level=false,aresample=48000"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", RAW, "-af", af, "-c:a", "pcm_s24le", MIX], check=True)
    return meas(MIX)


I0, tp0 = meas(RAW)
print("raw", I0, tp0)
g = -14.0 - I0
for it in range(4):
    I, tp = render(g)
    print(f"gain {g:+.2f} -> I {I} TP {tp}")
    if abs(I + 14.0) <= 0.1 and tp <= -1.0:
        break
    g += -14.0 - I
assert tp <= -1.0, tp

subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{B}/full_video.mp4", "-i", MIX, "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-tune", "animation", "-profile:v", "high", "-level", "4.1",
                "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", OUT], check=True)
I, tp = meas(OUT)
print("FINAL", OUT, "I", I, "TP", tp)
