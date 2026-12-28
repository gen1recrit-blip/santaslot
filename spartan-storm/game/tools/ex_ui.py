"""The iron of the control bar, the buy shield, the board's frame and the small pictures the effects are made of.
cd ../blender && python3 ../game/tools/ex_ui.py <out dir> <pixels per screen pixel, 1.5>"""
import sys,os,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT,Z=sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 1.5; sys.argv=['x']
import film as F,cv2,numpy as np,random; from film import C,hexc,steel,disc,icon,poly,IRON_,SH; import buybtn as BB
from pack import Atlas
W,H=1920,1080; c=F.c; tw=2*math.pi; INK=(.035,.033,.055)
def shot(draw,w,h,z=Z):          # draw() round the middle of a w x h box (screen pixels), z times as large -> premultiplied BGRA
    pw,ph=int(math.ceil(w*z))//2*2+2,int(math.ceil(h*z))//2*2+2; c.save(); c.set_matrix(C.Matrix(z,0,0,z,pw/2,ph/2)); draw(); c.restore(); c.set_matrix(C.Matrix()); F.SF.flush(); q=F.SA[:ph,:pw].copy(); F.SA[:]=0; F.SF.mark_dirty(); return q
A=Atlas('ui',Z,1024); mid=lambda P:(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)); at=lambda P,x,y:[(a-x,b-y) for a,b in P]
# the four wing buttons of the desktop bar, without their signs
for k in('menu','sound','fast','auto'):
    x,y=mid(SH[k]); A.add('w_'+k,shot(lambda:steel(at(SH[k],x,y),10,IRON_,IRON_,'#c9c6d6'),104,90)); A.add('w_'+k+'_on',shot(lambda:steel(at(SH[k],x,y),10,'#f6ab27','#f6ab27','#ffe07a'),104,90))
# long plates: left end, one stretch, right end (cut corners); big = the desktop bar (100 high), thin = the phone's money strip (30), mid = 46 and 48 high
def cut_(w,h,k): return [(-w/2+k,-h/2),(w/2-k,-h/2),(w/2,-h/2+k),(w/2,h/2-k),(w/2-k,h/2),(-w/2+k,h/2),(-w/2,h/2-k),(-w/2,-h/2+k)]
def plate(n,h,k,rad,line,rw,z=Z):
    w=240; q=shot(lambda:steel(cut_(w,h,k),rad,'#2b2733','#201c27','#8b8798',line,rw),w+20,h+20,z); m=q.shape[1]//2; e=int(60*z); t=int(4*z); ax,ay=m,q.shape[0]/2; L,R=int(m-w/2*z),int(m+w/2*z)
    A.add(n+'_l',q[:,:L+e],L,ay); A.add(n+'_m',q[:,m-t:m+t],0,ay); A.add(n+'_r',q[:,R-e:],e,ay)
P=SH['body']; plate('big',100,14,8,4.,2.2); plate('p30',30,7,5,2.15,1.5,2.); plate('p46',46,8,5,2.15,1.5,2.)
A.add('disc',shot(lambda:disc(0,0,62),150,150)); sq=lambda s,r,l,rw:(lambda:steel([(-s/2,-s/2),(s/2,-s/2),(s/2,s/2),(-s/2,s/2)],r,IRON_,IRON_,'#d9d6e6',l,rw))
A.add('sq40',shot(sq(40,9,2.6,2.),52,52)); A.add('sq46',shot(sq(46,8,2.15,1.5),58,58,2.)); A.add('sq46_on',shot(lambda:steel([(-23,-23),(23,-23),(23,23),(-23,23)],8,'#f6ab27','#f6ab27','#ffe07a',2.15,1.5),58,58,2.)); A.add('sq76',shot(sq(76,12,4.4,2.4),92,92))
# signs, white with their dark foot
def ic(f,z=1.86):
    def d(): [(c.save(),c.translate(0,e),f(col,z),c.restore()) for e,col in((1.8,(.10,.08,.13)),(0,(1,1,1)))]
    return d
for k in('menu','sound','fast','auto','+','-','spin'): A.add('i_'+{'+':'plus','-':'minus'}.get(k,k),shot(ic(lambda col,z:icon(k,0,0,z,col)),64,64))
def pen(col,w): c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
def box24(f):
    def g(col,z): c.save(); c.scale(z*1.25,z*1.25); c.translate(-12,-12); c.new_path(); f(col); c.restore()
    return g
