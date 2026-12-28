"""The bonus arenas for ex_arena.py: get(mode) -> pic(k) the whole arena at picture k of 48 (premultiplied, clear where the sky is), seen() with everything behind the board, parts that move, tintplate, sky().
Light that flickers is taken out: the pictures hold its mean, the game moves it (src/scene.ts, lights)."""
import film as F,cv2,numpy as np,math; from film import W,H,FT; from pack import Atlas
tw=2*math.pi
import os,re; _src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ex_confirm.py')).read(); _g=dict(cv2=cv2,np=np,W=W,H=H,os=os,math=math,ids=lambda:__import__('nightmix').depth()[2])          # hole(), close(), slivers(): the flames stood in the arena when it was rendered and left black tips
for _n in('hole','close'): _m=re.search(r'^def %s\(.*?(?=^\S)'%_n,_src,re.S|re.M); exec(_m[0],_g)
def slivers(S):          # like ex_confirm.slivers, but it keeps its hands off the gate's own black lines beside the flames
    m=_g['hole']()
    for x,y,q in S.gf: h,w=q.shape[:2]; m[y:y+h,x:x+w]=cv2.max(m[y:y+h,x:x+w],((q[...,3]>12)*255).astype(np.uint8))
    for x,y,L in S.fb:
        h,w=L[0].shape[:2]; x0,x1,y0,y1=max(0,x-2),x+w+2,y-34,y+h; b=S.base[y0:y1,x0:x1].max(-1); n,lb,st,_=cv2.connectedComponentsWithStats(((b<74)&(cv2.dilate(m[y0:y1,x0:x1],np.ones((3,3),np.uint8))==0)).astype(np.uint8))
        for i in range(1,n):
            if 8<st[i,4]<1800 and st[i,2]<40 and st[i,3]>3 and st[i,1]+st[i,3]<y1-y0-10 and st[i,0]>0 and st[i,0]+st[i,2]<x1-x0: m[y0:y1,x0:x1][lb==i]=255
    keep=np.zeros_like(m)
    for x,y,w,h in [(x,y)+q.shape[1::-1] for x,y,q in S.gf]+[(x,y)+L[0].shape[1::-1] for x,y,L in S.fb]: keep[max(0,y-40):y+h+4,max(0,x-14):x+w+14]=255
    m&=keep; q=S.base[620:647,166:198].max(-1); m[620:647,166:198][q<90]=255          # one last tip, left of the big flame
    return cv2.dilate(m,np.ones((5,5),np.uint8))
class Night:
    parts=[(1680,596,122,114),(118,596,122,114),(660,622,92,100),(1170,622,92,100),(0,300,26,40),(1894,300,26,42),(296,352,72,54),(1552,352,72,54),(1283,386,62,56),(576,389,60,54),(815,403,60,52),(1045,407,58,54)]
    def __init__(s):
        import night_scene as NS; s.NS=NS; s.N=NS.Night(False); s.N.base=_g['close'](s.N.base,slivers(s.N)); [q.__setitem__((slice(276,310),slice(x-14,x+L[0].shape[1]+14)),s.N.base[606:640,x-14:x+L[0].shape[1]+14]) for q in s.N.cr for x,y,L in s.N.fb]; s.TH=s.N.TH; s.fires=s.N.fires; g=np.zeros((H//4,W//4),np.float32)
        for m in s.N.GL: g+=m*.5
        s.G=cv2.resize(cv2.merge([g*v for v in(16,50,84)]),(W,H),interpolation=cv2.INTER_LINEAR)/95+1; s.cov=255-s.N.inv[...,0]
    def pic(s,k):
        n=s.N; o=n.base.copy(); o[330:640]=n.cr[k%48]; o=np.clip(o.astype(np.float32)*s.G+.5,0,255).astype(np.uint8); t=k/24
        for j,(x,y,L) in enumerate(n.fb): s.NS.over8(o,L[(k+j*11)%48],x,y)
        for j,(x,y,q) in enumerate(n.gf): h,w=q.shape[:2]; sy=1+.13*math.sin(tw*(t*1.5+j*.37))+.07*math.sin(tw*(t*4+j*.6)); sk=.16*math.sin(tw*(t*1.+j*.53))+.07*math.sin(tw*(t*3+j*.2)); F.paste(o,q,[[1,-sk,x+sk*h],[0,sy,y+h-h*sy]])
        a=np.full((H,W),255,np.uint8); a[:s.TH]=np.maximum(s.cov,0); return np.dstack([o,a])
    def seen(s): q=s.pic(0); o=q[...,:3].copy(); o[:s.TH]=cv2.add(o[:s.TH],cv2.multiply(s.N.sky,s.N.inv,scale=1/255)); return o
    def tintplate(s,pl): return s.N.tintplate(pl)
    def sky(s,out):
        A=Atlas('night_sky',1.,512); A.add('grad',np.dstack([s.N.sky[:,:8],np.full((s.TH,8),255,np.uint8)]),0,0); A.extra.update(h=s.TH,stars=[[round(x),round(y),r,round(ph,2),round(v,2)] for x,y,r,ph,v in s.N.st if y<s.TH-3]); A.save(out)
    def extra(s,out,k,quick):          # the tournament board, its helmets and the fire in its two baskets
        import clip; n=s.N; NS=s.NS; X0,Y0,X1,Y1=NS.XS-300,NS.YS-720,NS.XS+230,min(H,NS.YS+70); fb,L=n.fb,NS.letters; NS.letters=lambda *a,**q:None; add=NS.add; NS.add=lambda *a,**q:None; hd,hg=n.hd,n.hg; n.hd=n.hg=np.zeros((8,8,4),np.uint8); n.fb=[(0,0,[np.zeros((8,8,4),np.uint8)]*48)]; r=[]
        for v in(0,255): o=np.full((H,W,3),v,np.uint8); n.drawsign(o,0.,done=0); r.append(o[Y0:Y1,X0:X1].astype(np.int16))
        n.fb,n.hd,n.hg,NS.letters,NS.add=fb,hd,hg,L,add; q=np.dstack([r[0],np.clip(255-(r[1]-r[0]).max(-1),0,255)]).astype(np.uint8); rs=lambda im,z:cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA); A=Atlas('night_sign',k,1024); A.add('sign',rs(q,k),(NS.XS-X0)*k,(NS.YS-Y0)*k); e=hd.copy(); e[...,:3]=cv2.convertScaleAbs(e[...,:3],alpha=.5)
        for nm,im in(('dark',e),('gold',hg)): h,w=im.shape[:2]; A.add(nm,rs(im,k*1.25),w*k*.625,h*k*.625)
        A.extra['z']=dict(dark=k*1.25,gold=k*1.25); A.extra['fires']=[[round(x),round(y),c] for x,y,c in n.fires]; q0=n.fb[0][2]; h,w=q0[0].shape[:2]; QQ=4; W2,H2=clip.fit(w*k,QQ),clip.fit(h*k,QQ); FR=[cv2.warpAffine(q,np.float32([[k,0,0],[0,k,0]]),(W2,H2),flags=cv2.INTER_LINEAR) for q in q0]; A.extra['fire']=clip.save(out,'night_fire',FR,True,list(range(0,48,4)),k,QQ,w*k/2,h*k); A.extra['tint']=[round(.45+.55*v,3) for v in NS.L['tint'][::-1]]; A.extra['knight']=[round(.98*v,3) for v in NS.L['tint'][::-1]]; A.save(out)
def get(m): return dict(night=Night)[m]() if m=='night' else __import__('arena_'+m).Arena()
