"""What stands and flies in the FLOODED ARENA.   cd blender; python3 ../game_w/tools/ex_flood.py ../game_w/raw      -> raw/hd and raw/sd: flood.json and
flood_gain      how much a bolt brightens every spot of the arena          flow_flood_clouds   the three banks of clouds: tone, ink, cover (never squeezed: it is a table, not a picture)
flood_ship, flood_oars   72 pictures as keys and maps       flood_0   the raft, his bones       flood_zap   he is struck: 44 pictures"""
import sys,os,json,math; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.getcwd()]; OUT=os.path.abspath(sys.argv[1]); ONLY=sys.argv[2:]; sys.argv=['x']
import cv2,numpy as np,random; from film import *; import floodfilm as L,clip; from pack import Atlas
FD='../flood/'; TIERS=(('hd',1.),('sd',.55)); on=lambda n:not ONLY or n in ONLY; rs=lambda im,z:im if z==1 else cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
J={t:(json.load(open(OUT+'/%s/flood.json'%t)) if os.path.exists(OUT+'/%s/flood.json'%t) else {}) for t,_ in TIERS}
def frames(P,box,k,q=4):          # cut to its box, scaled, a whole number of map steps
    x0,y0,x1,y1=box; w,h=clip.fit((x1-x0)*k,q),clip.fit((y1-y0)*k,q); return [cv2.warpAffine(im[y0:y1,x0:x1],np.float32([[k,0,0],[0,k,0]]),(w,h),flags=cv2.INTER_AREA if k<.8 else cv2.INTER_LINEAR) for im in P]
def box(P,m=3): a=np.max([p[...,3] for p in P],0); ys,xs=np.where(a>4); return max(0,xs.min()-m),max(0,ys.min()-m),min(a.shape[1],xs.max()+1+m),min(a.shape[0],ys.max()+1+m)
# the waves: the very numbers they were modelled with (flood_water2.py), and three rows more for tall windows
WL,CH,PIT,FPX=1.15,1.75,math.radians(12.5),1040.; rows=[]
for k,sy in enumerate([802,818,842,876,922,982,1056,1150,1268,1415]):
    D=(CH-WL)/math.tan(math.atan((sy-540)/FPX)-PIT); u=D*math.sqrt(1+math.tan(PIT)**2)/FPX*.98; q=k/6; r=random.Random(40+k); rows.append([round(v,6) for v in(D,(150+430*q**1.15)*u,(5.0+21*q**1.15)*u*1.0,r.random(),1 if k%2 else -1,min(1,q))])
