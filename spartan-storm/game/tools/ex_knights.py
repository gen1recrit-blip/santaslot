"""The two knights as a few key pictures with movement maps (mv.py): their standing loops, his sword coming down, the gold knight's cut.
cd ../blender && python3 ../game/tools/ex_knights.py <out dir> <pixels per screen pixel> <map step> [only: b,s,g,k]
k_*.png the pictures, flow_k_*.png the maps, knights.json what is where. A clip's own place (ax,ay) is the ground between his feet."""
import sys,os,json,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT,Z,QQ=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else None; sys.argv=['x']
import film as F,cv2,numpy as np,mv; from clip import cells; from pack import Atlas,cut
mv.Q=QQ; FT=F.FT
def matte(draw,w,h):          # glow and all, from black and from white
    r=[]
    for v in(0,255): o=np.full((F.H,F.W,3),v,np.uint8); draw(o); r.append(o[:h,:w].astype(np.int16))
    a=np.clip(np.maximum(255-(r[1]-r[0]).min(-1),r[0].max(-1)),0,255); return np.dstack([r[0],a]).astype(np.uint8)
def black(p):
    im=F.load(p); e=F.ember(im); return matte(lambda o:(F.paste(o,im,[[1,0,60],[0,1,20]]),F.glow(o,e,60,20,4.,.80)),640,900)
def gold(p,w=640,h=900,x=60,y=20):
    im=F.load(p); e=F.eyef(p); return matte(lambda o:(F.paste(o,im,[[1,0,x],[0,1,y]]),F.glow(o,e,x,y,4.,.34,F.GFIRE)),w,h)
# name: pictures, does it go round, the key pictures, the ground between his feet in the picture
CL=dict(b=lambda:([black(FT+('ic' if 54<=k<89 else 'ib')+'_%03d_i.png'%k) for k in range(96)],True,list(range(0,96,8)),(320,820)),
    s=lambda:([black(FT+'ib_%03d_i.png'%k) for k in range(48,96)],False,[0,6,10,14,18,20,21,22,23,25,28,32,37,42,47],(320,820)),
    g=lambda:([gold(FT+'ig_%03d_i.png'%k) for k in range(96)],True,[0,8,16,24,32,40,48,54,59,64,69,75,82,89],(320,820)),
    k=lambda:([gold(FT+'a_strike_%03d_i.png'%k,1140,1040,30,10) for k in range(32)],False,[0,3,6,8,9,10,12,16,20,23,26,29,31],(570,990)))
J={}; 
for n,f in CL.items():
    if ONLY and n not in ONLY: continue
    FR,loop,K,(ax,ay)=f(); bx=[cut(q,5) for q in FR]; x0=min(b[0] for b in bx)-3; y0=min(b[1] for b in bx)-3; x1=max(b[2] for b in bx)+3; y1=max(b[3] for b in bx)+3; x0,y0=max(0,x0),max(0,y0); w=int(math.ceil((x1-x0)*Z/QQ))*QQ; h=int(math.ceil((y1-y0)*Z/QQ))*QQ; M=np.float32([[Z,0,-x0*Z],[0,Z,-y0*Z]])
    FR=[cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.42/Z) if Z<.8 else q,M,(w,h),flags=cv2.INTER_LINEAR) for q in FR]; C=mv.Clip(FR,loop); N=len(FR); A=Atlas('k_'+n,Z,2048); P=list(zip(K,K[1:]+([N] if loop else []))); fw,fh=w//QQ,h//QQ; cols=max(1,min(len(P),1020//fw)); rows=math.ceil(len(P)/cols); FL=np.full((rows*fh*2,cols*fw,3),128,np.uint8); worst=0
    for k in K: A.add('p',FR[k],0,0,seq=0,th=4)
    for i,(a,b) in enumerate(P):
        if b-a<2: continue
        MA,MB,_=C.pair(a,b); x,y=i%cols*fw,i//cols*fh*2
        for j,m in enumerate((MA,MB)): FL[y+j*fh:y+j*fh+fh,x:x+fw,2]=m[...,0].astype(np.int16)+128; FL[y+j*fh:y+j*fh+fh,x:x+fw,1]=m[...,1].astype(np.int16)+128
        m=(a+b)//2; worst=max(worst,C.error(a,b)) if b-a<=6 else worst; C._p.clear()
    q=A.save(OUT); cv2.imwrite(OUT+'/flow_k_%s.png'%n,FL,[cv2.IMWRITE_PNG_COMPRESSION,1]); J[n]=dict(N=N,loop=loop,keys=K,w=w,h=h,ax=round((ax-x0)*Z,2),ay=round((ay-y0)*Z,2),pages=q['p'],pics=q['s']['p'],fw=fw,fh=fh,cols=cols,fpage=[FL.shape[1],FL.shape[0]],q=QQ,k=Z,cells=cells(FR)); print(n,'box',w,h,'keys',len(K),'maps',FL.shape,'%.1f MB'%(FL.shape[0]*FL.shape[1]*4/1048576),'worst',round(worst),flush=True); os.remove(OUT+'/k_%s.json'%n); del FR,C
p=OUT+'/knights.json'; old=json.load(open(p)) if os.path.exists(p) else {}; old.update(J); json.dump(old,open(p,'w'),separators=(',',':'))
