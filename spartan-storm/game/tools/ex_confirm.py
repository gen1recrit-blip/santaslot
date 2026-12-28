"""The pictures of the full screen question in the buy menu (src/confirm.ts).   cd blender; python3 ../game_b/tools/ex_confirm.py <n|f|d|r|parts> <raw folder>      -> <raw>/hd and <raw>/sd
cf_bg_<k>   that bonus's arena, 1920x1080 (sd half), empty: no fighter, no flame, no star, no rain; those are live      cf_sky   the storm's clouds (flood)
cf_<k>      sheet: his knight(s) cut out (placed by the middle of the head), the two lines of the fight lettering
cf          sheet: ribbons, plates, buttons, a rain streak, a soul; cf_fire, cf_fireg: the flames"""
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.getcwd()]
K,OUT=sys.argv[1],os.path.abspath(sys.argv[2]); sys.argv=['x']; TIERS=(('hd',1.),('sd',.5)); [os.makedirs(OUT+'/'+t,exist_ok=True) for t,_ in TIERS]
from film import *; from pack import Atlas,straight; import nightmix as nm
rs=lambda im,z:im if z==1 else cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
def pre(p): im=cv2.imread(p,-1); a=im[...,3]; im[...,:3]=cv2.multiply(im[...,:3],cv2.merge([a]*3),scale=1/255); return im
def bg(name,o):          # o: BGR, or premultiplied BGRA where the sky moves behind it
    for t,z in TIERS: q=rs(o,z); cv2.imwrite(OUT+'/%s/%s.png'%(t,name),straight(q) if q.shape[2]==4 else q,[cv2.IMWRITE_PNG_COMPRESSION,1])
    print('BG',name,o.shape,flush=True)
def ids(): return nm.depth()[2]
def hole():          # where the still flames of the render stood: black in every light pass, so the wall has to be closed there
    O=ids(); m=((O==19998)|(O==19999)).astype(np.uint8)*255; m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA); m[m>0]=255; return cv2.dilate(m,np.ones((5,5),np.uint8))
def close(o,m,r=5):
    n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,9),np.uint8)))
    for i in range(1,n): x,y,w,h=st[i][:4]; x0,y0,x1,y1=max(0,x-24),max(0,y-24),min(W,x+w+24),min(H,y+h+24); o[y0:y1,x0:x1]=cv2.inpaint(o[y0:y1,x0:x1].copy(),m[y0:y1,x0:x1],r,cv2.INPAINT_TELEA)
    return o
def moving(fr,boxes,th=16):          # flames that are baked into 48 pictures: everything in the boxes that ever changes
    m=np.zeros((H,W),np.uint8)
    for x,y,w,h in boxes: q=np.stack([f[y:y+h,x:x+w].max(-1) for f in fr]).astype(np.int16); m[y:y+h,x:x+w]=((q.max(0)-q.min(0))>th)*255
    return cv2.dilate(m,np.ones((5,5),np.uint8))
def title(A,k,z):
    I=[pre('../renders/title_%s_%s.png'%(k,n)) for n in('one','two')]; u=cv2.add(I[0],I[1]); ys,xs=np.where(u[...,3]>8); X,Y=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; T_=dict(w=round((xs.max()-xs.min())/1.5,1),h=round((ys.max()-ys.min())/1.5,1),at=[]); s=z*1.05/1.5
    for n,im in zip(('t1','t2'),I): ys,xs=np.where(im[...,3]>8); x,y=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; T_['at'].append([round((x-X)/1.5,1),round((y-Y)/1.5,1)]); A.add(n,rs(im,s),x*s,y*s)
    A.extra['title']=T_; A.extra.setdefault('z',{}).update(t1=round(z*1.05,4),t2=round(z*1.05,4))
def face(n,z,flip=False,light=None):          # the big bust of the lobby tile (nothing cut off, eyes cleaned), as big as in the picture he picked
    from nightlooks import relight; p='../tile/r_%s_faceT'%n; j=json.load(open(p+'.json')); z0=dict(b=425,g=450)[n]*.86/j['px']; im=cv2.resize(pre(p+'_i.png'),None,fx=z0,fy=z0,interpolation=cv2.INTER_AREA); hx,hy=[v*z0 for v in j['head']]
    if light: im=relight(im,*light)
    if flip: im=im[:,::-1].copy(); hx=im.shape[1]-hx
    return rs(im,z),hx*z,hy*z
