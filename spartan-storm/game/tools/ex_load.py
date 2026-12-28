"""The pictures of the loading screen out of the film's own code (blender/loadfilm.py): the two knights standing and leaping, the three cards, the button.
cd ../blender && python3 ../game/tools/ex_load.py <raw dir> <pixels per film pixel: standing> <leaping> <cards> <logo, 0 = none>
computer: ../game/raw/hd .5 .45 1 1.2     phone: ../game/raw/sd .46 .3 .7 0     then in game/: node tools/ex_load.mjs
li_b li_g the standing loops, lj_b lj_g the leaps (key pictures and movement maps like the other knights), ld the rest; load.json what is where"""
import sys,os,json,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT=sys.argv[1]; ZI,ZL,ZC,ZN=map(float,sys.argv[2:6]); ONLY=sys.argv[6].split(',') if len(sys.argv)>6 else ['idle','leap','cards']; sys.argv=['x']; os.makedirs(OUT,exist_ok=True)
import cv2,numpy as np,film as F,loadfilm as L,spinfilm as S_,mv; from clip import cells; from pack import Atlas,cut
Q=mv.Q=5; FT=F.FT; JP=OUT+'/load.json'; J=json.load(open(JP)) if os.path.exists(JP) else {}
def matte(draw,w,h):
    r=[]
    for v in(0,255): o=np.full((F.H,F.W,3),v,np.uint8); draw(o); r.append(o[:h,:w].astype(np.int16))
    a=np.clip(np.maximum(255-(r[1]-r[0]).min(-1),r[0].max(-1)),0,255); return np.dstack([r[0],a]).astype(np.uint8)
def export(n,FR,loop,K,ax,ay,Z):          # as in ex_knights.py
    bx=[cut(q,5) for q in FR]; x0=max(0,min(b[0] for b in bx)-3); y0=max(0,min(b[1] for b in bx)-3); x1=max(b[2] for b in bx)+3; y1=max(b[3] for b in bx)+3; w=int(math.ceil((x1-x0)*Z/Q))*Q; h=int(math.ceil((y1-y0)*Z/Q))*Q; M=np.float32([[Z,0,-x0*Z],[0,Z,-y0*Z]])
    FR=[cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.42/Z) if Z<.8 else q,M,(w,h),flags=cv2.INTER_LINEAR) for q in FR]; C=mv.Clip(FR,loop); N=len(FR); K=pick(C,K,loop) if callable(K) or K is None else K; A=Atlas(n,Z,2048); P=list(zip(K,K[1:]+([N] if loop else []))); fw,fh=w//Q,h//Q; cols=max(1,min(len(P),1020//fw)); rows=math.ceil(len(P)/cols); FL=np.full((rows*fh*2,cols*fw,3),128,np.uint8); E=[]
    for k in K: A.add('p',FR[k],0,0,seq=0,th=4)
    for i,(a,b) in enumerate(P):
        if b-a<2: E.append(0); continue
        MA,MB,_=C.pair(a,b); x,y=i%cols*fw,i//cols*fh*2; E.append(round(C.error(a,b)))
        for j,m in enumerate((MA,MB)): FL[y+j*fh:y+j*fh+fh,x:x+fw,2]=m[...,0].astype(np.int16)+128; FL[y+j*fh:y+j*fh+fh,x:x+fw,1]=m[...,1].astype(np.int16)+128
        C._p.clear()
    q=A.save(OUT); os.remove(OUT+'/%s.json'%n); cv2.imwrite(OUT+'/flow_%s.png'%n,FL,[cv2.IMWRITE_PNG_COMPRESSION,1]); J[n]=dict(N=N,loop=loop,keys=K,w=w,h=h,ax=round((ax-x0)*Z,2),ay=round((ay-y0)*Z,2),pages=q['p'],pics=q['s']['p'],fw=fw,fh=fh,cols=cols,fpage=[FL.shape[1],FL.shape[0]],q=Q,k=Z,cells=cells(FR)); print(n,'box',w,h,'keys',len(K),'worst',E,flush=True)
def pick(C,K,loop): return K(C)
def grow(C,k,end,gaps,thr):          # key pictures: as far apart as the movement allows
    L=[k]
    while k<end: k+=next((g for g in (*((end-k,) if gaps[0]<end-k<=gaps[0]+2 or end-k in gaps else ()),*gaps) if k+g<=end and C.error(k,k+g)<thr),1); L.append(k); C._p.clear()
    return L
