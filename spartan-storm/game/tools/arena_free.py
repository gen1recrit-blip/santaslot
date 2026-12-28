"""The arena of Fight for Freedom for ex_arena.py: pic(k), seen(), parts, tintplate(), sky(), and what stands in it (extra): both ghosts, the swords with helmets and shield in the ground, a soul, the iron corners of a locked wild.
Light that flickers is taken out: the pictures hold its mean, the game moves it. How the ghosts float is done by the game (src/world_free.ts), with the numbers of blender/free_scene.py."""
import film as F,cv2,numpy as np,math; from film import W,H; from pack import Atlas
tw=2*math.pi
class Free:
    def __init__(s):
        import free_scene as FS,endings; s.FS=FS; n=s.N=FS.Free(); endings.unburnt(n.base,n.fb,n.cr); s.TH=n.TH; s.fires=n.fires; s.cov=255-n.inv[...,0]; g=np.zeros((H//4,W//4),np.float32)
        for m in n.GL: g+=m*.5
        s.G=cv2.resize(cv2.merge([g*v for v in(26,82,22)]),(W,H),interpolation=cv2.INTER_LINEAR)/100+1; box=[(x-6,y-(14 if small else 4),w+12,h+(16 if small else 6)) for x,y,w,h,small in [(x,y,q.shape[1],q.shape[0],1) for x,y,q in n.gf]+[(x,y,L[0].shape[1],L[0].shape[0],0) for x,y,L in n.fb]]; s.parts=[(max(0,x),y,min(W,x+w)-max(0,x),h) for x,y,w,h in box]; print('parts',s.parts,'fires',[(round(x),round(y),round(k,2)) for x,y,k in s.fires])
    def pic(s,k):
        n=s.N; o=n.base.copy(); o[330:640]=n.cr[k%48]; o=np.clip(o.astype(np.float32)*s.G+.5,0,255).astype(np.uint8); t=k/24; r=lambda f:round(f*2)/2          # every swing goes round whole times in two seconds, so that the loop closes
        for j,(x,y,L) in enumerate(n.fb): s.FS.over8(o,L[(k+j*11)%48],x,y)
        for j,(x,y,q) in enumerate(n.gf): h,w=q.shape[:2]; sy=1+.13*math.sin(tw*(t*r(1.7)+j*.37))+.07*math.sin(tw*(t*r(3.9)+j*.6)); sk=.16*math.sin(tw*(t*r(1.2)+j*.53))+.07*math.sin(tw*(t*r(2.8)+j*.2)); F.paste(o,q,[[1,-sk,x+sk*h],[0,sy,y+h-h*sy]])
        a=np.full((H,W),255,np.uint8); a[:s.TH]=s.cov; return np.dstack([o,a])
    def seen(s): q=s.pic(0); o=q[...,:3].copy(); o[:s.TH]=cv2.add(o[:s.TH],cv2.multiply(s.N.sky,s.N.inv,scale=1/255)); return o
    def tintplate(s,pl): return s.N.tintplate(pl)
    def sky(s,out): A=Atlas('free_sky',1.,512); A.add('grad',np.dstack([s.N.sky[:,:8],np.full((s.TH,8),255,np.uint8)]),0,0); A.extra.update(h=s.TH); A.save(out)
    def extra(s,out,k,quick):
        n=s.N; FS=s.FS; rs=lambda im,z:im if abs(z-1)<.01 else cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC); A=Atlas('free_men',k,2048); kg=k*(.80 if k>.9 else .84); z={}
        for i,w in enumerate('bg'): im=(np.clip(n.GH[i][0],0,1)*255+.5).astype(np.uint8); h_,w_=im.shape[:2]; A.add('ghost_'+w,rs(im,kg),w_*kg/2,0); z['ghost_'+w]=kg; A.extra.setdefault('size',{})[w]=[w_,h_]
        for (im,_),w in zip(n.sw,'bg'): A.add('sword_'+w,rs(im,k),350*k,740*k)
        # a soul: round head, tail that thins out under it; drawn four times as big as it is shown
        F.SA[:]=0; c=F.c; R=26.; x,y=300.,300.; c.new_path(); c.set_source_rgb(.62,1,.68); c.move_to(x-R,y); c.curve_to(x-R,y+R*2.2,x,y+R*3.0,x,y+R*4.4); c.curve_to(x+R*.4,y+R*2.6,x+R,y+R*2.0,x+R,y); c.arc_negative(x,y,R,0,math.pi); c.fill(); c.set_source_rgb(.94,1,.94); c.new_path(); c.arc(x,y,R*.5,0,tw); c.fill(); F.SF.flush(); im=F.SA[260:430,260:340].copy(); F.SA[:]=0; F.SF.mark_dirty(); A.add('soul',im,40,40); z['soul']=26.
        # the iron corners, from the film's own drawing: on black and on white
        import free_film as FF; r=[]
        for v in(0,255): o=np.full((H,W,3),v,np.uint8); FF.bracket(o,960,540,1.,1.,0.); r.append(o[410:670,830:1090].astype(np.int16))
        q=np.dstack([r[0],np.clip(255-(r[1]-r[0]).max(-1),0,255)]).astype(np.uint8); kb=k*(.95 if k>.9 else .94); A.add('iron',rs(q,kb),130*kb,130*kb); z['iron']=kb
        A.extra.update(z=z,fires=[[round(x),round(y),round(float(c_),2)] for x,y,c_ in s.fires],tint=[round(.5+.5*v,3) for v in FS.L['tint'][::-1]]); A.save(out)