def fires_(S): return [[x+q.shape[1]//2,y+q.shape[0],round(q.shape[1]/106,2)] for x,y,q in [(x,y,L_[0]) for x,y,L_ in S.fb]+list(S.gf)]          # foot of each flame, and how big it is against the biggest
bigfire=lambda fb:max(fb,key=lambda q:q[2][0].shape[1])[2]
def slivers(S):          # the still flames of the walls and of the gallery, and every black tip that is left round them
    m=hole()
    for x,y,q in S.gf: h,w=q.shape[:2]; m[y:y+h,x:x+w]=cv2.max(m[y:y+h,x:x+w],((q[...,3]>12)*255).astype(np.uint8))
    for x,y,L_ in S.fb:
        h,w=L_[0].shape[:2]; x0,x1,y0,y1=max(0,x-20),x+w+20,y-34,y+h; n,lb,st,_=cv2.connectedComponentsWithStats(((S.base[y0:y1,x0:x1].max(-1)<60)&(cv2.dilate(m[y0:y1,x0:x1],np.ones((3,3),np.uint8))==0)).astype(np.uint8))
        for i in range(1,n):
            if 40<st[i,4]<1800 and st[i,3]>5 and st[i,2]<60 and st[i,1]+st[i,3]<y1-y0-6: m[y0:y1,x0:x1][lb==i]=255
    return cv2.dilate(m,np.ones((5,5),np.uint8))
if K=='n':
    import night_scene as N; S=N.Night(False); S.base=close(S.base,slivers(S)); st=S.st; fires=fires_(S); S.st=[]; S.fb=[]; S.gf=[]; S.sp=[]; S.GB=[]; S.GF=S.GF*0; S.flick=lambda t,j:.5; bg('cf_bg_n',S.back(0.,0,lambda o,t:None)); lit=((.98,.88,.88),(.12,.46,1.),1,.85)
    stars=[[round(x),round(y),r,round(ph,2),round(v,2)] for x,y,r,ph,v in st if y<S.TH-3 and S.inv[int(y),int(min(W-1,x)),0]>250]
    for t,z in TIERS: A=Atlas('cf_n',z); A.add('a',*face('b',z,light=lit)); title(A,'A',z); A.extra.update(fires=fires,stars=stars); A.save(OUT+'/'+t)
if K=='d':
    import free_scene as R; S=R.Free(); S.base=close(S.base,slivers(S)); fb=S.fb; fires=fires_(S); S.fb=[]; S.gf=[]; S.so=[]; S.hide=True; bg('cf_bg_d',S.back(0.)); LUM=np.array((.114,.587,.299),np.float32); G_=[]
    for n in 'bg':          # free_scene.ghost, on a bigger bust
        j=json.load(open('../buy/confirm/r_%s_ghost.json'%n)); im=pre('../buy/confirm/r_%s_ghost_i.png'%n).astype(np.float32)/255; a=im[...,3]; l=np.clip((im[...,:3]@LUM)*1.30+.10*((im[...,:3]@LUM)>.10),0,1); G=np.dstack([.09+.50*l,.20+.86*l**.80,.05+.46*l]); e=np.clip(a-cv2.erode(a,np.ones((9,9))),0,1); e=cv2.GaussianBlur(e,(0,0),1.4)[...,None]*.85; G=np.clip(G*(1-e)+np.array((.60,1.,.62),np.float32)*e,0,1); f_=np.clip((im.shape[0]-np.arange(im.shape[0],dtype=np.float32))/(.26*im.shape[0]),0,1)[:,None]; f_=f_*f_*(3-2*f_); a=a*f_; G_.append((n,(np.dstack([G,np.ones_like(a)])*a[...,None]*255+.5).astype(np.uint8),*j['head']))          # they fade out below the knees
    for t,z in TIERS:
        A=Atlas('cf_d',z); [A.add('ab'[i],rs(im,z),hx*z,hy*z) for i,(n,im,hx,hy) in enumerate(G_)]; title(A,'C',z); A.extra.update(fires=fires); A.save(OUT+'/'+t)
    import clip
    for t,z in TIERS: k=.9 if t=='hd' else .5; q0=bigfire(fb); h,w=q0[0].shape[:2]; Q=4; W2,H2=clip.fit(w*k,Q),clip.fit(h*k,Q); FR=[cv2.warpAffine(q,np.float32([[k,0,0],[0,k,0]]),(W2,H2),flags=cv2.INTER_LINEAR) for q in q0]; json.dump(clip.save(OUT+'/'+t,'cf_fireg',FR,True,list(range(0,48,4)),k,Q,w*k/2,h*k),open('/tmp/bc/fireg_%s.json'%t,'w'))
if K=='f':
    import floodfilm as L; L.Galley=lambda:None; L.Gold=lambda ks:None; S=L.Flood([]); S.ship=S.raft=lambda *a:None; S.tip=lambda n,k:(1596,268); L.STRIKES[:]=[]; L.RN[:]=[]; L.CRAWL[:]=[]; L.GLOW[:]=[]; L.rings=lambda *a:None
    ar=[np.array(S.ar[k][...]) for k in range(0,48,3)]; bx=[(121,580,118,120),(1683,580,118,120),(655,610,102,112),(1165,610,102,112)]; m=moving([np.vstack([q,np.zeros((H-len(q),W,3),np.uint8)]) for q in ar],bx); A0=np.vstack([ar[0],np.zeros((H-len(ar[0]),W,3),np.uint8)]); A0=close(A0,cv2.max(m,hole()))[:len(ar[0])]; S.ar=np.stack([A0]*48); S.GL=[g*0+0 for g in S.GL]; o=S.back(1.); a=np.full((H,W),255,np.uint8); a[:S.TH]=255-S.iv[:S.TH]; o4=np.dstack([o,a]); o4[:S.TH,:,:3]=cv2.min(A0[:S.TH],cv2.merge([a[:S.TH]]*3)); bg('cf_bg_f',o4)
    sk=S.sky; P=[]          # the clouds, 400 wider than the screen: they drift
    for dx in(0,400):
        of=type(sk).off; sk.off=lambda k,n,dx=dx:(of(sk,k,n)+dx)%sk.L[k]['w']; q=np.zeros((260,W,3),np.uint8); q[:]=sk.bg; [sk.lay(q,k,24,[]) for k in 'bmf']; P.append(q)
    q=np.hstack([P[0],P[1][:,W-400:]]); cv2.imwrite('/tmp/bc/sky.png',q); [cv2.imwrite(OUT+'/%s/cf_sky.png'%t,rs(q,z)) for t,z in TIERS]
    for t,z in TIERS: A=Atlas('cf_f',z); A.add('a',*face('g',z,flip=True,light=((1.0,.90,.86),(1.,.80,.55),1,.45))); title(A,'B',z); A.extra.update(sky=[2320,260],th=int(S.TH),sea=L.Y0,fires=[[1741,705,1.],[180,706,1.],[706,717,.71],[1215,710,.69]]); A.save(OUT+'/'+t)
if K=='r':
    F0=[cv2.imread(TV+'s_%03d.png'%k) for k in range(0,48,3)]; top=cv2.imread(TV+'fgtop.png'); cut=np.load(TV+'cut.npy').astype(np.float32); TH=int(np.where(cut.min(1)<.995)[0].max())+3; o=F0[0].copy(); o[:TH]=top[:TH]; yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); g=np.zeros((H//4,W//4),np.float32)
    for x,y,k in FIRES: m=np.clip(1-np.hypot((xx*4-x)/1.05,yy*4-y+20)/(250*k),0,1)**1.7; m[870//4:]=0; g+=m*.60
    o=cv2.add(o,cv2.multiply(o,cv2.resize(cv2.merge([(g*v).astype(np.uint8) for v in(14,50,92)]),(W,H),interpolation=cv2.INTER_LINEAR),scale=1/110)); a=np.full((H,W),255,np.uint8); a[:TH]=(cut[:TH]*255+.5).astype(np.uint8); bg('cf_bg_r',np.dstack([cv2.min(o,cv2.merge([a]*3)),a]))
    for t,z in TIERS: A=Atlas('cf_r',z); A.add('a',*face('b',z)); A.add('b',*face('g',z)); title(A,'R',z); A.extra.update(th=TH); A.save(OUT+'/'+t)
if K=='parts':
    import buyconfirm as Q; from buyconfirm import on,ribbon,steel,cut as cut_,rivet,IRON_,block,poly; O=ids(); X=list(range(0,W+1,60)); cr=[]          # where the crowd sits, in columns
    m=cv2.resize((O>=20000).astype(np.uint8)*255,(W,H),interpolation=cv2.INTER_AREA)
    for x in X: q=np.where(m[:,max(0,x-20):x+20].mean(1)>90)[0]; cr.append([int(q.min()),int(q.max())] if len(q) else [0,0])
    import night_scene as N,clip; fb=N.Night(False).fb
    for t,z in(('hd',1.25),('sd',.7)):
        A=Atlas('cf',z,1536)
        def add(n,w,h,f):
            with on(w,h,z,-w/2,-h/2) as a: f()
            A.add(n,a.copy(),w/2*z,h/2*z)
        def big(w,h,gold):
            a,b=('#f9c22e','#fff0b4') if gold else (IRON_,'#d9d6e6'); P=cut_(-w/2,-h/2,w/2,h/2,16); steel(P,8,a,a,b,4.6,2.6); Q.c.save(); poly(P,8,2.6); Q.c.clip(); block(-w/2,h/2-h*.16,w/2,h/2,'#d9931d' if gold else '#68637a'); Q.c.restore(); [rivet(q*(w/2-20),-h*.04,5.4) for q in(-1,1)]
        add('buy',500,180,lambda:big(480,156,True)); add('no',230,136,lambda:big(210,112,False))
        def price(): w,h=250,128; steel(cut_(-w/2,-h/2,w/2,h/2,14),7,IRON_,IRON_,'#d9d6e6',4.4,2.4); [rivet(q*(w/2-16),-27,4.8) for q in(-1,1)]; steel(cut_(-w/2+16,10,w/2-16,h/2-10,8),5,*Q.PLD,2.8,1.6)
        add('plate',270,150,price)
        for k,w in(('n',430),('f',430),('d',430),('r',590)): add('rib_'+k,w+130,110,lambda:ribbon(' ',0,0,w,k,46))
        for k,w in(('n',716),('f',440),('d',420),('r',620)): add('say_'+k,w+16,126,lambda:steel(cut_(-w/2,-55,w/2,55,14),8,*Q.PLD))
        def drop(): g=Q.c; g.new_path(); g.move_to(-1.5,-46); g.line_to(1.5,-46); g.line_to(3,40); g.curve_to(3,46,-3,46,-3,40); g.close_path(); g.set_source_rgb(.80,.88,1); g.fill()
        add('rain',12,100,drop)
        def soul(): g=Q.c; g.new_path(); g.move_to(0,-34); g.curve_to(4,-16,11,-8,11,4); g.arc(0,4,11,0,math.pi); g.curve_to(-11,-8,-4,-16,0,-34); g.close_path(); g.set_source_rgb(.62,1,.68); g.fill(); g.new_path(); g.arc(0,5,5.5,0,2*math.pi); g.set_source_rgb(.94,1,.94); g.fill()
        add('soul',30,80,soul); k=.9 if t=='hd' else .5; q0=bigfire(fb); h,w=q0[0].shape[:2]; QQ=4; W2,H2=clip.fit(w*k,QQ),clip.fit(h*k,QQ); FR=[cv2.warpAffine(q,np.float32([[k,0,0],[0,k,0]]),(W2,H2),flags=cv2.INTER_LINEAR) for q in q0]; A.extra['fire']=clip.save(OUT+'/'+t,'cf_fire',FR,True,list(range(0,48,4)),k,QQ,w*k/2,h*k); A.extra['fireg']=json.load(open('/tmp/bc/fireg_%s.json'%t)); A.extra['crowd']=cr; A.save(OUT+'/'+t)
print('OK',K,flush=True)