def black(p): im=F.load(p); e=F.ember(im); return matte(lambda o:(F.paste(o,im,[[1,0,60],[0,1,20]]),F.glow(o,e,60,20,4.,.80)),640,900)
def gold(p): im=F.load(p); e=F.eyef(p); return matte(lambda o:(F.paste(o,im,[[1,0,60],[0,1,20]]),F.glow(o,e,60,20,4.,.34,F.GFIRE)),640,900)
if 'idle' in ONLY:
    export('li_b',[black(FT+('ic' if 54<=k<89 else 'ib')+'_%03d_i.png'%k) for k in range(96)],True,lambda C:grow(C,0,96,(16,12,10,8,6),75)[:-1],320,820,ZI)
    export('li_g',[gold(FT+'ig_%03d_i.png'%k) for k in range(96)],True,lambda C:grow(C,0,96,(16,12,10,8,6,5),130)[:-1],320,820,ZI)
if 'leap' in ONLY:          # pictures 0-12 (down, off, up) and 26-45 (down again, landed, up straight), 30 a second
    for n in 'bg':
        FR=[]
        for i in [*range(13),*range(26,46)]: FR.append(matte(lambda o:L.leaper(o,n,i,960.,1000.,0,1.),1920,1080)); L._cl.clear()
        export('lj_'+n,FR,False,lambda C:grow(C,0,6,(3,2),150)+[9,13]+grow(C,16,32,(6,5,4,3,2),150),960,1000,ZL); del FR
if 'cards' in ONLY:
    A=Atlas('ld',ZC,2048); z=lambda im,k=ZC:im if abs(k-1)<.01 else cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); extra={}
    for n in range(3):
        im=L.still_(n)
        if n==2:          # the two windows are holes: the faces move behind them
            for i in range(2): X=int(L.M_+L.CWD/2-148+i*153); Y=L.M_+L.BAND+120; im[Y:Y+186,X:X+143]=0
        A.add('card%d'%n,z(im),0,0)
    q,k=L.miniboard(); x=L.M_+L.CWD/2; top=L.M_+L.BAND; X0,Y0=x-q.shape[1]/2,top+30; P=[(i,j) for j in range(5) for i in range(6) if L.MB[j][i]=='helmet']; hz=int(168*k)*2
    h=L.small('helmet',hz); A.add('helmet',z(h,ZC*.6)); extra['z']={'helmet':ZC*1.2}; g=L.small('gate',148); A.add('gate',z(g,ZC*.6)); extra['z']['gate']=ZC*1.2          # these two are shown at half their size
    A.add('ch',z(L.small('challenger',150))); wild=L.bit('wx5',260,260,lambda q,a,b:(L.mid(q,L.small('wild',164),a,b),S_.gold('X5',52,a,b+38))); A.add('wx5',z(wild))
    for i,(p,ax,zz) in enumerate((('black',322,.52),('gold',330,.50))):          # the face as it stands in its window, with some more above and below
        w=np.zeros((206,143,4),np.uint8); L.put4(w,L.bust(p,zz),143/2-ax*zz,20-(20 if i==0 else 0)*zz); A.add('bust%d'%i,z(w),0,10*ZC); A.add('win%d'%i,z(L.window(i)),0,0)
    def vs(q,a,b): [(L.c.new_path(),L.c.arc(a,b,R_,0,L.tw),L.c.set_source_rgb(*col),L.c.fill()) for R_,col in((27,L.INK),(23.5,L.hexc('#8b869a')),(19,L.hexc('#2b2733')))]; L.T('VS',a,b,23,L.GOLDT,.0)
    A.add('vs',z(L.bit('vs',70,70,vs)))
    for n in(0,1): A.add('btn%d'%n,z(L.button(0,n)),960*ZC,(L.BY-L.LY)*ZC)
    if ZN: lg=L.fit(L.crop(L.pre(L.LOGO)),1100*ZN,273*ZN); A.add('logo',lg); extra['z']['logo']=ZN
    A.extra=extra; r=A.save(OUT); J['card']=dict(w=L.CWD,h=L.CHT,m=L.M_,helmets=[[round(X0+(S_.CX(i)-386)*k,1),round(Y0+(S_.CY(j)-22)*k,1)] for i,j in P])
json.dump(J,open(JP,'w'),separators=(',',':'))
