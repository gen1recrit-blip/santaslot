"""The three bonus fights for the game: ONE film each with the knights, their shadows, blood, dust and sword trails cut out (top half colour, bottom half how solid it is), 24 pictures a second.
The arena, the camera, the stab's red picture and the title are made live by the game (src/fight.ts) from the numbers in src/fight.json, so nothing here is drawn anew: the pictures are ft/f, put together as in film.py fight().
cd ../../blender && python3 ../game_f/tools/ex_fight.py draw A [still <frame> <out.png>]      -> raw_fight/A.mkv (lossless), raw_fight/A.json
                    python3 ../game_f/tools/ex_fight.py enc A hd|sd [crf]                    -> raw_fight/mp4_<tier>/fight_a.mp4; then node tools/fight_files.mjs
A black knight wins (Night), B gold knight wins (Flooded, with his jump at us), C both fall (Freedom)"""
import sys,os,json,math,subprocess; sys.path.insert(0,os.getcwd()); AR=sys.argv[1:]; sys.argv=['x']
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); R_=G+'/raw_fight/'; os.makedirs(R_,exist_ok=True)
SIZE=dict(hd=(1920,1080),sd=(1152,648)); CRF=dict(A=(28,29),B=(30,31),C=(28,29))
def enc(k,tier,crf=None):
    w,h=SIZE[tier]; J=json.load(open(R_+k+'.json')); n=J['n24']; jm=J['jump']          # pictures n24.. are the jump, 30 a second
    pts=f"settb=1/120,setpts='if(lt(N,{n}),N*5,{jm}+(N-{n}+1)*4)'" if jm else 'settb=1/120,setpts=N*5'
    out=f'{R_}mp4_{tier}/fight_{k.lower()}.mp4'; os.makedirs(os.path.dirname(out),exist_ok=True); vf=(f'scale={w}:{h*2}:flags=lanczos+accurate_rnd+full_chroma_inp:' if tier!='hd' else 'scale=flags=lanczos+accurate_rnd+full_chroma_inp:')+'in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,'+pts
    subprocess.run(['nice','ffmpeg','-y','-loglevel','error','-i',R_+k+'.mkv','-vf',vf,'-fps_mode','passthrough','-enc_time_base','1/120','-c:v','libx264','-threads','1','-preset','slower','-tune','animation','-crf',str(crf or CRF[k][tier=='sd']),'-profile:v','high','-x264-params','keyint=250:min-keyint=24:scenecut=0:ref=3:bframes=3','-level','5.1' if tier=='hd' else '4.1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','12000','-movflags','+faststart','-an',out],check=True); print(k,tier,os.path.getsize(out)//1024,'KB',flush=True)
if AR[0]=='enc': enc(AR[1],AR[2],AR[3] if len(AR)>3 else None); sys.exit()
import film as F; from film import *
k=AR[1]; STILL=[(int(a),b) for a,b in zip(AR[3::2],AR[4::2])] if 'still' in AR else None
F.SPURT={q:[(v[0]+1e-6,)+tuple(v[1:]) for v in L] for q,L in F.SPURT.items()}
PO=json.load(open(FT+'pos.json')); J={**{int(f):(v,'O') for f,v in json.load(open(FD+'O.json'))['f'].items()},**{int(f):(v,k) for f,v in json.load(open(FD+k+'.json'))['f'].items()}}; LAST=max(J)
pos={**{int(f):v for f,v in PO[k]['p'].items()},**{int(f):v for f,v in PO['O']['p'].items() if int(f)<66}}; ev=PO[k]['ev']; dust=PO['O']['ev']['dust']+ev['dust']; clash=PO['O']['ev']['clash']; ts,sx,sz=ev['stab']
PRE=2.0; HOLD=[(c_[0]+.02,.085) for c_ in clash]+[(ts+.03,.34)]; H_=sum(h for _,h in HOLD); TT=PRE+(4.95 if k!='C' else 5.95)+H_; mw=TT+dict(A=2.0,B=.6334+2*20/24.,C=2.1)[k]
def ft(m):
    t=m-PRE
    for a,h in sorted(HOLD):
        if t<=a: return t,None
        if t<a+h: return a,(t-a)/h
        t-=h
    return t,None
filmt=lambda q:PRE+q+sum(h for a,h in HOLD if a<q+1e-6); PX=lambda x:960+113*x; PZ=lambda z:985-113*z
def camera(m):          # the film's own camera without its shaking: where a point of the arena is on the 1920x1080 picture. src/fight.ts has the same
    t,_=ft(m); u1=sm((t-.75)/.6); u2=sm((t-(ts-.35))/.35); u3=sm((t-(ts+.75))/.9); z=1+.13*u1+.10*u2-(.23 if k=='A' else .20)*u3; cx=960+(PX(sx)-960)*.55*(u2-u3); cy=560+150*(u1-u3*.8)*.6; u4=sm((m-TT+1.05)/1.15) if PAN[k] else 0.; z+=(0. if k=='A' else .035)*u4; cx-=PAN[k]*1.1*u4; e=PAN[k]*u4
    return z,min(0,max(W-W*z,W/2-cx*z)),min(0,max(H-H*z,H*.52-cy*z)),e
cache={}
def pic(f):
    if f not in cache: info,part=J[f]; cache.clear(); s=load(FD+f'{part}_{f:03d}_i.png'); s=tidy(s,info['box'],down(k,f/24)); cache[f]=(s,ember(s),eyef(FD+f'{part}_{f:03d}_i.png'),info)
    return cache[f]
def alone(s,b): s=s.copy(); on=(s[...,3]>30).any(0); gap=[i for i in range(len(on)) if not on[i] and 700<i+b[0]<1500]; s[:,gap[len(gap)//2]:]=0; return s
def draw(o,m,cam=None,gone=False):
    """everything but the arena at second m of the film, onto o. cam: through the camera (the jump), else as it stands in the arena. gone: without the gold knight"""
    t,held=ft(m); f=max(0,min(LAST,int(round(t*24)))); over=t*24-LAST
    if over>0 and k!='C': q=int(over)%20; f=LAST-(q if q<10 else 20-q)
    spr,em,ge,info=pic(f); b=info['box']; z,mx,my,e=cam or (1.,0.,0.,0.); X=lambda x:z*x+mx+e; Y=lambda y:z*y+my; K=z/1.15; Sx=lambda v:X(v/1.15); Sy=lambda v:Y((v-621)/1.15+540)
    if gone: spr=alone(spr,b)
    IMP=held is not None and t>=ts; ext=None
    if IMP and held<.42: paste(o,spr,[[K,0,Sx(b[0])],[0,K,Sy(b[1])]]); return 1 if held<=.24 else 2          # the red picture: only the two of them, the game paints them flat
    pb,pg=pos[f]
    for n,((px,pz,fa),w0) in enumerate(((pb,158),(pg,150))):
        if gone and n: continue
        lay=abs(math.sin(math.radians(fa))); s_=max(.45,1-pz*.30); shadow(o,X(PX(px+math.sin(math.radians(fa))*2.9)+16),Y(GY-3),z*w0*s_*(1+1.1*lay),z*24*s_*(1+.15*lay),.42*s_)
    F.o_[0]=o; T_=lambda q:m-filmt(q)+(.24 if abs(q-ts)<.05 else 0); drops(k,T_,PX,PZ,False,X,Y,z)
    dg=26*(1-sm(t/.75)); tr=np.array(info['trail'],float); q0=np.linspace(0,1,7); q1=np.linspace(0,1,31); cf=np.linalg.lstsq(np.vander(q0,5),tr,rcond=None)[0]; tr=np.vander(q1,5)@cf
    if held is None or held<.25:
        for a,cols in((0,((1.,.52,.16),(.55,.42,.86))),(5,((1,1,1),(1,.88,.52)))):
            tp=tr[:,a:a+2]; bs=tr[:,a+2:a+4]; L_=np.linalg.norm(np.diff(tp,axis=0),axis=1).sum()
            if L_>380 and .7<t<ts+.05:
                for wd,col,al in((0.,cols[1],.62),(.42,cols[0],.80)):
                    P=[(Sx(p[0]),Sy(p[1])) for p in tp]; Q=[(Sx(q[0]+(p[0]-q[0])*(wd+(1-wd)*(1-j/30)*.9)),Sy(q[1]+(p[1]-q[1])*(wd+(1-wd)*(1-j/30)*.9))) for j,(p,q) in enumerate(zip(tp,bs))]
                    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; [c.line_to(*q) for q in Q[::-1]]; c.close_path(); c.set_source_rgba(*col,al*min(1,L_/620)); c.fill()
        flush(o)
    if t<.80 and dg>.5: hb=int(1104-b[0]); hb=max(1,min(spr.shape[1]-1,hb)); paste(o,spr[:,:hb],[[K,0,Sx(b[0])],[0,K,Sy(b[1])]]); paste(o,spr[:,hb:],[[K,0,Sx(b[0]+hb)+dg*z],[0,K,Sy(b[1])]])
    else: paste(o,spr,[[K,0,Sx(b[0])],[0,K,Sy(b[1])]])
    if not gone: glow(o,ge,Sx(b[0]),Sy(b[1]),4*K,.35,GFIRE)
    if ev['win']!='g' or t<ts+1.2: glow(o,em,Sx(b[0]),Sy(b[1]),4*K,.9*(1 if not(ev['win'] in 'gn' and t>ts+.6) else max(0,1-(t-ts-.6)/.6)))
    F.o_[0]=o
    if not gone:
        drops(k,T_,PX,PZ,True,X,Y,z)
        for w_,a_ in((0,'AC'),(5,'BC')):          # it runs off the blade that did it
            if k in a_ and ts+.75<t<(99 if ev['win']!='n' else ts+1.45):
                e_=tr[-1]; tx,ty=e_[w_]*.80+e_[w_+2]*.20,e_[w_+1]*.80+e_[w_+3]*.20
                for n_ in range(3):
                    q=((t*1.1+n_/3)%1)*.62; yy=ty+900*q*q*1.15
                    if yy<621+(GY-540)*1.15: drop(Sx(tx+(n_-1)*7),Sy(yy),4.2*z,0,900*q)
                flush(o)
    for j,(a,x_,s_) in enumerate(dust):
        u=(t-a)/.62
        if 0<u<1: puff(o,X(PX(x_)),Y(GY-6),.62*s_+.12,u,j+2,z)
    for j,q in enumerate(clash):
        u=(t-q[0])/.30+(held*.25 if held is not None and abs(t-q[0]-.02)<.01 else 0)
        if 0<=u<1: star(o,X(PX(q[1])),Y(PZ(q[2])),92*q[3],u,j+1,z)
    return 0
def reach(m):          # how far left and right the two of them go on the film's picture (for phones)
    t,_=ft(m); f=max(0,min(LAST,int(round(t*24)))); s,_,_,i=pic(f); on=np.where((s[...,3]>60).sum(0)>40)[0]; z,mx,my,e=camera(m); g=lambda v:z*(v+i['box'][0])/1.15+mx+e; return [round(float(g(on[0])),1),round(float(g(on[-1])),1)]
def straight(B,Wh):          # how solid, and the colour itself, which goes on outward past the edge so that no dark rim can come in
    a=255-cv2.max(cv2.max(*cv2.split(cv2.subtract(Wh,B))[:2]),cv2.split(cv2.subtract(Wh,B))[2]); a=cv2.max(a,cv2.max(cv2.max(B[...,0],B[...,1]),B[...,2])); a[a<4]=0
    w=(a.astype(np.float32)/255); C_=B.astype(np.float32); L=[(C_,w)]
    while min(L[-1][1].shape)>3: p,q=L[-1]; s=(max(1,(p.shape[1]+1)//2),max(1,(p.shape[0]+1)//2)); L.append((cv2.resize(p,s,interpolation=cv2.INTER_AREA),cv2.resize(q,s,interpolation=cv2.INTER_AREA)))
    up=None
    for p,q in L[::-1]:
        n=p/np.maximum(q,1e-4)[...,None]
        if up is not None: u=cv2.resize(up,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_LINEAR); v=np.clip(q*(1. if p is C_ else 4.),0,1)[...,None] if p is not C_ else (q>.02).astype(np.float32)[...,None]; n=n*v+u*(1-v)
        up=np.clip(n,0,255)
    return np.clip(up+.5,0,255).astype(np.uint8),a
def picture(fn):
    B=np.zeros((H,W,3),np.uint8); Wh=np.full((H,W,3),255,np.uint8); r=fn(B); fn(Wh); C_,a=straight(B,Wh); return C_,a,r
import into_bonus as IB          # the shield bash: the pictures of his jump
def jump(o,i):
    w=i/30.; m=mw+w; draw(o,m,camera(m),True); im,ey=IB.leap(i); up=IB.seg(w,.215,.36)
    if up<1: shadow(o,1561+20*up,992+70*up,160*(1-.25*up),25*(1-.1*up),.42*(1-up))
    r=o; a=im[...,3]; r[:]=cv2.add(cv2.multiply(r,cv2.merge([255-a]*3),scale=1/255),im[...,:3]); glow(o,ey,0,0,4.,.35,GFIRE); return 0
n24=int(mw*24+1e-6)-48+1 if k=='B' else int((mw+.55)*24)-48; todo=[(lambda o,i=i:draw(o,(48+i)/24)) for i in range(n24)]+([(lambda o,i=i:jump(o,i)) for i in range(1,13)] if k=='B' else [])
if STILL:
    for i,p in STILL: C_,a,r=picture(todo[i]); cv2.imwrite(p,np.vstack([C_,cv2.merge([a]*3)])); print(i,'flat',r,reach((48+min(i,n24-1))/24))
    sys.exit()
E=dict(ts=ts,sx=PX(sx),sz=PZ(sz),hold=[[round(a,4),h] for a,h in sorted(HOLD)],dust=dust,clash=[[q[0],PX(q[1]),PZ(q[2]),q[3]] for q in clash],fall=[q for q in F.FALL[k] if q],TT=round(TT-PRE,4),way=round(mw-PRE,4),pan=PAN[k],win=ev['win'],n24=n24,jump=int(round((mw-PRE)*120)) if k=='B' else 0,n=len(todo),flat={},reach=[])
f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H*2}','-r','24','-i','-','-c:v','libx264rgb','-qp','0','-preset','ultrafast','-threads','1',R_+k+'.mkv'],stdin=subprocess.PIPE); import time; t0=time.time()
for i,fn in enumerate(todo):
    C_,a,r=picture(fn); f.stdin.write(cv2.cvtColor(np.vstack([C_,cv2.merge([a]*3)]),cv2.COLOR_BGR2RGB).tobytes())
    if r: E['flat'][str(i)]=r
    if i<n24: E['reach'].append(reach((48+i)/24))
    if i%20==0: print(k,i,'of',len(todo),round(time.time()-t0),'s',flush=True)
f.stdin.close(); assert f.wait()==0; json.dump(E,open(R_+k+'.json','w'),separators=(',',':')); print('DRAWN',k,round(time.time()-t0),'s',flush=True)
