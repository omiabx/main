import sys, subprocess, os
# frames.py video out.jpg cols t1 t2 ...  -> labelled contact sheet
v,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); ts=sys.argv[4:]
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; tmp=out+"_d"; os.makedirs(tmp,exist_ok=True)
for i,t in enumerate(ts):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",t,"-i",v,"-frames:v","1","-vf",f"scale=480:-2,drawtext=fontfile={F}:text='{t}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.7","%s/%03d.jpg"%(tmp,i)])
rows=(len(ts)+cols-1)//cols
subprocess.run(f'ffmpeg -v error -y -i {tmp}/%03d.jpg -vf "tile={cols}x{rows}:padding=4" -frames:v 1 {out}',shell=True)
subprocess.run(["rm","-rf",tmp])
