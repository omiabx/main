"""Writes the .srt from the edit's own timeline: exact narration words, plus the characters' lines. usage: captions.py OUT.srt"""
import sys,json,re
from engine import *
FIX=[('Crabby Road','Krabby Road'),('Quarantined Krab','Kwarantined Krab'),('Crusty Sponge','Krusty Sponge'),('One Course Meal','One Coarse Meal'),('the worst criminal','the worse criminal'),('chum bucket','Chum Bucket'),('if Krabs even','if crabs even'),('the episode, ','the episode '),('chewed up Krabby','chewed-up Krabby'),('lawnmower','lawn mower'),('He said, failed.','He said "failed."'),('the word, open.','the word "open."'),('really wanna lock','really want to lock'),('make you wonder, if','make you wonder. If'),('but there\'s still','But there\'s still'),('In -Law','In-Law')]
NUM=dict(zip('2 3 4 5 6 7 8 9 10'.split(),'two three four five six seven eight nine ten'.split()))
# (start,end,speaker,line), seconds from the start of each inserted clip, in the order the clips play
DIA=[[(0,2.2,'Officer',"Why, what'd he do, rob a bank?"),(2.2,5.5,'Guard','Worse! He tried to steal the Krabby Patty formula.')],
[(1.4,3.1,'Mr. Krabs','Stop that thief!'),(3.5,7.2,'Plankton',"Don't worry, Krabs, I'm just taking out the trash for you.")],
[(.1,2.4,'Mr. Krabs',"There ain't nothing worse than a thief!"),(2.5,4.4,None,'Thieves need to be locked up forever!')],
[(0,3.0,'Customer','You mean you kidnapped us just to sell us your fast food?'),(3.0,5.9,'Plankton',"Come on, it's a standard marketing technique.")],
[(0,1.7,'Plankton',"You'll never hold me!"),(1.76,4.9,None,'These primitive shackles are no match for my genius!')],
[(0,1.8,'Officer',"I think you'll be safer in prison.")],
[(0,4.2,'Mr. Krabs',"The door is voice activated, and it will only open if I say open!")],
[(0,2.3,'Plankton',"It's time for a jailbreak!"),(2.4,4.8,None,'[inmates cheering]')],
[(0,2.9,'Mr. Krabs',"This is gonna be close, but we'll be ready for him!")],
[(0,4.1,'Mr. Krabs','The health inspector?! But I already bribed him this year!')],
[(0,2.4,'Officer',"Because we'd give that place a lot of money.")],
[(0,3.2,'Plankton','Plan Z! I love you!')],
[(0,2.6,'Plankton','One secret formula to go, please.'),(3.4,5.8,None,"No, no, don't trouble yourself. I'll get it.")],
[(0,2.4,'King Neptune','All hail Plankton!')],
[(0,4.4,'Jury',"We the jury find the defendant, Eugene H. Krabs, guilty of all charges.")],
[(0,2.6,'Patrick',"I'm the last person I would have suspected,"),(2.66,5.4,None,'but I was looking for me all the time!')],
[(.3,3.5,'Mr. Krabs',"This should be far enough. Now get diggin'!")],
[(.7,2.4,'Mr. Krabs',"His head's sticking out!"),(3.0,5.2,'SpongeBob','Sorry, Mr. Krabs. I thought he might need some air.')],
None,
[(0,3.0,'SpongeBob','Hey, Mr. Krabs, look! We passed the inspection!'),(3.4,4.5,'Everyone','Hooray!')],
[(0,2.2,'SpongeBob','But putting on a dress to frighten him?'),(2.24,4.8,None,"Isn't that taking it a little too far?")]]
DIA[18]=[(0,1.3,'Officer','...committed a murder.'),(3.1,6.2,'Mr. Krabs','Okay! I confess! SpongeBob killed him!')]
def fixed(n):
    """apply spelling fixes while keeping each word's time"""
    w=[[a,b,x.strip()] for a,b,x in json.load(open(S+f'vo/{n}.mp3.json'))]
    out=[]
    for x in w:
        if x[2].startswith('-') and out: out[-1][2]+=x[2]; out[-1][1]=x[1]
        else: out.append(x)
    w=out
    for x in w: x[2]=re.sub(r'^(\d+)(\W*)$',lambda m:NUM.get(m[1],m[1])+m[2],x[2])
    for a,b in FIX:
        A,B_=a.replace('In -Law','In-Law').split(),b.split(); i=0
        while i<=len(w)-len(A):
            t=[y[2] for y in w[i:i+len(A)]]
            if [y for y in t[:-1]]==A[:-1] and t[-1].startswith(A[-1]):
                tail=t[-1][len(A[-1]):]; k=[z[:2] for z in w[i:i+len(A)]]
                w[i:i+len(A)]=[[*k[min(j,len(k)-1)],z] for j,z in enumerate(B_)]; w[i+len(B_)-1][2]+=tail
            i+=1
    return w
