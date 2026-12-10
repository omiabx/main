import subprocess, re, sys
ROOT='/home/user/main/xtrades_shorts'
def meas(p):
    o=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1]); return I,P
for k in sys.argv[1:]:
    src=f'{ROOT}/build/{k}_mix.wav'; dst=f'{ROOT}/build/{k}_mix15.wav'
    g=-15.0-meas(src)[0]
    for _ in range(4):
        subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false','-ar','48000','-c:a','pcm_f32le',dst],check=True)
        I,P=meas(dst)
        if abs(I+15)<=0.1: break
        g+= -15-I
    print(k,f'gain {g:+.2f} dB -> I {I} LUFS, TP {P} dBFS')