def spk(col): pen(col,1.6); [(c.move_to if i==0 else c.line_to)(*p) for i,p in enumerate(((3.5,9.2),(7.1,9.2),(12,5),(12,19),(7.1,14.8),(3.5,14.8)))]; c.close_path(); c.fill_preserve(); c.stroke()
def mute(col): spk(col); pen(col,2.2); c.move_to(15.6,9.4); c.line_to(20.8,14.6); c.move_to(20.8,9.4); c.line_to(15.6,14.6); c.stroke()
def stop(col): pen(col,2.6); c.rectangle(6.2,6.2,11.6,11.6); c.fill_preserve(); c.stroke()
def close(col): pen(col,3.); c.move_to(6,6); c.line_to(18,18); c.move_to(18,6); c.line_to(6,18); c.stroke()
def skip(col): pen(col,2.); [((c.move_to(x,5.6),c.line_to(x+7.4,12),c.line_to(x,18.4),c.close_path())) for x in(3.6,12.2)]; c.fill_preserve(); c.stroke()
def back(col): pen(col,3.); c.move_to(14.6,5.4); c.line_to(8,12); c.line_to(14.6,18.6); c.stroke()
for n,f in(('mute',mute),('stop',stop),('close',close),('skip',skip),('back',back)): A.add('i_'+n,shot(ic(box24(f)),64,64))
import shieldfull as SF_
def shield_(z,words=None):          # the gold shield; words: ('GET','BONUS') where nothing may be called buying
    w=SF_._word2; SF_._word2=(lambda s,*a,**k:w({'BUY':words[0],'BONUS':words[1]}.get(s,s),*a,**k)) if words else w
    try: return BB.picture(2,z,int(264*z))
    finally: SF_._word2=w
for n_,w_ in(('buy',None),('buy_s',('GET','BONUS'))): A.add(n_,shield_(max(1.5,Z) if Z>=1.5 else Z,w_))
def el(rx,ry,col,al): return lambda:(c.save(),c.scale(rx,ry),c.new_path(),c.arc(0,0,1,0,tw),c.restore(),c.set_source_rgba(*col,al),c.fill())
A.add('shade',shot(el(78,12,(1,1,1),1.),160,28)); A.add('white',np.full((8,8,4),255,np.uint8)); A.add('dot',shot(el(10,10,(1,1,1),1.),24,24)); A.add('diamond',shot(lambda:(c.new_path(),c.move_to(0,-17),c.line_to(10,0),c.line_to(0,17),c.line_to(-10,0),c.close_path(),c.set_source_rgb(1,1,1),c.fill()),24,38)); A.add('spark',shot(lambda:(c.set_line_cap(C.LINE_CAP_ROUND),c.set_source_rgb(1,1,1),c.set_line_width(8),c.new_path(),c.move_to(-28,0),c.line_to(28,0),c.stroke()),68,12))
def twk(): S=60; c.new_path(); c.move_to(0,-S); [(c.rotate(math.pi/4),c.line_to(0,-S*.17),c.rotate(math.pi/4),c.line_to(0,-S)) for _ in range(4)]; c.close_path(); c.set_source_rgb(1,1,1); c.fill()
A.add('twinkle',shot(twk,124,124,1.))
# a hit star (it only grows and shrinks), one size
def star_(R=100.):
    r=random.Random(12); n=11; ph=r.random()
    for gr,col in((1.10,(.13,.06,.10)),(1.0,(1,.66,.14)),(.68,(1,.93,.5)),(.40,(1,1,1))):
        for i in range(2*n): a=math.pi*i/n+ph; q=R*gr*((1.25 if i%4==0 else 1.) if i%2==0 else .42); (c.move_to if i==0 else c.line_to)(math.cos(a)*q,math.sin(a)*q)
        c.close_path(); c.set_source_rgb(*col); c.fill()
