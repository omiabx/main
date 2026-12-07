import subprocess,numpy as np,sys
from faster_whisper import WhisperModel
U='/root/.claude/uploads/a0dd6a42-bedd-5892-99a8-469b031b8297/'
import glob
files={f.split('/')[-1][:8]:f for f in glob.glob(U+'*.mp3')}
def load(p,t0,t1):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-to",str(t1),"-i",p,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
clips=[('ca4d7cc0',52.0,56.5,'WOLF loan line'),('ca4d7cc0',45.5,48.6,'WOLF bias'),('67205124',34.8,37.0,'SPY fund line'),('67205124',51.3,54.5,'SPY bias'),
       ('44401cca',48.0,51.5,'SITM bias'),('0bc70c37',49.6,52.8,'TSLA bias'),('cad80435',55.3,58.6,'AVGO bias'),('44401cca',0,2.5,'SiTime hook')]+[(k,None,None,'CTA') for k in files]
for name in ('small.en','large-v3'):
    m=WhisperModel(name,device='cpu',compute_type='int8')
    print('=== model',name)
    for k,t0,t1,lab in clips:
        if lab=='CTA':
            d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',files[k]],capture_output=True,text=True).stdout); t0,t1=d-3.4,d
        a=load(files[k],t0,t1)
        s,_=m.transcribe(a,beam_size=5,language='en',condition_on_previous_text=False)
        print(f'{lab:<14}{k}: '+' '.join(x.text.strip() for x in s))