for t,z in TIERS: J[t].update(rows=rows,cam=[WL,CH,PIT,FPX])
iv=cv2.imread(FD+'arena/iv.png',0); e=np.array([np.where(iv[:400,x]>127)[0].max()+1 if (iv[:400,x]>127).any() else 0 for x in range(0,1920,30)]+[0]); e[-1]=e[-2]
for t,z in TIERS: J[t]['edge']=[int(v) for v in e]
if on('gain'):
    gm=np.load(FD+'arena/gm.npy').astype(np.float32)/32-1; g=np.zeros((H,W,3),np.float32); g[:len(gm)]=np.clip(gm,0,1.6)/1.6
    for t,z in TIERS: q=cv2.resize(g[:860],(int(1920*.36*(1 if z==1 else .7))//4*4,int(860*.36*(1 if z==1 else .7))//4*4),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+'/%s/flood_gain.png'%t,(q*255+.5).astype(np.uint8))
if on('clouds'):
    for t,z in(('hd',.74),('sd',.44)):
        Y=0; P=[]; lay={}
        for k in 'fmb':
            q=np.load(FD+'sky/%s.npz'%k); im=np.dstack([q['a'],q['ink'],q['tone']]); h,w=im.shape[:2]; W2,H2=int(round(w*z)),int(round(h*z)); big=np.hstack([im[:,-8:],im,im[:,:8]]); s=cv2.resize(big,(int(round((w+16)*z)),H2),interpolation=cv2.INTER_AREA); m=s.shape[1]; o=(m-W2)//2; s=s[:,o:o+W2]; s[...,2]=np.where(s[...,2]>127,255-(255-s[...,2])//16*16,s[...,2]//16*16); lay[k]=[w,h,W2,H2,Y]; P.append(s); Y+=H2+2
        w=max(p.shape[1] for p in P)+2; pg=np.zeros((Y,w,3),np.uint8)
        for p,k in zip(P,'fmb'): y=lay[k][4]; pg[y:y+p.shape[0],:p.shape[1]]=p; pg[y:y+p.shape[0],p.shape[1]:p.shape[1]+2]=p[:,:2]
        cv2.imwrite(OUT+'/%s/flow_flood_clouds.png'%t,pg); J[t]['clouds']=dict(size=[w,Y],lay=lay); print('clouds',pg.shape)
if on('ship'):
    q=np.load(FD+'ship/pics.npz')
    for n,P,kh,ks,g in(('ship',q['p'],1.,.6,6),('oars',q['o'],1.,.6,4)):
        b=box(P,4); K=json.load(open(FD+'ship/keys.json'))
        for t,k in(('hd',kh),('sd',ks)): J[t][n]=clip.save(OUT+'/'+t,'flood_'+n,frames(P,b,k),True,list(range(0,72,g)),k,4,-b[0]*k,-b[1]*k)
    for t,_ in TIERS: J[t]['oar']=[[[round(v,1) for v in p] for p in K[str(i)]['oar']] for i in range(0,72)]; J[t]['ends']=[[round(K[str(i)][n][0],1) for n in('bow','stern')] for i in range(72)]
if on('raft'):
    from floodmix import ship as SH; r=(np.clip(SH(FD+'raft',[v*2.1 for v in(.235,.158,.125)],[v*2.4 for v in(.26,.20,.17)],'#070914',.15,3.0,5.2),0,1)*255+.5).astype(np.uint8); Jn=json.load(open(FD+'zap/joints.json')); S=object.__new__(L.Flood); B=[]
    for i in(3,12):          # his bones: the dark shape with a light rim, and the skeleton in it (floodfilm.struck)
        im=cv2.imread(FD+'zap/z_%03d_i.png'%i,-1); a=im[...,3]; e_=cv2.subtract(cv2.dilate(a,np.ones((9,9),np.uint8)),a); q=np.dstack([cv2.convertScaleAbs(a,alpha=v/255) for v in(118,46,26)]+[a]); ew=np.dstack([cv2.convertScaleAbs(e_,alpha=v/255) for v in(255,226,190)]+[e_]); q=cv2.add(q,ew); L.Flood.bones(S,Jn[str(i)]); SF.flush(); s=SA[:q.shape[0],:q.shape[1]]; q=cv2.add(cv2.multiply(q,cv2.merge([255-s[...,3]]*4),scale=1/255),s); SA[:]=0; SF.mark_dirty(); B.append(q)
    for t,z in TIERS:
        A=Atlas('flood',z,1700); A.add('raft',rs(r,z),320*z,150*z)
        if t=='hd': [A.add('bones%d'%i,rs(q,.6),540*.6,980*.6) for i,q in enumerate(B)]; A.extra['z']=dict(bones0=.6,bones1=.6)
        j=A.save(OUT+'/'+t); os.remove(OUT+'/%s/flood.json'%t); J[t].update({n:j[n] for n in j})
    J['hd']['tip']=[[round(Jn[str(i)]['tip'][0]-540,1),round(Jn[str(i)]['tip'][1]-980,1)] for i in range(18)]; J['hd']['head']=[[round(Jn[str(i)][n][m]-(540,980)[m],1) for n in('hd','ua1','ua2') for m in(0,1)] for i in range(0,44,4)]
if on('zap'):
    P=[load(FD+'zap/z_%03d_i.png'%i) for i in range(44)]; b=box(P); k=.7; J['hd']['zap']=clip.save(OUT+'/hd','flood_zap',frames(P,b,k),False,[0,6,8,15,18,20,21,23,25,27,28,29,30,31,32,33,35,37,39,41,43],k,4,(540-b[0])*k,(980-b[1])*k)
_w=json.load(open('../ways/idle_shield.json')); J['hd']['arm']=[[round(v[0][0]-260,1),round(v[0][1]-800,1),round(v[1][0],1),round(v[1][1],1),round(-v[2][0],1),round(-v[2][1],1)] for v in(_w[str(i)] for i in range(96))]          # his shield, from his feet: middle, right, down
for t,_ in TIERS: json.dump(J[t],open(OUT+'/%s/flood.json'%t,'w'),separators=(',',':'))
print('OK',list(J['hd']))
