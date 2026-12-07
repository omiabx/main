import sys,json,os
from faster_whisper import WhisperModel
m=WhisperModel(os.environ.get('WM','medium.en'),device='cpu',compute_type='int8')
for f in sys.argv[2:]:
    import subprocess,numpy as np
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,info=m.transcribe(a,word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
    words=[]
    for s in segs:
        for w in s.words: words.append({'w':w.word.strip(),'s':round(w.start,3),'e':round(w.end,3),'p':round(w.probability,3)})
    out=os.path.join(sys.argv[1],os.path.basename(f)[:8]+'.json')
    json.dump(words,open(out,'w'),indent=0)
    print('##',os.path.basename(f)[:8]); print(' '.join(x['w'] for x in words)); sys.stdout.flush()
