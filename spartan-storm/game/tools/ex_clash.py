"""Both knights leap in and clash swords (big win, total win), each knight by himself, as key pictures with movement maps (mv.py). His way through the air is taken out first and given back by the game, so it is smooth at any speed.
cd ../blender && python3 ../game/tools/ex_clash.py <out dir> <pixels per film pixel> <map step>
c_b / c_g: pictures, flow_c_b / flow_c_g: maps, clash.json: where he is in every film picture (film pixels from 960,540), what else the show needs"""
import sys,os,json,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from clip import cells
OUT,K,QQ=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); sys.argv=['x']
import film as F,cv2,numpy as np,winclash as WC,mv; from pack import Atlas,cut
mv.Q=QQ; C=WC.WinClash('day'); N=WC.N_; Z=WC.Z_*K; J=C.J; HH,WW=1242,2208
def seg(p,q,X,Y): p,q=np.array(p,float),np.array(q,float); d=q-p; l=d@d; t=np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/l,0,1); return np.hypot(X-p[0]-t*d[0],Y-p[1]-t*d[1])
def layers(i):          # full size premultiplied pictures of the black and of the gold one, fire of their eyes and blade included
    p=WC.D_+'c_%03d_i.png'%i; q=F.load(p); E=WC.eyemask(p); L=C.pics(i); C._f.clear(); out={}
    if len(L)==2:
        for who,x0,y0,im,em,ey in L: o=np.zeros((HH,WW,4),np.uint8); o[y0:y0+im.shape[0],x0:x0+im.shape[1]]=im; out[who]=o
    else:          # blades crossed: whoever's blade is nearer gets the point, the rest goes by sides
        yy,xx=np.mgrid[0:HH,0:WW].astype(np.float32); j=J[i]; b=seg(j['hb'],j['tb'],xx,yy); g=seg(j['hg'],j['tg'],xx,yy); m=np.where((g<46)&(g<=b),0,np.where((b<46)&(b<g),1,xx<1104)).astype(np.uint8)[...,None]; out['b']=q*m; out['g']=q*(1-m)
    r={}
    for who,im in out.items():
        em=F.ember(im) if who=='b' else None; ey=cv2.resize(cv2.multiply(E,(im[...,3]>0).astype(np.uint8)),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA) if who=='g' and E is not None else None; c=[]
        for v in(0,255):
            o=np.full((int(HH*Z)+1,int(WW*Z)+1,3),v,np.uint8); W0,H0=F.W,F.H; F.W,F.H=o.shape[1],o.shape[0]; WC.W,WC.H=F.W,F.H; F.paste(o,cv2.GaussianBlur(im,(0,0),.42/Z) if Z<.8 else im,[[Z,0,0],[0,Z,0]]); WC.fire(o,em,np.array([[Z,0,0],[0,Z,0]]),.9); WC.fire(o,ey,np.array([[Z,0,0],[0,Z,0]]),.45,F.GFIRE); F.W,F.H=W0,H0; WC.W,WC.H=W0,H0; c.append(o.astype(np.int16))
        a=np.clip(np.maximum(255-(c[1]-c[0]).min(-1),c[0].max(-1)),0,255); r[who]=np.dstack([c[0],a]).astype(np.uint8)
    return r
FR={'b':[],'g':[]}
for i in range(N):
    r=layers(i)
    for w in 'bg':
        im=r[w]; x0,y0,x1,y1=cut(im,5); q=im[y0:y1,x0:x1]; a=q[...,3].astype(np.float32); s=a.sum(); a[:, :]=np.minimum(a,255); cx=x0+(a.sum(0)*np.arange(a.shape[1])).sum()/s; cy=y0+(a.sum(1)*np.arange(a.shape[0])).sum()/s; FR[w].append((q.copy(),x0,y0,cx,cy))
    if i%12==0: print(i,flush=True)
