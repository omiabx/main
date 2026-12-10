# Audio for the style test: VO, original character audio, synthesized SFX. Mono VO centred, 48 kHz stereo.
import json, subprocess, math
S="/tmp/claude-0/s/673349582849/scratchpad"; B=f"{S}/build"
PC=f"{S}/clean/n01_pcB.mkv"
TV="https://archive.org/download/spongebob-first-100-disc-06/spongebob%20first%20100%20disc%2007.mp4"
FPS=30
e=json.load(open(f"{B}/edl.json"))["video"]
start={}; t=0
for s in e:
    start[s.get("name", s["kind"])]=t; t+=round(s["dur"]*FPS)/FPS
TOTAL=t
srch=start["search"]; vo4=srch+0.35
items=[]  # (path, args, at, gain_db)
def vo(n, at): items.append((f"{S}/vo/vo0{n}.mp3", [], at, 0.0))
def clip(src, tin, dur, at, g): items.append((src, ["-ss", str(tin), "-t", str(dur)], at, g))
def sfx(n, at, g): items.append((f"{S}/sfx/{n}.wav", [], at, g))
vo(1, 0.35); vo(2, start["s04a_cuffs"]+0.25); vo(3, start["s05a_guards"]+0.15); vo(4, vo4)
CLIPG=float(open(f"{B}/clipgain.txt").read()) if __import__("os").path.exists(f"{B}/clipgain.txt") else 0.0
clip(PC, 622.54, round(14.96*FPS)/FPS, start["s03_arrest"], 5.0)
clip(TV, 4131.83, round(3.17*FPS)/FPS, start["s06_tv"], 6.5)
sfx("shutter", 0.02, -12); sfx("whoosh", 5.15, -14); sfx("stamp", start["price"], -9)
sfx("stamp", start["s04a_cuffs"], -9); sfx("record_scratch", start["black"], -8)
head="SPONGEBOB WIKI  /  ALL TRANSCRIPTS"
for i in range(0, len(head), 3): sfx(f"type_{i%4}", vo4+0.1+i*(1.2/len(head)), -17)
for i in range(9): sfx(f"type_{i%4}", vo4+3.35+i*0.11, -14)
for i in range(0, 24, 3): sfx("pop", vo4+5.05+i*0.06, -18)
sfx("stamp", vo4+6.2, -9)
for x in (7.75, 10.27, 12.92): sfx("shutter", vo4+x, -14)
for yr in (2001,2002,2004,2007,2008,2009,2010,2015,2017,2018,2020,2023,2025):
    fx=(yr-1999)/26; inv=1-(1-fx)**(1/3); sfx("pop", vo4+14.45+3.2*inv, -19)
sfx("whoosh", vo4+21.75, -10)
cmd=["ffmpeg","-v","error","-y"]; fc=[]
for i,(p,a,at,g) in enumerate(items):
    cmd += a + ["-i", p]
    d=int(round(at*1000))
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={d}|{d}[a{i}]")
fc.append("".join(f"[a{i}]" for i in range(len(items))) + f"amix=inputs={len(items)}:normalize=0:dropout_transition=0,apad,atrim=0:{TOTAL:.3f}[m]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[m]", "-c:a", "pcm_s24le", f"{B}/mix_raw.wav"]
subprocess.run(cmd, check=True)
print("items", len(items), "total", round(TOTAL,3))
