"""Graphics scenes. Every scene is fn(t, ev, dur, **kw) -> RGBA frame; sounds() lists the matching effects."""
from engine import *
KR=(170,34,40); GREY=(110,104,92)
@functools.lru_cache(None)
def portrait(k,w,h):
    im=grab('pvk',508.0) if k=='P' else grab('movie',341.9)
    x0,y0,x1,y1={'P':(.13,.0,.66,.94),'K':(.28,.0,.82,1.)}[k]; r=w/h; X0,Y0,X1,Y1=x0*im.width,y0*im.height,x1*im.width,y1*im.height
    cx=(X0+X1)/2; hh=Y1-Y0; ww=hh*r; X0=max(0,min(im.width-ww,cx-ww/2)); im=im.crop((int(X0),int(Y0),int(X0+ww),int(Y1))).resize((w,h),Image.LANCZOS)
    c=Image.new('RGBA',(w+28,h+28),(GREEN if k=='P' else KR)+(255,)); c.paste(im,(14,14)); return shadow(c)
@functools.lru_cache(None)
def polaroid(k,t,cap,w=780,crop=None):
    im=grab(k,t,w,crop); im=im.crop((0,0,w,min(im.height,round(w*.62)))); c=Image.new('RGBA',(w+60,im.height+150),(250,248,240,255)); c.paste(im,(30,30)); s=46
    x=text(cap,'m',s,INK)
    while x.width>w-20: s-=3; x=text(cap,'m',s,INK)
    c.alpha_composite(x,((c.width-x.width)//2,im.height+90-x.height//2)); ImageDraw.Draw(c).ellipse((c.width//2-13,6,c.width//2+13,32),fill=RED); return shadow(c)
fm=lambda v:('%.1f'%v).rstrip('0').rstrip('.')
def B(k='board'): return bg(k).copy()
def tx(c,s,k,sz,col,x,y,a=1,left=False):
    im=T_(s,k,sz,col); put(c,im,x+im.width/2 if left else x,y,1,0,a)
@functools.lru_cache(None)
def T_(s,k,sz,col): return text(s,k,sz,col)
def plate(c,who,val,x,y,lead=False,pulse=0,s=1.):
    n=T_('PLANKTON' if who=='P' else 'MR. KRABS','a',50,CREAM); w,h=560,150
    im=Image.new('RGBA',(w,h),(12,15,26,255)); d=ImageDraw.Draw(im); d.rectangle((0,0,15,h),fill=GREEN if who=='P' else (214,44,50)); d.rectangle((0,0,w-1,h-1),outline=(96,106,132),width=4); im.alpha_composite(n,(44,(h-n.height)//2))
    v=T_(fm(val),'a',96,(255,214,92) if lead else CREAM); im.alpha_composite(v,(w-36-v.width,(h-v.height)//2)); put(c,im,x,y,s*(1+.12*pulse))
def pu(t,t0): return max(0,1-(t-t0)/.35) if t>=t0 else 0
# ------------- scenes
def chapter(t,ev,dur,part='',title=''):
    c=B('cream'); tx(c,part,'t',62,GREY,960,385,cl((t-.12)/.2)); s=142
    im=T_(title,'a',s,INK)
    while im.width>1600: s-=6; im=T_(title,'a',s,INK)
    pop(c,im,960,540,t,.25); scrib(c,960-im.width/2,665,960+im.width/2,t,.7); return c
def charge(t,ev,dur):
    c=B('cream'); put(c,sheet('CHARGE SHEET'),960,560,1.03,-1.5); d=ImageDraw.Draw(c); d.text((560,430),'NAME: PLANKTON',font=font('t',54),fill=INK); d.text((560,515),'CRIME: TRIED TO STEAL A RECIPE',font=font('t',48),fill=INK); slam(c,stamp("THAT'S IT",150),1130,730,t,ev['s'],7); return c
def versus(t,ev,dur):
    c=B(); k=eo(t/.4); put(c,portrait('P',560,620),480-900*(1-k),420,1,2); put(c,portrait('K',560,620),1440+900*(1-k),420,1,-2); pop(c,T_('VS','a',210,CREAM),960,420,t,.55)
    n=lambda q:('%02d'%random.Random(int(t*15)+q).randrange(99)) if t<ev['q'] else '??'
    if t>1.1: pop(c,score(n(1)),480,875,t,1.1); pop(c,score(n(7)),1440,875,t,1.25)
    if t>ev['q']: typed(c,'WHO IS WORSE?',735,830,t,ev['q'],18,'a',86)
    return c
def remember(t,ev,dur,title='',pop=.2):
    at=pop; pop_=globals()['pop']
    c=B(); im=label(title,150); pop_(c,im,960,430,t,at,-2); t1=at+.9; r=im.width/2+30
    if t>t1: ImageDraw.Draw(c).arc((960-r,215,960+r,650),-100,-100+385*eo((t-t1)/.5),fill=RED,width=15)
    if t>t1+.8: put(c,T_('remember this','m',100,RED),1240,790,1,5,cl((t-t1-.8)/.2))
    return c
def tally(t,ev,dur):
    c=B('cream'); d=ImageDraw.Draw(c); d.rectangle((955,150,965,980),fill=INK)
    tx(c,'PLANKTON','a',100,GREEN,480,170); tx(c,'MR. KRABS','a',100,KR,1440,170); d.rectangle((140,245,1780,252),fill=INK)
    n=int(min(t/ (dur*.8),1)**1.6*230); rr=random.Random(4)
    for i in range(n):
        g,j=divmod(i,5); x=130+(g%9)*88; y=290+(g//9)*112; o=rr.uniform(-3,3)
        if j<4: d.line((x+j*15+o,y,x+j*15-o,y+80),fill=RED,width=7)
        else: d.line((x-10,y+66,x+62,y+14),fill=RED,width=7)
    for i in range(min(n//6,8)):
        g,j=divmod(i,5); x=1060+g*110; y=290; 
        if j<4: d.line((x+j*17,y,x+j*17+2,y+80),fill=RED,width=7)
        else: d.line((x-10,y+66,x+70,y+14),fill=RED,width=7)
    slam(c,backed('PLANKTON WINS?',130),960,700,t,ev['w'],5); return c
def failed(t,ev,dur):
    c=B('cream'); tx(c,'"THOUSANDS OF TIMES"','t',70,GREY,960,300,cl(t/.2)); slam(c,T_('FAILED','a',340,INK),960,560,t,ev['f']); scrib(c,560,770,1360,t,ev['f']+.35,18); return c
def rules(t,ev,dur):
    c=B(); tx(c,'EVERY CRIME GETS TWO THINGS','a',90,CREAM,960,130,cl((t-.1)/.2))
    if t>ev['a']:
        pop(c,label('1. HOW BAD WAS IT?',84),560,320,t,ev['a'],-1); n=int(cl((t-ev['a']-.4)/1.4)*10); d=ImageDraw.Draw(c)
        for i in range(10): d.rounded_rectangle((1060+i*72,280,1060+i*72+54,360),8,fill=RED if i<n else (44,52,78))
        tx(c,'OUT OF 10','t',44,CREAM,1410,405,cl((t-ev['a']-.4)/.2))
    if t>ev['b']: pop(c,label('2. WHAT HAPPENED AFTER?',84),650,535,t,ev['b'],1)
    for i,(k,a,b,col) in enumerate((('f','FAILED','KEEPS 1/4',(120,170,220)),('c','CAUGHT','KEEPS HALF',(240,184,60)),('g','GOT AWAY','KEEPS IT ALL',RED))):
        if t>ev[k]: slam(c,stamp(a,100,col),370+i*590,740,t,ev[k],(-3,2,-2)[i]); tx(c,b,'a',72,CREAM,370+i*590,900,cl((t-ev[k]-.15)/.15))
    return c
def comments(t,ev,dur,rows=()):
    c=B('cream'); tx(c,'COMMENTS','a',80,INK,330,130)
    for i,(who,s,col) in enumerate(rows):
        t0=ev.get('m',.2)+i*.55
        if t>=t0:
            im=Image.new('RGBA',(1360,200),(255,255,255,255)); d=ImageDraw.Draw(im); d.ellipse((34,46,142,154),fill=col); d.text((176,32),who,font=font('t',40),fill=GREY); d.text((176,86),s,font=font('a',64),fill=INK); put(c,shadow(im),960+(1-eo((t-t0)/.25))*400,330+i*240)
    return c
def runtime(t,ev,dur):
    c=B(); a=ev['n']; sec=int(32400*eo((t-.2)/(a-.1))) if t<a else 32400; tx(c,'VIDEO LENGTH','t',64,(170,178,200),960,300)
    im=label(f'{sec//3600}:{sec//60%60:02d}:{sec%60:02d}',240); put(c,im,960,530); d=ImageDraw.Draw(c); d.rounded_rectangle((260,800,1660,820),10,fill=(60,66,88)); d.rounded_rectangle((260,800,300,820),10,fill=RED); d.ellipse((282,788,318,832),fill=RED); return c
def card(t,ev,dur,who='P',crime='',still=None,cap='',sev=1,out=None,frac='',pts=0,p=(0,0),done=False,crop=None):
    """one crime: how bad it was, what happened after, and the points that go on the scoreboard"""
    c=B(); put(c,polaroid(still[0],still[1],cap,780,crop),500,400,eo(t/.3)*.98+.02,2.5 if who=='P' else -2.5); d=ImageDraw.Draw(c)
    s=100; im=T_(crime,'a',s,CREAM)
    while im.width>880: s-=4; im=T_(crime,'a',s,CREAM)
    put(c,im,960+im.width/2,150,1,0,cl(t/.2)); d.rectangle((960,225,1840,231),fill=GREEN if who=='P' else (214,44,50))
    a=-9 if done else ev['sev']; n=min(sev,int((t-a)/.045)+1) if t>=a else 0
    tx(c,'HOW BAD','t',44,(170,178,200),960,290,1,True)
    for i in range(10): d.rounded_rectangle((960+i*64,330,960+i*64+50,410),8,fill=RED if i<n else (44,52,78))
    if t>=a: pop(c,T_(f'{sev}/10','a',100,CREAM),1735,368,t,a)
    if out and 'out' in ev:
        tx(c,'AFTER','t',44,(170,178,200),960,480,1 if t>.1 else 0,True)
        col={'FAILED':(120,170,220),'GOT AWAY':RED}.get(out,(240,184,60)); im=stamp(out,96,col)
        if t>=ev['out']: slam(c,im,960+im.width/2,590,t,ev['out'],-2); tx(c,frac,'a',60,CREAM,990+im.width,590,cl((t-ev['out']-.2)/.15),True)
    got=out and t>=ev.get('pts',1e9); P,K=p; 
    if got: P,K=(P+pts,K) if who=='P' else (P,K+pts)
    if got:
        q=cl((t-ev['pts'])/.28); X=540 if who=='P' else 1380
        if q<1: put(c,T_('+'+fm(pts),'a',150,(255,214,92)),1640+(X-1640)*q**2,740+(935-740)*q**2,1-.4*q)
    pt=ev.get('pts',1e9)+.28 if out else 1e9
    if got and t<pt: P,K=p
    plate(c,'P',P,540,935,P>K,pu(t,pt) if who=='P' else 0); plate(c,'K',K,1380,935,K>P,pu(t,pt) if who=='K' else 0); return c
def board(t,ev,dur,p=(0,0),q=None,note='',nw='P',x2=False):
    """big scoreboard; q is the score after the change"""
    c=B(); k=eo(t/.35); L=ev.get('lead',.25); s=(q if q and t>=L else p); lead='P' if s[0]>s[1] else 'K'
    for w,X,sg in(('P',480,-1),('K',1440,1)):
        z=1.04 if (w==lead and t>=L) else .94; put(c,portrait(w,520,500),X+sg*900*(1-k),360,z,-sg*2); v=s[0 if w=='P' else 1]
        put(c,backnum(fm(v),w==lead and t>=L),X+sg*900*(1-k),790,1+.2*pu(t,L if w==lead else -9))
    tx(c,'PLANKTON','a',62,CREAM,480,985); tx(c,'MR. KRABS','a',62,CREAM,1440,985)
    if note: slam(c,backed(note,88),480 if nw=='P' else 1440,520,t,ev.get('note',L),6)
    if x2 and t>=ev['x2']: pop(c,label('x2',220,RED),960,790,t,ev['x2'],-6)
    return c
@functools.lru_cache(None)
def backnum(s,lead):
    im=Image.new('RGBA',(420,250),(10,12,20,255)); ImageDraw.Draw(im).rectangle((0,0,419,249),outline=(255,214,92) if lead else (80,88,110),width=8); x=text(s,'a',170,(255,214,92) if lead else CREAM); im.alpha_composite(x,(210-x.width//2,125-x.height//2)); return shadow(im)
@functools.lru_cache(None)
def mower():
    im=Image.new('RGBA',(620,520)); d=ImageDraw.Draw(im); d.line((60,60,300,330),fill=(70,76,88),width=22); d.line((30,66,110,40),fill=(30,32,38),width=26); d.rounded_rectangle((230,300,560,420),30,fill=(200,40,46)); d.rounded_rectangle((330,230,480,310),18,fill=(70,76,88)); d.rectangle((390,196,420,232),fill=(40,44,52))
    for x in(280,510): d.ellipse((x-58,372,x+58,488),fill=(28,30,36)); d.ellipse((x-24,406,x+24,454),fill=(170,176,188))
    return im
def loot(t,ev,dur):
    c=B('cream'); put(c,sheet("FOUND IN MR. KRABS' STUFF",1300,760),960,540,1,-1)
    d=ImageDraw.Draw(c)
    for i,(k,a,b) in enumerate((('a','A PHONE','NOT HIS'),('b','HEDGE CLIPPERS',"SANDY'S"),('c','LAWN MOWER',"PLANKTON'S"))):
        if t>ev[k]: d.text((400,370+i*170),a,font=font('a',92),fill=INK); slam(c,stamp(b,74),1330,425+i*170,t,ev[k]+.25,(-3,3,-4)[i])
    return c
def tiny(t,ev,dur):
    c=B('cream'); d=ImageDraw.Draw(c); d.rectangle((260,760,1660,900),fill=(236,200,110)); d.rectangle((260,760,1660,900),outline=INK,width=5)
    for i in range(0,29): x=260+i*50; d.line((x,760,x,760+(64 if i%5==0 else 34)),fill=INK,width=5)
    for i in range(1,6): d.text((252+i*250,832),str(i),font=font('a',46),fill=INK)
    put(c,mower(),520,738,.115)
    q=eo((t-.5)/.35)
    if t>.5: d.ellipse((520-70,735-70,520+70,735+70),outline=RED,width=10); d.line((580,695,1000,520),fill=RED,width=10); put(c,mower(),1300,430,.95*back((t-.5)/.3)); tx(c,'(actual size)','m',56,RED,520,945,cl((t-.9)/.2))
    tx(c,"PLANKTON'S LAWN MOWER",'a',76,INK,560,130); return c
def cuffs(t,ev,dur):
    c=B('cream'); tx(c,'POLICE HANDCUFFS','a',110,INK,960,170); d=ImageDraw.Draw(c)
    for i,(s,r) in enumerate((('S',62),('M',84),('L',108),('XL',134))):
        x=230+i*300; pop(c,ring(r),x,500,t,.25+i*.18); tx(c,s,'a',80,INK,x,740,cl((t-.3-i*.18)/.1))
    if t>ev['p']: tx(c,'PLANKTON','a',62,GREEN,1600,740); d=ImageDraw.Draw(c); d.ellipse((1592,492,1608,508),outline=INK,width=3); slam(c,backed('NEVER MADE',84),1600,620,t,ev['p']+.2,7)
    return c
@functools.lru_cache(None)
def ring(r):
    im=Image.new('RGBA',(2*r+90,2*r+90)); d=ImageDraw.Draw(im); d.ellipse((30,30,2*r+30,2*r+30),outline=(90,98,112),width=26); d.rectangle((r+4,8,r+56,52),fill=(64,70,82)); return shadow(im,8,8)
def calendar(t,ev,dur):
    c=B('cream'); tx(c,'"I ALREADY BRIBED HIM','t',72,GREY,760,190); im=T_('THIS YEAR"','a',96,RED); pop(c,im,1465,190,t,ev['y'])
    for i in range(5):
        t0=ev['d']+i*.32
        if t>=t0:
            x=330+i*315; pg=Image.new('RGBA',(270,330),(255,255,255,255)); d=ImageDraw.Draw(pg); d.rectangle((0,0,270,84),fill=KR); s='THIS YEAR' if i==0 else f'{i} YEAR{"S" if i>1 else ""} AGO'; z=T_(s,'a',46,CREAM); pg.alpha_composite(z,(135-z.width//2,42-z.height//2))
            for g in range(20): d.rectangle((26+(g%5)*46,112+(g//5)*50,58+(g%5)*46,144+(g//5)*50),fill=(226,222,212))
            pop(c,shadow(pg),x,560,t,t0,(-2,1.5,-1,2,-1.5)[i]); slam(c,stamp('BRIBED',62),x,590,t,t0+.18,12)
    return c
def subscribe(t,ev,dur):
    c=B(); put(c,portrait('P',440,470),420,470,1,3); put(c,portrait('K',440,470),1500,470,1,-3); a=ev['s']; f=t>=a+.55
    im=Image.new('RGBA',(620,170)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,619,169),85,fill=(70,76,92) if f else RED); x=T_('SUBSCRIBED' if f else 'SUBSCRIBE','a',84,CREAM); im.alpha_composite(x,(310-x.width//2,85-x.height//2)); pop(c,im,960,470,t,.5,0,1-.08*pu(t,a+.55))
    if t>a+1.2: tx(c,'more Bikini Bottom crimes on the way','m',58,CREAM,960,860,cl((t-a-1.2)/.2))
    return c
def wanted(t,ev,dur):
    c=B(); tx(c,'HITMAN HIRED','a',130,CREAM,960,140,cl(t/.2))
    for i,(k,s,cp,n) in enumerate((('s',('broke',612.6),None,'SPONGEBOB'),('p',('crim',193.4),(240,60,1440,810),'PATRICK'))):
        if t>=ev[k]:
            x=530+i*860; pop(c,polaroid(s[0],s[1],n,620,cp),x,590,t,ev[k],(-3,3)[i]); q=t-ev[k]-.35
            if q>0: d=ImageDraw.Draw(c); r=170+260*(1-eo(q/.3)); d.ellipse((x-r,540-r,x+r,540+r),outline=RED,width=13); d.line((x-r-40,540,x+r+40,540),fill=RED,width=9); d.line((x,540-r-40,x,540+r+40),fill=RED,width=9)
    return c
def charges(t,ev,dur):
    c=B('cream'); put(c,sheet('PLANKTON, IN ONE MOVIE',1300,760),960,540,1,-1)
    for i,(k,a) in enumerate((('a','FRAMING MR. KRABS'),('b','MIND CONTROL'),('c','ATTEMPTED MURDER'))):
        if t>ev[k]: tx(c,a,'a',98,INK,400,420+i*170,1,True); z=T_(a,'a',98,INK); scrib(c,400,488+i*170,400+z.width,t,ev[k]+.1,9)
    return c
def left(t,ev,dur):
    c=B(); tx(c,'CRIMES LEFT','a',120,CREAM,960,170,cl(t/.2)); put(c,portrait('P',420,440),500,560,1,2); put(c,portrait('K',420,440),1420,560,1,-2)
    if t>ev['p']: pop(c,score('0'),500,900,t,ev['p'])
    if t>ev['k']: pop(c,score('3'),1420,900,t,ev['k'],0,1.1)
    return c
@functools.lru_cache(None)
def patty():
    im=np.array(grab('form',719.9,900).convert('RGB')).astype(float); im[...,0]*=1.02; im[...,1]*=.98; im[...,2]*=.55; im=Image.fromarray(np.clip(im,0,255).astype('uint8')).convert('RGBA'); c=Image.new('RGBA',(960,620),(250,248,240,255)); c.paste(im.crop((0,0,900,506)),(30,30)); x=text('gone yellow','m',52,INK); c.alpha_composite(x,(480-x.width//2,550)); return shadow(c)
def price(t,ev,dur):
    c=B(); pop(c,patty(),640,520,t,.05,-3)
    if t>ev['r']: slam(c,backed('ROTTEN',150),640,560,t,ev['r'],9)
    if t>=ev['u']:
        k=eo((t-ev['u'])/.5); pop(c,label('PRICE',120),1450,330,t,ev['u']); d=ImageDraw.Draw(c); y=900-300*k; d.polygon([(1450,y-110),(1600,y+60),(1510,y+60),(1510,900),(1390,900),(1390,y+60),(1300,y+60)],fill=RED)
    return c
@functools.lru_cache(None)
def nut():
    im=Image.new('RGBA',(620,380)); d=ImageDraw.Draw(im); col=(206,154,84); d.ellipse((20,60,320,340),fill=col); d.ellipse((290,40,600,330),fill=col); d.rectangle((210,110,400,290),fill=col); r=np.random.default_rng(2)
    for x,y in zip(r.uniform(60,560,60),r.uniform(80,310,60)): d.line((x,y,x+16,y+8),fill=(166,116,58),width=5)
    m=Image.new('L',(620,380)); e=ImageDraw.Draw(m); e.ellipse((20,60,320,340),fill=255); e.ellipse((290,40,600,330),fill=255); e.rectangle((210,110,400,290),fill=255); im.putalpha(m); return shadow(im)
def peanut(t,ev,dur):
    c=B(); pop(c,nut(),960,480,t,.05,-8,1.3); tx(c,'THE PEANUT','m',70,CREAM,960,880,cl((t-.2)/.2)); slam(c,backed('INNOCENT',160),960,500,t,ev['i'],7); return c
@functools.lru_cache(None)
def orb():
    y,x=np.mgrid[0:560,0:560]; r=np.hypot(x-280,y-280)/270; l=np.clip(1-np.hypot(x-190,y-180)/420,0,1)[...,None]; a=np.array([196,186,204])*(1-l)+np.array([255,250,248])*l
    im=np.dstack([a,np.clip((1-r)*60,0,1)*255]).astype('uint8'); return Image.fromarray(im)
def egg(t,ev,dur):
    c=B(); a=t>=ev['h']; sh=7*math.sin(t*42) if ev['h']-1<t<ev['h']+.5 else 0; put(c,shadow_orb(),960+sh,500,1.0)
    if a:
        d=ImageDraw.Draw(c); k=eo((t-ev['h'])/.35); p=[(700,470),(770,520),(830,450),(900,530),(960,460),(1030,535),(1095,455),(1160,520),(1225,480)]; m=max(2,int(len(p)*k)); d.line([(x+sh,y) for x,y in p[:m]],fill=(70,60,80),width=12,joint='curve')
    if t<ev['e']: pop(c,label('"HER PEARL"',90),960,890,t,ev['a'],-1)
    else: slam(c,backed('HER EGG',130),960,880,t,ev['e'],-3)
    return c
@functools.lru_cache(None)
def shadow_orb(): return shadow(orb(),18,22)
def news(t,ev,dur):
    c=B(); k=eo(t/.35); d=ImageDraw.Draw(c); put(c,polaroid('insp',30.5,'health inspector?',760),960,380,1,-1.5); y=760+300*(1-k)
    d.rectangle((120,y,1800,y+170),fill=CREAM); d.rectangle((120,y-64,560,y),fill=RED); d.text((150,y-60),'BREAKING NEWS',font=font('a',44),fill=CREAM); typed(c,'FAKE INSPECTOR ALREADY CAUGHT',170,y+34,t,.4,30,'a',84,INK); slam(c,backed('SO THIS ONE IS REAL',92),960,430,t,ev['r'],5); return c
def todo(t,ev,dur):
    c=B('cream'); d=ImageDraw.Draw(c); put(c,sheet('WHAT YOU WOULD DO',780,560),500,540,1,-2); 
    for i,(k,a) in enumerate((('a','CALL A DOCTOR'),('b','AT LEAST CHECK'))):
        if t>ev[k]: d=ImageDraw.Draw(c); d.rectangle((190,480+i*130,250,540+i*130),outline=INK,width=6); d.line((198,508+i*130,222,532+i*130,268,470+i*130),fill=GREEN,width=12); d.text((290,472+i*130),a,font=font('a',64),fill=INK)
    if t>ev['k']:
        pop(c,sheet('WHAT MR. KRABS DID',780,560),1420,540,t,ev['k'],2)
        for k,y,a in(('c',480,'BLAME SPONGEBOB'),('d',610,'DIG A GRAVE')):
            if t>ev[k]: d=ImageDraw.Draw(c); d.rectangle((1110,y,1170,y+60),outline=INK,width=6); d.line((1118,y+28,1142,y+52,1188,y-10),fill=RED,width=12); d.text((1210,y-8),a,font=font('a',64),fill=INK)
    return c
def route(t,ev,dur):
    c=B('cream'); d=ImageDraw.Draw(c); X=[330,960,1590]; tx(c,"THE BODY'S EVENING",'a',90,INK,960,150)
    for i,(k,a,s) in enumerate((('a','THE HILL',('hill',41.0)),('b','POLICE TRUNK',('crim',704.0)),('c','KRUSTY KRAB',('form',496.6)))):
        if i and t>ev[k]-.45:
            q=eo((t-ev[k]+.45)/.4); d=ImageDraw.Draw(c); 
            for j in range(int(7*q)): d.rounded_rectangle((X[i-1]+50+j*74,850,X[i-1]+94+j*74,864),6,fill=RED)
        if t>ev[k]: pop(c,polaroid(s[0],s[1],a,500),X[i],520,t,ev[k],(-2,2,-2)[i]); d=ImageDraw.Draw(c); d.ellipse((X[i]-24,833,X[i]+24,881),fill=INK)
    return c
def test(t,ev,dur,title='',p='',k='',win='K',sub=''):
    c=B('cream'); tx(c,title,'a',92,INK,960,150,cl(t/.2)); tx(c,sub,'t',48,GREY,960,250,cl((t-.2)/.2))
    M=max(float(p),float(k)); g=eo((t-ev['g'])/.6) if t>ev['g'] else 0; d=ImageDraw.Draw(c)
    for w,v,X,col in(('P',p,640,GREEN),('K',k,1280,KR)):
        h=int(480*float(v)/M*g); d.rectangle((X-130,870-h,X+130,870),fill=col); tx(c,'PLANKTON' if w=='P' else 'MR. KRABS','a',66,INK,X,935)
        if g>.05: tx(c,fm(float(v)*g if g<1 else float(v)),'a',96,INK,X,810-h)
    d.rectangle((380,870,1540,877),fill=INK)
    if t>ev['w']: X,v=(640,p) if win=='P' else (1280,k); slam(c,backed('WORSE' if title.startswith('TEST 3') else 'STILL LOSES' if win=='X' else 'STILL WORSE',86),X,640,t,ev['w'],6)
    return c
def secret(t,ev,dur):
    c=B(); put(c,folder('MR. KRABS',KR),960,540,1.05+.01*t,-2); slam(c,backed('LEFT OUT',150),960,640,t,ev['l'],8); return c
def final(t,ev,dur):
    c=board(t+9,{},9,(16.5,35.5)); slam(c,backed('WORSE CRIMINAL',100),1440,590,t,ev['s'],6); 
    if t<.3: c=Image.blend(B(),c,cl(t/.3))
    return c
def sounds(fn,ev,dur,kw):
    g=lambda k:ev.get(k,1e9); o=[]
    if fn=='chapter': o=[('pop',.25,.3),('scrib',.7,.18)]
    elif fn=='charge': o=[('stamp',g('s'),.55)]
    elif fn=='versus': o=[('pop',.55,.28),('pop',1.1,.22),('pop',1.25,.22),('ding',g('q'),.18)]+[('key',g('q')+i/18,.12) for i in range(1,14)]
    elif fn=='remember': a=kw.get('pop',.2); o=[('pop',a,.3),('scrib',a+.9,.18)]
    elif fn=='tally': o=[('key',i*.09,.09) for i in range(int(dur*.8/.09))]+[('stamp',g('w'),.5)]
    elif fn=='failed': o=[('stamp',g('f'),.55),('scrib',g('f')+.35,.18)]
    elif fn=='rules': o=[('pop',g('a'),.28),('pop',g('b'),.28)]+[('stamp',g(k),.45) for k in 'fcg']+[('key',g('a')+.4+i*.14,.12) for i in range(10)]
    elif fn=='comments': o=[('pop',g('m')+i*.55,.26) for i in range(len(kw['rows']))]
    elif fn=='runtime': o=[('ding',g('n'),.2)]
    elif fn=='card':
        if not kw.get('done'): o=[('key',g('sev')+i*.045,.14) for i in range(kw['sev'])]
        if kw.get('out'): o+=[('stamp',g('out'),.5),('ding',g('pts')+.28,.26)]
    elif fn=='board': o=[('ding',ev.get('lead',.25),.24)]+([('stamp',ev.get('note',ev.get('lead',.25)),.42)] if kw.get('note') else [])+([('pop',g('x2'),.32)] if kw.get('x2') else [])
    elif fn=='loot': o=[('stamp',g(k)+.25,.4) for k in 'abc']
    elif fn=='tiny': o=[('pop',.5,.3)]
    elif fn=='cuffs': o=[('clank',.25+i*.18,.12) for i in range(4)]+[('stamp',g('p')+.2,.45)]
    elif fn=='calendar': o=[('pop',g('y'),.26)]+[('stamp',g('d')+i*.32+.18,.32) for i in range(5)]
    elif fn=='subscribe': o=[('pop',.5,.28),('ding',g('s')+.55,.24)]
    elif fn=='wanted': o=[('pop',g(k),.28) for k in 'sp']+[('clank',g(k)+.4,.2) for k in 'sp']
    elif fn=='charges': o=[('scrib',g(k)+.1,.18) for k in 'abc']
    elif fn=='left': o=[('pop',g('p'),.28),('thud',g('k'),.45)]
    elif fn=='price': o=[('pop',.05,.26),('stamp',g('r'),.5),('ding',g('u')+.1,.24)]
    elif fn=='peanut': o=[('pop',.05,.26),('stamp',g('i'),.5)]
    elif fn=='egg': o=[('pop',g('a'),.26),('clank',g('h'),.22),('stamp',g('e'),.45)]
    elif fn=='news': o=[('key',.4+i/15,.1) for i in range(14)]+[('stamp',g('r'),.5)]
    elif fn=='todo': o=[('scrib',g(k),.18) for k in 'abcd']+[('pop',g('k'),.26)]
    elif fn=='route': o=[('pop',g(k),.28) for k in 'abc']
    elif fn=='test': o=[('whoosh',g('g'),.2),('stamp',g('w'),.45)]
    elif fn=='secret': o=[('stamp',g('l'),.5)]
    elif fn=='final': o=[('stamp',g('s'),.6)]
    return o
