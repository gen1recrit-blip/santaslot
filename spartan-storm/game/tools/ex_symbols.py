"""Symbols and their winning moves.  cd ../blender && python3 ../game/tools/ex_symbols.py <out dir> <px per board unit still> <px per board unit moving> [only these kinds]
Everything is drawn by the film's own code on black and on white, so the game shows exactly what the film shows."""
import sys,os,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT,KS,KM=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else None; sys.argv=['x']
import film,spinfilm as S,cv2,numpy as np,drops as DP
from pack import Atlas
W,H=1920,1080; FPS=24
def scale(k): film.BS=S.BS=k; film.BTX=S.BTX=film.BTY=S.BTY=0.; film.space(True)
def matte(draw,x0,y0,x1,y1):          # draws on black and on white: what is left is the picture with its alpha
    a=np.zeros((H,W,3),np.uint8); b=np.full((H,W,3),255,np.uint8); film.space(True); draw(a); film.space(True); draw(b); a=a[y0:y1,x0:x1].astype(np.int16); b=b[y0:y1,x0:x1].astype(np.int16); al=255-(b-a).min(-1); al=np.clip(np.maximum(al,a.max(-1)),0,255); return np.dstack([a,al]).astype(np.uint8)
PAY=['helmet','shield','sword','trident','cup','jug','horn','torch','shackles']
# ------------------------------------------------------------------ stills: the picture with its little shadow, sharp and twice drawn out along the fall
def still(kind,k):
    im=cv2.imread('../renders/tv_%s_f.png'%kind,-1); a=im[...,3:].astype(np.float32)/255; im=np.dstack([im[...,:3]*a,im[...,3]]).astype(np.float32); n=int(round(163.8*k)); im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA); m=int(round(30*k)); q=np.zeros((n+2*m,n+2*m,4),np.float32); d=int(round(4.83*k)); q[m+d:m+d+n,m+d:m+d+n,3]=im[...,3]*.36; r=q[m:m+n,m:m+n]; r[:]=im+r*(1-im[...,3:]/255); return np.clip(q+.5,0,255).astype(np.uint8)
A=Atlas('sym',KS)
for k in PAY+['wild','gate','challenger']:
    q=still(k,KS); A.add(k,q)
    for n,u in((1,9.8),(2,19.)): b=max(3,int(round(u*KS))|1); A.add('%s_%d'%(k,n),cv2.blur(q,(1,b)))
# his health: the frame and one red mark
scale(KS)
def hpback(o): c=film.c; bx,by,bw=480-41,270,82; c.set_source_rgb(.09,.05,.08); c.rectangle(bx-4,by-4,bw+8,19); c.fill(); c.set_source_rgb(.72,.50,.22); c.set_line_width(2); c.rectangle(bx-3,by-3,bw+6,17); c.stroke(); [(c.set_source_rgb(.26,.13,.16),c.rectangle(bx+i*42,by,40,11),c.fill()) for i in range(2)]; film.flush(o,bx-8,by-8,bx+bw+8,by+22)
def hpfill(o): c=film.c; c.set_source_rgb(.93,.20,.14); c.rectangle(440,270,40,11); c.fill(); c.set_source_rgb(1,.50,.36); c.rectangle(440,270,40,3.5); c.fill(); film.flush(o,436,266,484,285)
x,y=int(400*KS),int(240*KS); A.add('hpback',matte(hpback,x,y,x+int(170*KS),y+int(80*KS)),480*KS-x,270*KS-y); A.add('hpfill',matte(hpfill,x,y,x+int(170*KS),y+int(80*KS)),440*KS-x,270*KS-y)
A.save(OUT)
# ------------------------------------------------------------------ the winning moves, 24 pictures a second, 1.1 s; and how they look when it is over (that is what gets knocked off the board)
scale(KM); M=Atlas('win',KM); cx,cy=960/KM,540/KM; R=int(330*KM); x0,x1,y0,y1=960-R,960+R,max(0,540-R),min(H,540+R); g0=S.gold; h0,ad=S.halo,None
for k in PAY+['wild']:
    if ONLY and k not in ONLY: continue
    S.gold=lambda *a,**q:None; S.halo=lambda *a,**q:None; S.mvload(k); f,fk,pre=S.MVX[k]
    if k=='torch': f.__globals__['add']=lambda *a,**q:None; f.__globals__['ringfx']=lambda *a,**q:None          # its glow is one soft picture the game adds itself
    n=int(1.1*FPS+1e-6)+1; area=0
    for i in range(n):
        s=i/FPS; q=matte(lambda o:S.win3d(o,k,cx,cy,s,1.1),x0,y0,x1,y1); M.add('w_'+k,q,960-x0,540-y0,i,th=8)
    im,z=S.MVF[k][0][36],S.MVF[k][1]; z=z*KM; q=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR); M.add('l_'+k,q); L=[o for o in M.I if o['n']=='w_'+k]; print(k,n,'pictures, mean area',int(np.mean([o['im'].shape[0]*o['im'].shape[1] for o in L])),'biggest',max((o['im'].shape for o in L),key=lambda s:s[0]*s[1]),flush=True); S.MVF.pop(k)
if not ONLY or 'challenger' in ONLY:          # beaten: he turns to gold and becomes the wild
    S.gold=lambda *a,**q:None; n=int(1.62/1.2*FPS)+1
    for i in range(n): M.add('become',matte(lambda o:S.become(o,cx,cy,min(1.62,i/FPS*1.2),0.),x0,y0,x1,y1),960-x0,540-y0,i,th=8)
    L=[o for o in M.I if o['n']=='become']; print('become',n,int(np.mean([o['im'].shape[0]*o['im'].shape[1] for o in L])),max((o['im'].shape for o in L),key=lambda s:s[0]*s[1]))
M.save(OUT)
