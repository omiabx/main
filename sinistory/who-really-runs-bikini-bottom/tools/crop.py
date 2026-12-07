import subprocess,sys
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
S=[("doing_time",70,.12,.28,.40,.62,"Doing Time  S3 2002  1:10"),
("snail_race",330,.06,.12,.45,.80,"Great Snail Race  S3 2003  5:30"),
("whatever_pair",990,.04,0,.52,.85,"What Ever Happened  S5 2008  16:30 (New Kelp City)"),
("drive_thru",529,.12,0,.75,1,"Drive Thru  S8 2011  8:49"),
("safe_deposit_pair",78,.2,0,.6,1,"Safe Deposit Krabs  S9 2013  1:18"),
("last_stand",487,.1,0,.8,1,"SpongeBob's Last Stand  S7 2010  8:07"),
("sponge_cano",518.3,0,.12,.56,.88,"Sponge-Cano!  S7 2011  8:38"),
("old_chum_pair",524,.27,.15,.36,.85,"Plankton's Old Chum  S12 2019  8:44")]
for i,(f,t,x,y,w,h,lab) in enumerate(S):
    open(f'verify/crops/{i}.txt','w').write(lab.replace("'","\u2019"))
    vf=(f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=-2:420,pad=460:470:(ow-iw)/2:0:color=white,"
        f"drawtext=fontfile={F}:textfile=verify/crops/{i}.txt:fontsize=13:x=(w-tw)/2:y=440:fontcolor=black")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",f"footage/{f}.mp4","-frames:v","1","-vf",vf,f"verify/crops/{i}.png"],check=True)
