"""Writes one moving thing as key pictures + movement maps (mv.py), the way src/mv.ts reads it.
save(out, name, frames, loop, keys, k, step, ax, ay) -> dict for the json. frames: premultiplied BGRA, all one size (a whole number of map steps wide and high). ax, ay: its place in the frame, pixels"""
import cv2,numpy as np,math,os,mv; from pack import Atlas
def cells(FR,c=32,grow=5):
    """where in the frame anything ever is, as few rectangles: the game draws only those"""
    U=np.zeros(FR[0].shape[:2],np.uint8); [np.maximum(U,q[...,3],out=U) for q in FR]; U=cv2.dilate((U>2).astype(np.uint8),np.ones((2*grow+1,)*2,np.uint8)); h,w=U.shape; R=[]; run=[]
    for y in range(0,h,c):
        b=U[y:y+c]; on=[b[:,x:x+c].any() for x in range(0,w,c)]; L=[]; x=0
        while x<len(on):
            if on[x]:
                e=x
                while e<len(on) and on[e]: e+=1
                L.append((x*c,min(w,e*c))); x=e
            else: x+=1
        for q in run:          # goes on straight down: one rectangle
            if (q[0],q[2]) in L: q[3]=min(h,y+c); L.remove((q[0],q[2])); q[4]=1
        R+=[q[:4] for q in run if not q[4]]; run=[q[:4]+[0] for q in run if q[4]]+[[a,y,b_,min(h,y+c),0] for a,b_ in L]
        for q in run: q[4]=0
    R+=[q[:4] for q in run]; print('cells',len(R),'cover %.0f%%'%(100*sum((q[2]-q[0])*(q[3]-q[1]) for q in R)/(w*h))); return [[int(v) for v in q] for q in R]
def fit(w,q): return int(math.ceil(w/q))*q
def save(out,n,FR,loop,K,k,q,ax=0,ay=0,size=2048,verbose=True):
    mv.Q=q; N=len(FR); h,w=FR[0].shape[:2]; C=mv.Clip(FR,loop); A=Atlas(n,k,size); P=list(zip(K,K[1:]+([N] if loop else []))); fw,fh=w//q,h//q; cols=max(1,min(len(P),2040//fw)); rows=math.ceil(max(1,len(P))/cols); FL=np.full((rows*fh*2,cols*fw,3),128,np.uint8)
    for i in K: A.add('p',FR[i],0,0,seq=0,th=4)
    for i,(a,b) in enumerate(P):
        if b-a<2: continue
        MA,MB,_=C.pair(a,b); x,y=i%cols*fw,i//cols*fh*2
        for j,m in enumerate((MA,MB)): FL[y+j*fh:y+j*fh+fh,x:x+fw,2]=m[...,0].astype(np.int16)+128; FL[y+j*fh:y+j*fh+fh,x:x+fw,1]=m[...,1].astype(np.int16)+128
        C._p.clear()
    r=A.save(out); cv2.imwrite(out+'/flow_%s.png'%n,FL,[cv2.IMWRITE_PNG_COMPRESSION,1]); os.remove(out+'/%s.json'%n)
    if verbose: print(n,'box',w,h,'keys',len(K),'of',N,'maps',FL.shape,flush=True)
    return dict(N=N,loop=loop,keys=K,w=w,h=h,ax=round(ax,2),ay=round(ay,2),pages=r['p'],pics=r['s']['p'],fw=fw,fh=fh,cols=cols,fpage=[FL.shape[1],FL.shape[0]],q=q,k=k,cells=cells(FR))