A.add('star',shot(star_,290,290,1.3)); 
# the boost switch: its plate beside the bar, the one for phones (drawn at half size there), the hollow, gold hollow and iron slab of the switch
def well_(w,h,r,col,line=4.): (poly([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r+line*.5),c.set_source_rgb(*INK),c.set_line_width(line*2),c.set_line_join(C.LINE_JOIN_ROUND),c.stroke_preserve(),c.set_source_rgb(*hexc(col)),c.fill())
def slab(): steel([(-30,-30),(30,-30),(30,30),(-30,30)],12,IRON_,IRON_,'#e6e3f0',3.3,2.); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgb(.10,.09,.13); c.set_line_width(4.2); [(c.new_path(),c.move_to(q,-10.2),c.line_to(q,10.2),c.stroke()) for q in(-10,0,10)]
A.add('boost',shot(lambda:steel(cut_(398,86,14),8,'#2b2733','#201c27','#8b8798'),412,100)); A.add('boost_p',shot(lambda:steel(cut_(292,128,16),10,'#2b2733','#201c27','#8b8798',4.4,3.),308,144,1.)); A.add('sw0',shot(lambda:well_(128,60,13,'#14111b'),142,74)); A.add('sw1',shot(lambda:well_(128,60,13,'#f6ab27'),142,74)); A.add('sw',shot(slab,72,72))
A.extra['star_r']=100; A.extra['z']={'p30_l':2.,'p30_m':2.,'p30_r':2.,'p46_l':2.,'p46_m':2.,'p46_r':2.,'sq46':2.,'sq46_on':2.,'boost_p':1.,'twinkle':1.,'star':1.3,'glow':.5}
g=np.clip(1-np.hypot(*np.mgrid[-65:65,-65:65].astype(np.float32))/65,0,1)**1.6*255; A.add('glow',np.dstack([g]*4).astype(np.uint8),th=0)
A.save(OUT)
# ------------------------------------------------------------------ the name, stacked, for over the board
im=cv2.imread('../load/logo_load_i.png',-1).astype(np.float32); im[...,:3]*=im[...,3:]/255; w=int(470*Z); im=cv2.resize(im,(w,int(round(im.shape[0]*w/im.shape[1]))),interpolation=cv2.INTER_AREA); N=Atlas('name',Z,1024); N.add('stack',np.clip(im+.5,0,255).astype(np.uint8)); N.save(OUT)
# ------------------------------------------------------------------ dust: two sizes, 24 a second
D=Atlas('puff',1.,1024); D.extra['zs']={'small':1.,'big':.62}
def puffs(name,s,seed,dur,k):
    n=int(dur*24); F.BM[:]=[1.,0.,0.]
    for i in range(n):
        out=[]
        for v in(0,255): o=np.full((H,W,3),v,np.uint8); c.set_matrix(C.Matrix(k,0,0,k,0,0)); F.BM[:]=[k,0.,0.]; F.puff(o,960/k,700/k,s,(i+.5)/n,seed); out.append(o[300:800,200:1720].astype(np.int16))
        F.BM[:]=[1.,0.,0.]; c.set_matrix(C.Matrix()); al=np.clip(255-(out[1]-out[0]).min(-1),0,255); D.add(name,np.dstack([out[0],al]).astype(np.uint8),760,400,i,th=6)
puffs('small',.27,5,.42,1.0); puffs('big',.52,4,.50,.62)
D.save(OUT)
# ------------------------------------------------------------------ the frame, in five pieces, with the thin shadow it throws; one pixel is one board unit
f=cv2.imread('../renders/frame_tv.png',-1).astype(np.float32); a=f[...,3]/255; hole=np.zeros((H,W),np.float32); hole[76:944,440:1480]=1; sol=np.maximum(a,hole); sh=cv2.GaussianBlur(np.roll(np.roll(sol,14,0),10,1),(0,0),1.2)*(1-sol)*.34; f[...,:3]*=a[...,None]; q=f.copy(); q[...,3]=np.clip(a+sh*(1-a),0,1)*255; q=np.clip(q+.5,0,255).astype(np.uint8); R=Atlas('frame',1.,2048)
L=[('top',370,10,1560,140),('bot',370,880,1560,1030)]+[(n+str(i),x0,138+i*186,x1,138+i*186+188) for n,x0,x1 in(('left',370,500),('right',1420,1560)) for i in range(4)]
for n,x0,y0,x1,y1 in L: R.add(n,q[y0:y1,x0:x1].copy(),960-x0,540-y0)
R.save(OUT)
