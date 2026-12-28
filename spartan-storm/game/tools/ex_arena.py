"""One arena as a still, plus everything in it that moves as a few key pictures with movement maps (mv.py).
cd ../blender && python3 ../game/tools/ex_arena.py <day|night|flood|free> <out dir> <scale of the moving parts, .7 or .5> [plate scale .9]
<mode>_l/_c/_r.png  the still in three upright strips (a phone held upright loads only the middle one), clear where the sky shows
<mode>_mv.png + flow_<mode>.png  8 key pictures of crowd, fires and banners, and where every point goes in between
<mode>_plate.png    the dark panel of the board with the blurred arena in it"""
import sys,os,math,json; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
MODE,OUT,SC=sys.argv[1],sys.argv[2],float(sys.argv[3]); PS=float(sys.argv[4]) if len(sys.argv)>4 else .9; sys.argv=['x']
import film as F,cv2,numpy as np,subprocess; from pack import straight,Atlas; from mv import Clip,Q
os.makedirs(OUT,exist_ok=True); W,H=1920,1080; N=48; TV='../tv/'
def save(n,im): cv2.imwrite(OUT+'/'+n,im,[cv2.IMWRITE_PNG_COMPRESSION,1])
yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32)
class Day:
    TINT=None; parts=[(121,600,118,112),(1683,598,118,114),(662,628,88,96),(1172,628,88,96),(449,655,182,162),(1340,651,144,170)]          # fires, banners (with the shadow one of them throws)
    def __init__(s):
        top=cv2.imread(TV+'fgtop.png'); cut=np.load(TV+'cut.npy').astype(np.float32); s.TH=int(np.where(cut.min(1)<.995)[0].max())+3; s.top=top[:s.TH]; s.cov=np.clip(cut[:s.TH]*255+.5,0,255).astype(np.uint8); g=np.zeros((H//4,W//4),np.float32)
        for x,y,k in F.FIRES: d=np.hypot((xx*4-x)/1.05,yy*4-y+20)/(250*k); m=np.clip(1-d,0,1)**1.7; m[int(870/4):]=0; g+=m*.62
        s.G=cv2.resize(cv2.merge([(g*v) for v in(14,50,92)]),(W,H),interpolation=cv2.INTER_LINEAR)/110+1
    def light(s,o): return np.clip(o.astype(np.float32)*s.G+.5,0,255).astype(np.uint8)
    def pic(s,k):          # the whole arena at picture k; premultiplied, clear where the sky is
        o=s.light(cv2.imread(TV+'s_%03d.png'%k)); a=np.full((H,W),255,np.uint8); a[:s.TH]=s.cov; o[:s.TH]=s.light(np.vstack([s.top,np.zeros((H-s.TH,W,3),np.uint8)]))[:s.TH] if k==0 else o[:s.TH]; return np.dstack([o,a])
    def seen(s): return F.Arena().frame(0.)          # as the film shows it (for the panel of the board)
    def sky(s):
        import tv_comp2 as T; w=2496; sk=cv2.GaussianBlur((T.skyplate(TV+'m_sky.png',W)*255).astype(np.uint8),(0,0),1.2); al=cv2.GaussianBlur(cv2.resize(cv2.imread(TV+'m_sky.png',-1)[...,3],(w,H),interpolation=cv2.INTER_AREA),(0,0),1.2); A=Atlas('day_sky',.8,1024)
        for n,(x0,y0,x1,y1) in dict(cloud0=(680,0,1346,150),cloud1=(1440,0,2024,166),cloud2=(1228,180,1560,294)).items():
            a=al[y0:y1,x0:x1]; nn,LB,ST,_=cv2.connectedComponentsWithStats((a>0).astype(np.uint8)); a=np.where(np.isin(LB,[i for i in range(1,nn) if ST[i,4]>2500]),a,0).astype(np.uint8) # no corner of the next cloud
            m=(a>250).astype(np.uint8); c=sk[y0:y1,x0:x1].copy(); near=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.where(m>0); lut=np.zeros((near.max()+1,2),int); lut[near[ys,xs]]=np.stack([ys,xs],1); q=lut[near]; c=c[q[...,0],q[...,1]]          # the cloud's own colour right out to its edge, no sky in it
            im=np.dstack([cv2.multiply(c,cv2.merge([a]*3),scale=1/255),a]); im=cv2.resize(im,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA); A.add(n,im,im.shape[1]/2,0)
        fr=(al[:s.TH]<2)&(cv2.erode((al[:s.TH]<2).astype(np.uint8),np.ones((9,9)))>0); g=np.stack([np.median(sk[y][fr[y]],0) if fr[y].any() else sk[y,0] for y in range(s.TH)]); im=np.dstack([np.repeat(g[:,None].astype(np.uint8),8,1),np.full((s.TH,8),255,np.uint8)]); A.add('grad',im,0,0); A.extra['h']=s.TH; A.save(OUT)
def modes():
    if MODE=='day': return Day()
    if MODE=='free': import arena_free; return arena_free.Free()
    import arenas; return arenas.get(MODE)
M=modes(); P0=M.pic(0)
for n,a,b in(('l',0,584),('c',584,1336),('r',1336,1920)): save('%s_%s.png'%(MODE,n),straight(P0[:,a:b]))
if MODE=='day': M.sky()
elif hasattr(M,'sky'): M.sky(OUT)
if hasattr(M,'extra'): M.extra(OUT,SC/.7 if SC>.6 else .72,SC<.6)
# ------------------------------------------------------------------ the panel of the board
o=[]
for v in(0,255): cv2.imwrite(F.TMPB,np.full((H,W,3),v,np.uint8)); subprocess.run(['python3','mock3.py',F.TMPB,F.TMPO,'empty'],check=True); o.append(cv2.imread(F.TMPO).astype(np.int16))
pm=F.place(np.clip(o[1]-o[0],0,255).astype(np.uint8),255); pl=F.place(o[0].astype(np.uint8)); pl=M.tintplate(pl) if hasattr(M,'tintplate') else pl; q=F.putboard(M.seen(),pl,pm); x0,y0,x1,y1=[v*F.BS+t for v,t in((434,F.BTX),(70,F.BTY),(1486,F.BTX),(950,F.BTY))]; w,h=int(round((x1-x0)*PS)),int(round((y1-y0)*PS)); q=cv2.warpAffine(q,np.float32([[PS,0,-x0*PS],[0,PS,-y0*PS]]),(w,h),flags=cv2.INTER_AREA if PS<1 else cv2.INTER_LINEAR); save(MODE+'_plate.png',q); os.remove(F.TMPB); os.remove(F.TMPO)
# ------------------------------------------------------------------ what moves, all on one sheet: the crowd's curve straightened (two halves), under it fires and banners
WB,HB=int(1920*SC)//8*8,int(158*SC)//4*4; ov=8; half=WB//2+ov; u=((np.arange(WB)+.5)/WB*2-1).astype(np.float32); TOP=np.array([18,0,-110.8,0,490.5]); BOT=np.array([-24.6,0,-23.5,0,621.]); v=((np.arange(HB)+.5)/HB)[:,None].astype(np.float32); my=(np.polyval(TOP,u)[None]*(1-v)+np.polyval(BOT,u)[None]*v).astype(np.float32)-.5; mx=np.repeat(((np.arange(WB)+.5)/WB*W-.5).astype(np.float32)[None],HB,0); gt=4; R=[]; x=0; y=2*(HB+gt); rh=0
for a,b,w,h in M.parts:
    ww,hh=int(round(w*SC)),int(round(h*SC))
    if x+ww>half: x=0; y+=rh+gt; rh=0
    R.append((x,y,ww,hh,a,b,w,h)); x+=ww+gt; rh=max(rh,hh)
SW,SH=(half+3)//4*4,(y+rh+3)//4*4
def sheet(k):
    im=M.pic(k)[...,:3]; b=cv2.GaussianBlur(im,(0,0),.42/SC) if SC<.9 else im; s=np.zeros((SH,SW,4),np.uint8); q=cv2.remap(b,mx,my,cv2.INTER_LINEAR); s[:HB,:half,:3]=q[:,:half]; s[HB+gt:2*HB+gt,:half,:3]=q[:,WB-half:]; s[:HB,:half,3]=s[HB+gt:2*HB+gt,:half,3]=255
    for x,y,ww,hh,a,c,w,h in R: s[y:y+hh,x:x+ww,:3]=cv2.resize(b[c:c+h,a:a+w],(ww,hh),interpolation=cv2.INTER_AREA); s[y:y+hh,x:x+ww,3]=255
    return s
FR=[sheet(k) for k in range(N)]; C=Clip(FR,True); gap=6; KEYS=list(range(0,N,gap)); cols=4; pw,ph=SW+4,SH+4; K=np.zeros((ph*math.ceil(len(KEYS)/cols),pw*cols,4),np.uint8); fw,fh=SW//Q,SH//Q; FL=np.full((fh*2*math.ceil(len(KEYS)/cols),fw*cols,3),128,np.uint8)
for i,k in enumerate(KEYS):
    x,y=i%cols*pw+2,i//cols*ph+2; K[y:y+SH,x:x+SW]=FR[k]; MA,MB,_=C.pair(k,k+gap); fx,fy=i%cols*fw,i//cols*fh*2
    for j,m in enumerate((MA,MB)): FL[fy+j*fh:fy+j*fh+fh,fx:fx+fw,2]=m[...,0].astype(np.int16)+128; FL[fy+j*fh:fy+j*fh+fh,fx:fx+fw,1]=m[...,1].astype(np.int16)+128
save(MODE+'_mv.png',K); save('flow_%s.png'%MODE,FL)
json.dump(dict(N=N,gap=gap,keys=len(KEYS),cols=cols,sheet=[SW,SH],cell=[pw,ph],page=[K.shape[1],K.shape[0]],flow=[FL.shape[1],FL.shape[0]],q=Q,band=dict(w=WB,h=HB,half=half,gap=gt,top=TOP.tolist(),bot=BOT.tolist()),parts=[list(r) for r in R],th=getattr(M,'TH',0),fires=[list(f) for f in getattr(M,'fires',F.FIRES)]),open(OUT+'/%s_mv.json'%MODE,'w'),separators=(',',':')); print(MODE,'sheet',SW,SH,'keys',K.shape,'%.1f MB'%(K.shape[0]*K.shape[1]*4/1048576),'maps',FL.shape,'%.1f MB'%(FL.shape[0]*FL.shape[1]*4/1048576))
