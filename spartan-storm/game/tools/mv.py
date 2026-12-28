"""Few pictures, smooth movement.  A run of pictures becomes a handful of key pictures plus small "where did it go" maps, and the game slides one key into the next on the graphics card.
C=Clip(frames,k,loop=True)   frames: list of premultiplied BGRA pictures of one size (24 a second)
keys=C.choose(maxgap,thr)    picks the key pictures by itself: long gaps where little moves, short ones where much does
C.maps(keys)                 for every gap: (box, map A, map B) - maps are measured on the real picture halfway, in quarter pixels, one point every Q pixels"""
import cv2,numpy as np
Q=4
def feat(im): a=im[...,3:].astype(np.float32)/255; return cv2.cvtColor(np.clip(im[...,:3]+np.array((70,150,70))*(1-a),0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
class Clip:
    def __init__(s,F,loop=True):
        s.F,s.N,s.loop=F,len(F),loop; s.H,s.W=F[0].shape[:2]; s.G=[feat(q) for q in F]; s.dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.dis.setFinestScale(0); s.yy,s.xx=np.mgrid[0:s.H,0:s.W].astype(np.float32); s._st={}; s._p={}
    def i(s,k): return k%s.N if s.loop else min(s.N-1,max(0,k))
    def step(s,a,b):          # one picture to its neighbour
        key=(s.i(a),s.i(b))
        if key not in s._st:
            if len(s._st)>40: s._st.pop(next(iter(s._st)))
            s._st[key]=s.dis.calc(s.G[key[0]],s.G[key[1]],None)
        return s._st[key]
    def rm(s,im,F,k=1.): return cv2.remap(im,s.xx+F[...,0]*k,s.yy+F[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    def chain(s,a,b):
        d=1 if b>a else -1; F=np.zeros((s.H,s.W,2),np.float32)
        for q in range(abs(b-a)): f=s.step(a+d*q,a+d*(q+1)); F=F+cv2.remap(f,s.xx+F[...,0],s.yy+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return F
    def small(s,F): f=np.dstack([cv2.medianBlur(F[...,c],5) for c in(0,1)]); f=cv2.copyMakeBorder(f,0,(-s.H)%Q,0,(-s.W)%Q,cv2.BORDER_REPLICATE); h,w=f.shape[:2]; f=f.reshape(h//Q,Q,w//Q,Q,2).mean((1,3)); return np.clip(np.round(f*4),-127,127).astype(np.int8)
    def big(s,m): return cv2.resize(m.astype(np.float32)/4,(m.shape[1]*Q,m.shape[0]*Q),interpolation=cv2.INTER_LINEAR)[:s.H,:s.W]
    def pair(s,a,b):          # the two maps of a gap
        if (a,b) not in s._p: m=(a+b)//2; s._p[(a,b)]=(s.small(s.chain(m,a)),s.small(s.chain(m,b)),m)
        return s._p[(a,b)]
    def show(s,a,b,t):          # what the game will show at picture number t between the keys a and b
        MA,MB,m=s.pair(a,b); FA,FB=s.big(MA),s.big(MB); h0,h1=max(1,m-a),max(1,b-m); ka=(t-a)/h0; kb=(b-t)/h1; A=s.rm(s.F[s.i(a)],FA,ka).astype(np.float32); B=s.rm(s.F[s.i(b)],FB,kb).astype(np.float32); u=(t-a)/(b-a); um=(m-a)/(b-a); w=np.clip((u-um)/.20+.5,0,1); w=w*w*(3-2*w); return A*(1-w)+B*w
    def error(s,a,b):          # the worst place over a gap: colour difference over a patch the eye would notice
        e=0
        for t in range(a+1,b):
            d=np.abs(s.show(a,b,t)-s.F[s.i(t)].astype(np.float32)).max(-1); e=max(e,float(cv2.blur(d,(11,11)).max()))
        return e
    def choose(s,gaps=(12,10,8,6,5,4,3,2),thr=60.,first=0,end=None,verbose=True):
        end=s.N if end is None else end; K=[first]; k=first
        while k<end:
            for g in gaps:
                g=min(g,end-k)
                if g<=1: break
                e=s.error(k,k+g)
                if e<thr: break
                g=1
            k+=max(1,g); K.append(k); s._p={q:v for q,v in s._p.items() if q[1]>=k-1 or q in [(x,y) for x,y in zip(K,K[1:])]}
        if verbose: print('keys',len(K)-1,'of',end-first,K,flush=True)
        return K
