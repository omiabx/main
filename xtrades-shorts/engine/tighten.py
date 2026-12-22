# Shorten silences longer than MAX to KEEP seconds, with tiny fades at the cut.
import subprocess,numpy as np,soundfile as sf
SR=48000; MAX=.36; KEEP=.26
import sys
for n in map(int,sys.argv[1:] or range(1,11)):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'vo/v{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    h=480; r=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]); q=r<np.max(r)*10**(-38/20)
    out=[];pos=0;i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            d=(j-i)*h/SR
            if i==0: pos=max(0,j*h-int(.04*SR))
            elif j>=len(q): out.append(x[pos:i*h+int(.15*SR)]); pos=len(x)
            elif d>MAX:
                a=i*h+int(KEEP*.6*SR); b=j*h-int(KEEP*.4*SR); seg=x[pos:a].copy(); f=240; seg[-f:]*=np.linspace(1,0,f); x[b:b+f]*=np.linspace(0,1,f); out.append(seg); pos=b
            i=j
        else: i+=1
    out.append(x[pos:]); y=np.concatenate(out); sf.write(f'vo/t{n}.wav',y,SR); print(n,round(len(x)/SR,1),'->',round(len(y)/SR,1))
