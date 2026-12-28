"""MAX WIN, the storm (bigwins.Storm), as a film for the game: only its night side, because the game itself draws what the night rolls over.
cd ../blender && python3 ../game_m/tools/storm_film.py still <wide|port> <out.jpg> w,w,...   |   film <wide|port> <out.mp4> <from> <to>
wide: 1920x1080 as in the film.  port: 1240x2680, for upright phones: the same men, monument and bolts, the arena 1.6 times as large behind them, more storm above and more sand below
The arena behind them moves 12 times a second instead of 24 and the slow drift of the camera is left out: half the size, and nobody sees it"""
import sys,os,json; sys.path.insert(0,os.getcwd()); A_=sys.argv[1:]; sys.argv=['x']
import bigwins as B; from bigwins import *; from bigwins import _sm
import subprocess
FP=24; END=10.9; PW,PH,PY,PZ=1240,2680,960,1.6          # the port picture; the film's top edge in it; how much larger the arena is
class S2(Storm):
    port=False
    def back(s,w):          # the arena in the storm, with the camera that looks up as they leap
        n=s.night(math.floor(w*12+1e-6)/12); z=1+.050*_sm((w-R1)/1.6); D=s.tilt(w); n=cv2.warpAffine(n,np.float32([[z,0,960*(1-z)],[0,z,470*(1-z)+D]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if D>1:
            gl=s.lights(w); up_=100*(1-st(D/40.)); n[:int(D)]=s.sk.bg[0,0]
            for k,y0,off in(('m',D-70,420),('f',D-62,260),('m',D-150,900),('f',D-160,1300)):
                y0=int(y0-up_); r0=max(0,-y0)
                if y0+250<=0: continue
                T_=np.zeros((250,W,3),np.uint8); q=n[max(0,y0):y0+250]; T_[r0:r0+len(q)]=q; s.sk.lay(T_,k,w*24+off,gl); n[max(0,y0):y0+250]=T_[r0:r0+len(q)]
        return n
    def big(s,w):          # the same for an upright phone: PW x PH
        n=s.back(w); gy=GY; top=int(round(PY+gy-gy*PZ)); q=cv2.warpAffine(n,np.float32([[PZ,0,PW/2-960*PZ],[0,PZ,top]]),(PW,PH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); y1=int(top+1080*PZ)
        f=(n[1060:1078,60:160].reshape(-1,3).mean(0)+n[1060:1078,1760:1860].reshape(-1,3).mean(0))/2; g=np.linspace(0,1,PH-y1+240)[:,None]; flat=(f*(1-.22*g))[:,None,:]; k=np.clip(np.linspace(0,1,240),0,1); k=(k*k*(3-2*k))[:,None,None]; q[y1:]=np.clip(flat[240:]+s.grain[:PH-y1],0,255).astype(np.uint8); q[y1-240:y1]=(q[y1-240:y1]*(1-k)+flat[:240]*k).astype(np.uint8)
        k_=tuple((np.array(s.sand[0])*[0.9,.9,.9]+np.array(s.sand[1]))/2); r=random.Random(5)          # a few flat cracks, as in the sand of the arena
        for i in range(9): x=r.uniform(-60,PW-160); y=y1-H*0+r.uniform(30,PH-y1-60); L_=r.uniform(120,330); c.save(); c.translate(0,-(PH-H)); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(r.uniform(3.,4.6)); c.set_source_rgb(*k_); c.new_path(); c.move_to(x,y); c.curve_to(x+L_*.3,y+r.uniform(-9,9),x+L_*.6,y+r.uniform(-9,9),x+L_,y+r.uniform(-6,6)); c.stroke(); c.restore()
        T_=np.zeros((H,W,3),np.uint8); T_[:,:PW]=q[PH-H:]; flush(T_); q[PH-H:]=T_[:,:PW]
        if top>-30:          # more of the storm over it: bank over bank, each hides the foot of the one behind it
            h=top+30; X0=(W-PW)//2; T_=np.zeros((h+300,W,3),np.uint8); T_[:]=s.sk.bg[0,0]; T_[h:,X0:X0+PW]=q[h:h+300]; gl=s.lights(w)
            for k_,y0,off in(('m',h-60,420),('f',h-150,260),('b',h-230,300),('m',h-290,900),('f',h-400,1300),('m',h-520,200),('f',h-620,700),('m',h-740,1200),('f',h-840,400),('m',h-960,800),('f',h-1060,100)):
                if y0+250<=0: continue
                r0=max(0,-y0); X_=np.zeros((250,W,3),np.uint8); v=T_[max(0,y0):y0+250]; X_[r0:r0+len(v)]=v; s.sk.lay(X_,k_,w*24+off,gl); T_[max(0,y0):y0+250]=X_[r0:r0+len(v)]
            q[:h+300]=T_[:,X0:X0+PW]
        return q
    def pic(s,w):
        big=s.big(w) if s.port else None; X0=960-PW//2
        if s.port: o=np.zeros((H,W,3),np.uint8); o[:,X0:X0+PW]=big[PY:PY+H]
        else: o=s.back(w)
        sh=0.; s.men(o,w,True); CAM=s.cam(w); gy=lambda x:(CAM@np.array([x,GY,1.]))[:2]
        for t0,xs,bg in((WL+OFF,(XB+60,GX-60),.40),(WDN,(960-330,960+330),.62)):
            u=(w-t0)/.55
            if 0<u<1: [heap(o,*gy(x),bg,u,3+j,s.sand) for j,x in enumerate(xs)]
        X,Y=s.crossing(w); s.monument(o,w)
        for t0,bg in((RISE[0]+.02,.46),(RISE[0]+.38,.34),(RISE[1]-.02,.60)):
            u=(w-t0)/.60
            if 0<u<1: [heap(o,960+sg*(648 if t0>RISE[0]+.1 else 560),1052,bg,u,11+j,s.sand) for j,sg in enumerate((-1,1))]
        if s.port:          # the bolt comes from the top of the taller picture
            for h in HITS:
                f=int((w-h)*24+1e-6)
                if not 0<=f<8: continue
                k=HITS.index(h); wd=(34,72,62,30,50,36,17,7)[f]*(1.22 if k==0 else 1.); mir=-1 if k%2 else 1; A=[(92,-208),(26,-134),(70,-110),(-22,-50),(16,-42),(2,4)] if f<4 else [(60,-208),(110,-150),(8,-112),(48,-84),(-30,-34),(2,4)]; ky=(Y+46)/214.; tx,ty=X+mir*A[0][0],Y+A[0][1]*ky; ups=[(tx-mir*60,ty-PY-60),(tx+mir*46,ty-PY*.72),(tx-mir*30,ty-PY*.66),(tx+mir*70,ty-PY*.34),(tx+mir*8,ty-PY*.28)]
                P=ups+[(X+mir*x,Y+y*ky) for x,y in A]; P=P[:8] if f==0 else P; r=random.Random(12+k*5+(f>=4)); br=[(s.FL.zz(r,P[6],(P[6][0]-245,P[6][1]+(70 if k==0 else 50)),14,4),.34),(s.FL.zz(r,P[7],(P[7][0]+252,P[7][1]+(64 if k==0 else 46)),14,4),.34)] if f in(1,2,4) else []
                zig([P]+br,wd,3.2); flush(o); T_=np.zeros((H,W,3),np.uint8); T_[:PY,X0:X0+PW]=big[:PY]; zig([[(x,y+PY) for x,y in P]]+[([(x,y+PY) for x,y in b_],v) for b_,v in br],wd,3.2); flush(T_); big[:PY]=T_[:PY,X0:X0+PW]
        else:
            for h in HITS: s.bolt(o,w,h,X,Y)
        s.small(o,w,X,Y); s.crackle(o,w,X,Y); gain=None
        for h in HITS:
            d=w-h
            if 0<=d<.5: star(o,X,Y,(100 if h==HITS[0] else 84),min(.99,d/.5),12); sparks(o,d,[(X,Y,0,tw)],int(h*7),46 if h==HITS[0] else 30,(240,900),.5,((.80,.90,1.),(1,1,1)))
            if 0<=d<.14: k=(1-d/.14)*(1. if h==HITS[0] else .75); gain=((1+.52*k,1+.42*k,1+.32*k),(30*k,22*k,14*k))
            if d>=0: sh+=(24 if h in HITS[:2] else 13)*math.exp(-d*8)
        if gain: o=s.FL.gain(o,*gain); big=s.FL.gain(big,*gain) if s.port else None
        s.words(o,w)
        if 0<=w-NUM<.5: sparks(o,w-NUM,[(960+sx*410*u,YBR+70+sy*78*v,*((-.5,.5) if sx>0 else (math.pi-.5,math.pi+.5))) for sx in(-1,1) for u,sy,v in((1,-1,1),(1,1,1),(1,1,0))],31,36)
        for t0,am in((WDN,15),(RISE[1],13),(MWT,5)): d=w-t0; sh+=am*math.exp(-d*8) if d>=0 else 0
        if RISE[0]<w<RISE[1]: sh+=3.2
        t=s.t0+w
        if s.port: big[PY:PY+H]=o[:,X0:X0+PW]; o=big
        if sh>.4: o=cv2.warpAffine(o,np.float32([[1,0,sh*math.sin(t*97)],[0,1,sh*math.cos(t*83)]]),(o.shape[1],o.shape[0]),borderMode=cv2.BORDER_REPLICATE)
        return o
def make(kind): s=S2(28.30+0,None,1011.,1240.,50000,None,None); s.port=kind=='port'; s.grain=np.zeros((PH,1,1)); return s
if __name__=='__main__':
    import time; s=make(A_[1]); w_,h_=(PW,PH) if s.port else (W,H)
    if A_[0]=='still':
        L=[]
        for v in A_[3].split(','): t0=time.time(); q=s.pic(float(v)); print(v,'%.2f s'%(time.time()-t0),flush=True); k=(620 if s.port else 270)/q.shape[0]; L.append(cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
        n=8 if s.port else 4; L+=[np.zeros_like(L[0])]*((-len(L))%n); cv2.imwrite(A_[2],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,90])
    else:          # kept without loss, so that every size can be made from it
        a,b=int(A_[3]),int(A_[4]); f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(w_,h_),'-r',str(FP),'-i','-','-c:v','libx264rgb','-qp','6','-preset','ultrafast',A_[2]],stdin=subprocess.PIPE)
        for n in range(a,b):
            f.stdin.write(s.pic(n/FP).tobytes())
            if n%24==0: print('frame',n,flush=True)
        f.stdin.close(); f.wait(); print('FILM',A_[2],flush=True)
