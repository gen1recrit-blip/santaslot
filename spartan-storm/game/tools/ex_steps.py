"""What the bigger wins need besides BIG WIN (bigwins.py): the stone and the bronze tablet, the helmet on it, laurel and chips, and both knights throwing up their swords.
cd ../blender && python3 ../game_m/tools/ex_steps.py <out dir> <pixels per film pixel>      st_0.png + st.json, stb_*.png, stg_*.png, flow_stb.png, flow_stg.png, steps.json"""
import sys,os,json,math,random; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT,K=sys.argv[1],float(sys.argv[2]); sys.argv=['x']; os.makedirs(OUT,exist_ok=True)
import film as F,bigwins as B,cv2,numpy as np; from bigwins import *; import clip; from pack import Atlas,cut
Q=5
def matte(draw):          # from black and from white, fire and all
    r=[]
    for v in(0,255): o=np.full((F.H,F.W,3),v,np.uint8); draw(o); r.append(o.astype(np.int16))
    a=np.clip(np.maximum(255-(r[1]-r[0]).min(-1),r[0].max(-1)),0,255); return np.dstack([r[0],a]).astype(np.uint8)
def move(name,L,keys,box,foot):          # L: functions that draw; box: x0,y0,x1,y1 on the screen; foot: his place on the ground there
    x0,y0,x1,y1=box; FR=[]; w,h=clip.fit((x1-x0)*K,Q),clip.fit((y1-y0)*K,Q)
    for d in L: q=matte(d)[y0:y1,x0:x1]; q=cv2.GaussianBlur(q,(0,0),.42/K) if K<.7 else q; FR.append(cv2.warpAffine(q,np.float32([[K,0,0],[0,K,0]]),(w,h),flags=cv2.INTER_AREA if K<.7 else cv2.INTER_LINEAR))
    U=np.zeros((h,w),np.uint8); [np.maximum(U,q[...,3],out=U) for q in FR]; ys,xs=np.where(U>5); a0,a1=max(0,xs.min()-4)//Q*Q,min(w,(xs.max()+5+Q-1)//Q*Q); b0,b1=max(0,ys.min()-4)//Q*Q,min(h,(ys.max()+5+Q-1)//Q*Q); print(name,'touches the edge' if (xs.min()<2 or xs.max()>w-3 or ys.min()<1) else '',a0,a1,b0,b1,w,h)
    return clip.save(OUT,name,[q[b0:b1,a0:a1].copy() for q in FR],False,keys,K,Q,(foot[0]-x0)*K-a0,(foot[1]-y0)*K-b0)
SX=300          # the gold one is drawn further to the left, so that nothing of him leaves the picture
def gold_(k):
    def d(o): p=FT+'a_cheer_%03d_i.png'%k; q=load(p); M=[[1.,0,GX-SX-540],[0,1,GY-980]]; paste(o,q,M); fire(o,eyef(p),M,.45,GFIRE)
    return d
def black_(j): return lambda o:put_(o,'b','cheer',j,np.array([[1.,0,200],[0,1,0],[0,0,1]]))
R={'k':K}
R['b']=move('stb',[black_(j) for j in list(range(30))+[14]],[0,2,4,6,8,10,12,14,18,22,26,30],(0,0,800,1010),(XB+200,GY))
R['g']=move('stg',[gold_(k) for k in list(range(34))+list(range(75,100))],[0,3,6,9,12,15,17,21,25,29,33,34,39,44,49,54,58],(GX-SX-420,0,GX-SX+420,1010),(GX-SX,GY))
A=Atlas('st',K,2048); rs=lambda q,z:cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
A.add('slab',rs(spr(STONE['p']),STONE['z']*K)); A.add('bronze',rs(spr(BRONZE['p']),BRONZE['z']*K)); im=spr('../renders/tv_helmet_f.png'); q=rs(im,.172*K); A.add('helm',q,q.shape[1]/2,q.shape[0])
def shot(draw,w,z):          # draw() round the middle, z pixels a unit
    n=int(w*z)//2*2+2; c.save(); c.set_matrix(C.Matrix(z,0,0,z,n/2,n/2)); draw(); c.restore(); c.set_matrix(C.Matrix()); SF.flush(); q=SA[:n,:n].copy(); SA[:]=0; SF.mark_dirty(); return q
A.add('sprig',shot(lambda:MW.sprig(0,0,44.,0.),110,K*1.3)); r=random.Random(3)
for i in range(6):
    m=4+i%2; P=[(math.cos(tw*k/m)*15*r.uniform(.7,1.15),math.sin(tw*k/m)*15*r.uniform(.6,1.)) for k in range(m)]
    def chip(): c.new_path(); [(c.move_to if k==0 else c.line_to)(*p) for k,p in enumerate(P)]; c.close_path(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgb(*((.98,.84,.61),(.80,.60,.38),(.42,.29,.24))[i%3]); c.fill()
    A.add('chip%d'%i,shot(chip,46,K*1.3))
print(A.save(OUT))
r=random.Random(7); L=[]          # the laurel, the same twigs as in the film (bigwins.leaves)
for i in range(34): per=r.uniform(2.6,3.7); d=r.uniform(0,2.6); x=r.uniform(30,W-30); sw=r.uniform(24,60); ph=r.uniform(0,tw); sz=r.uniform(25,36); v=r.uniform(1.4,2.4); L.append([round(q,3) for q in(per,d,x,sw,ph,sz,v)])
R['leaves']=L; r=random.Random(4); R['front']=[[round(tw*(i+r.uniform(-.3,.3))/24,4),round(r.uniform(.13,.23),4),round(r.uniform(-.05,.05),4)] for i in range(24)]          # and the edge of the night (Storm.front)
r=random.Random(6); P=[((i+.5+r.uniform(-.34,.34))/4,.10+.80*(j+.5+r.uniform(-.30,.30))/3) for j in range(3) for i in range(4)]; r=random.Random(9)          # how the stone breaks (shards() and tabs())
R['shards']=[[round(v,3) for v in(x,y,r.uniform(1.5,2.3),r.uniform(-60,60),r.uniform(.8,1.4),r.uniform(140,420),r.uniform(-230,230))] for x,y in P]
json.dump(R,open(OUT+'/steps.json','w'),separators=(',',':')); print('steps.json',os.path.getsize(OUT+'/steps.json'))