def split(ws):
    """sentences first, then clauses, so every caption is at most two 42-letter lines"""
    L=lambda q:len(' '.join(x[2] for x in q))
    if L(ws)<=72 and ws[-1][1]-ws[0][0]<=6: return [ws]
    best=None
    for i in range(2,len(ws)-1):
        p=ws[i-1][2]; n=ws[i][2].lower(); a,b=L(ws[:i]),L(ws[i:]); s=abs(a-b)/max(a,b,1)*1.6-min(.8,(ws[i][0]-ws[i-1][1])*2)
        s-=1.4 if p[-1] in '.?!' and p not in('Mr.','Mrs.') else .8 if p[-1] in ',;:' else .45 if n in('and','but','because','so','that','if','when','while','who','where','which','for') else 0
        if p in('Mr.','the','a','an','of','to','in','his','is','he','and') : s+=1.5
        if best is None or s<best[0]: best=(s,i)
    i=best[1]; return split(ws[:i])+split(ws[i:])
def sentences(ws):
    o=[[]]
    for x in ws:
        o[-1].append(x)
        if x[2].rstrip('"')[-1] in '.?!' and x[2] not in('Mr.','Mrs.'): o.append([])
    o=[q for q in o if q]; m=[]
    for q in o:     # keep tiny sentences with their neighbour
        if m and (len(' '.join(x[2] for x in m[-1]+q))<=56) and q[0][0]-m[-1][-1][1]<.6 and q[-1][1]-m[-1][0][0]<5: m[-1]+=q
        else: m.append(q)
    return m
def lines(t):
    if len(t)<=42: return t
    w=t.split(); c=[(abs(len(' '.join(w[:i]))-len(' '.join(w[i:])))+(30 if w[i-1]=='Mr.' else 6 if w[i-1] in('the','a','an') else 0)-(6 if w[i-1][-1] in ',.?!' else 0)+100*max(0,max(len(' '.join(w[:i])),len(' '.join(w[i:])))-42),i) for i in range(1,len(w))]; i=min(c)[1]; return ' '.join(w[:i])+'\n'+' '.join(w[i:])
def main(out):
    sh,aud,mk,T=build(); C=[]; d=0; W={}; run=[]; last=None
    def flush():
        for q in sentences(run):
            for p in split(q): C.append([p[0][0],p[-1][1],' '.join(x[2] for x in p)])
        run.clear()
    for a in aud:
        if a[0]=='vo':
            if a[1]!=last: flush(); last=a[1]
            w=W.setdefault(a[1],fixed(a[1])); run+=[[x[0]-a[2]+a[4],x[1]-a[2]+a[4],x[2]] for x in w if a[2]-.05<=x[0]<a[3]]
        else:
            flush()
            for s,e,who,t in DIA[d]: C.append([a[4]+s,a[4]+e,(f'[{who}] ' if who else '')+t])
            d+=1
    flush(); assert d==len(DIA)
    C.sort()
    for i,c in enumerate(C):
        nx=C[i+1][0] if i+1<len(C) else T; c[0]=max(0,c[0]-.04); c[1]=min(max(c[1]+.25,c[0]+1.1),nx-.08)
        if nx-c[1]<.35: c[1]=nx-.08
    f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t*1000)%1000)
    open(out,'w').write(''.join(f'{i}\n{f(a)} --> {f(b)}\n{lines(t)}\n\n' for i,(a,b,t) in enumerate(C,1)))
    print(len(C),'captions'); return C
if __name__=='__main__':
    C=main(sys.argv[1]); t=' '.join(c[2] for c in C)
    for a,b,x in C:
        cps=len(x)/(b-a)
        if b-a<.8 or cps>24 or any(len(l)>42 for l in lines(x).split('\n')) or lines(x).count('\n')>1: print(f'CHECK {a:.1f} {b-a:.2f}s {cps:.0f}cps',x)
    print('overlaps',sum(p[1]>q[0] for p,q in zip(C,C[1:])))
    n=norm(' '.join(re.sub(r'^\[.*?\] ','',c[2]) for c in C)); print('words',len(n))