KEYS=dict(b=[0,3,6,9,12,14,16,17,18,19,20,21,22,24,26,28,30,31,33,36,40,45,52,60],g=[0,3,6,9,12,14,16,17,18,19,20,21,22,24,26,28,30,31,33,36,40,45,52,60]); R=dict(k=K,n=N,hit=WC.HIT,stop=WC.STOP,off=WC.OFF,land=WC.LAND,dur=WC.DUR,cross=[round(v,1) for v in C.cross()],feet=[[round(960+(J[i][q][0]-1104)*WC.Z_),round((1132.8-J[i][q][1])/130,3)] for i in sorted(J) for q in('black','gold')])
for w in 'bg':
    L=FR[w]; sm=lambda a:np.convolve(np.pad(a,1,mode='edge'),[.25,.5,.25],'valid'); X=sm(np.array([l[3] for l in L])); Y=sm(np.array([l[4] for l in L]))
    x0=min(l[1]-x for l,x in zip(L,X)); x1=max(l[1]+l[0].shape[1]-x for l,x in zip(L,X)); y0=min(l[2]-y for l,y in zip(L,Y)); y1=max(l[2]+l[0].shape[0]-y for l,y in zip(L,Y)); x0,y0=math.floor(x0)-2,math.floor(y0)-2; w_=int(math.ceil((x1-x0+3)/QQ))*QQ; h_=int(math.ceil((y1-y0+3)/QQ))*QQ; P=[]
    for (q,a,b,_,_),x,y in zip(L,X,Y): o=np.zeros((h_,w_,4),np.uint8); o=cv2.warpAffine(q,np.float32([[1,0,a-x-x0],[0,1,b-y-y0]]),(w_,h_),flags=cv2.INTER_LINEAR); P.append(o)
    FR[w]=None; c=mv.Clip(P,False); lim=lambda a,b:c.error(a,b); K_=[0]
    while K_[-1]<N-1:
        k=K_[-1]; g=next((g for g in(8,6,5,4,3,2) if k+g<=N-1 and (k>=34 or g<=4) and lim(k,k+g)<(118 if k<34 else 95)),1); K_.append(k+g); c._p.clear()
    print(w,'keys',K_,flush=True); A=Atlas('c_'+w,K,2048); pr=list(zip(K_,K_[1:])); fw,fh=w_//QQ,h_//QQ; cols=max(1,min(len(pr),1020//fw)); rows=math.ceil(len(pr)/cols); FL=np.full((rows*fh*2,cols*fw,3),128,np.uint8); mu=2          # maps in half pixels: he moves far
    for k in K_: A.add('p',P[k],0,0,seq=0,th=4)
    for i,(a,b) in enumerate(pr):
        if b-a<2: continue
        m=(a+b)//2; fx,fy=i%cols*fw,i//cols*fh*2
        for j,k in enumerate((a,b)):
            f=c.chain(m,k); f=np.dstack([cv2.medianBlur(f[...,d],5) for d in(0,1)]).reshape(h_//QQ,QQ,w_//QQ,QQ,2).mean((1,3)); s=np.clip(np.round(f*mu),-127,127).astype(np.int16)+128; FL[fy+j*fh:fy+j*fh+fh,fx:fx+fw,2]=s[...,0]; FL[fy+j*fh:fy+j*fh+fh,fx:fx+fw,1]=s[...,1]
    q=A.save(OUT); os.remove(OUT+'/c_%s.json'%w); cv2.imwrite(OUT+'/flow_c_%s.png'%w,FL,[cv2.IMWRITE_PNG_COMPRESSION,1]); R[w]=dict(N=N,loop=False,keys=K_,w=w_,h=h_,ax=-x0,ay=-y0,pages=q['p'],pics=q['s']['p'],fw=fw,fh=fh,cols=cols,fpage=[FL.shape[1],FL.shape[0]],q=QQ,k=K,mu=mu,cells=cells(P),x=[round(float((x/Z-1104)*WC.Z_),1) for x in X],y=[round(float((y/Z-621)*WC.Z_),1) for y in Y]); print(w,w_,h_,'keys',len(K_),'maps',FL.shape,flush=True)
json.dump(R,open(OUT+'/clash.json','w'),separators=(',',':'))
