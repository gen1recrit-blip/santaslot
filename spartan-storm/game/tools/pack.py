"""Packs pictures tightly into sheets.  A=Atlas('sym',k=1.24); A.add('helmet',bgra_premultiplied,ax,ay); A.addseq('w_helmet',[(im,ax,ay),...]); A.save(outdir)
ax,ay: the point of the picture that the game places (its middle, his feet ...), in pixels of that picture. Every picture is cut to what can be seen.
Writes <name>_<n>.png (straight alpha) and <name>.json:  {k, p:[[file,w,h]], f:{name:[page,x,y,w,h,dx,dy]}, s:{name:[[...],...]}}   dx,dy: from the placed point to the picture's corner"""
import cv2,numpy as np,json,os
def straight(im):
    a=im[...,3].astype(np.float32); o=im.copy(); k=np.where(a>0,255./np.maximum(a,1),0)[...,None]; o[...,:3]=np.clip(im[...,:3]*k+.5,0,255).astype(np.uint8); return o
def cut(im,th=3):
    m=im[...,3]>th
    if not m.any(): return None
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; return xs[0],ys[0],xs[-1]+1,ys[-1]+1
class Sky:          # skyline packer
    def __init__(s,w,h): s.w,s.h=w,h; s.l=[[0,0,w]]
    def fit(s,i,w):
        x=s.l[i][0]
        if x+w>s.w: return None
        y=0; left=w; j=i
        while left>0: y=max(y,s.l[j][1]); left-=s.l[j][2]; j+=1
        return y
    def put(s,w,h):
        best=None
        for i in range(len(s.l)):
            y=s.fit(i,w)
            if y is not None and y+h<=s.h:
                k=(y+h,s.l[i][0])
                if best is None or k<best[0]: best=(k,i,y)
        if best is None: return None
        _,i,y=best; x=s.l[i][0]; s.l.insert(i,[x,y+h,w]); j=i+1
        while j<len(s.l):
            p=s.l[j-1]; q=s.l[j]
            if q[0]<p[0]+p[2]:
                d=p[0]+p[2]-q[0]; q[0]+=d; q[2]-=d
                if q[2]<=0: s.l.pop(j); continue
            break
        j=0
        while j<len(s.l)-1:
            if s.l[j][1]==s.l[j+1][1]: s.l[j][2]+=s.l[j+1][2]; s.l.pop(j+1)
            else: j+=1
        return x,y
class Atlas:
    def __init__(s,name,k=1.,size=2048,pad=2): s.n,s.k,s.size,s.pad=name,k,size,pad; s.I=[]; s.extra={}
    def add(s,name,im,ax=None,ay=None,seq=None,th=3):
        h,w=im.shape[:2]; ax=w/2 if ax is None else ax; ay=h/2 if ay is None else ay; b=cut(im,th)
        if b is None: s.I.append(dict(n=name,seq=seq,im=None)); return
        x0,y0,x1,y1=b; q=im[y0:y1,x0:x1].copy(); key=q.tobytes()
        s.I.append(dict(n=name,seq=seq,im=q,dx=x0-ax,dy=y0-ay,same=next((o for o in s.I if o['im'] is not None and o['im'].shape==q.shape and np.array_equal(o['im'],q)),None)))
    def addseq(s,name,L,th=3): [s.add(name,im,ax,ay,i,th) for i,(im,ax,ay) in enumerate(L)]
    def save(s,out):
        os.makedirs(out,exist_ok=True); R=[o for o in s.I if o['im'] is not None and not o.get('same')]; R.sort(key=lambda o:(-o['im'].shape[0],-o['im'].shape[1])); pages=[]; p=s.pad
        for o in R:
            h,w=o['im'].shape[:2]
            for i,sk in enumerate(pages):
                q=sk.put(w+p,h+p)
                if q: break
            else: pages.append(Sky(s.size-p,s.size-p)); i=len(pages)-1; q=pages[i].put(w+p,h+p); assert q,('too big',o['n'],w,h)
            o['at']=(i,q[0]+p,q[1]+p)
        J=dict(k=s.k,p=[],f={},s={},**s.extra)
        for i in range(len(pages)):
            on=[o for o in R if o['at'][0]==i]; W=max(o['at'][1]+o['im'].shape[1] for o in on)+p; H=max(o['at'][2]+o['im'].shape[0] for o in on)+p; W=(W+3)//4*4; H=(H+3)//4*4; c=np.zeros((H,W,4),np.uint8)
            for o in on: h,w=o['im'].shape[:2]; _,x,y=o['at']; c[y:y+h,x:x+w]=o['im']
            f='%s_%d.png'%(s.n,i); cv2.imwrite(os.path.join(out,f),straight(c),[cv2.IMWRITE_PNG_COMPRESSION,1]); J['p'].append([f,W,H]); print('  sheet',f,W,'x',H,'full %.0f%%'%(100*sum(o['im'].shape[0]*o['im'].shape[1] for o in on)/(W*H)),'MB in the graphics card %.1f'%(W*H*4/1048576))
        for o in s.I:
            if o['im'] is None: r=None
            else: g=o['same'] or o; h,w=g['im'].shape[:2]; r=[g['at'][0],g['at'][1],g['at'][2],w,h,round(float(o['dx']),2),round(float(o['dy']),2)]
            if o['seq'] is None: J['f'][o['n']]=r
            else: J['s'].setdefault(o['n'],[]).append(r)
        json.dump(J,open(os.path.join(out,s.n+'.json'),'w'),separators=(',',':')); return J
