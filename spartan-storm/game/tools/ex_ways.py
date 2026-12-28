"""Pictures for the gates that open, the names of the three bonuses and the ways into them, each made by the films' own code (film.py, fx_gate.py, ways_in.py, into_bonus.py).
cd ../../blender && python3 ../game_f/tools/ex_ways.py        -> raw_fight/hd raw_fight/sd (png + json); then node tools/fight_files.mjs makes them small and puts them on the list
Drew, 28 Dec: no rays behind the gates. They open with crumbs of stone and two puffs of dust only; GATE_LIGHT=1 brings the light back. ONLY=gates makes nothing but the gates"""
import sys,os; sys.path.insert(0,os.getcwd()); sys.argv=['x']; G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,G+'/tools')
import film as F; from film import *; import ways_in as WI, into_bonus as IB; from pack import Atlas
LIGHT=os.environ.get('GATE_LIGHT','0')!='0'
def small(im,z): return im if z==1 else cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC)
def matte(fn,x0,y0,x1,y1):
    B=np.zeros((H,W,3),np.uint8); D=np.full((H,W,3),255,np.uint8); fn(B); fn(D); B=B[y0:y1,x0:x1]; d=cv2.subtract(D[y0:y1,x0:x1],B); a=255-cv2.min(cv2.min(d[...,0],d[...,1]),d[...,2]); a=cv2.max(a,B.max(-1)); return np.dstack([B,a])
def plain_(g,o,x,y,u):
    g['crumb'](o,x,y,u,.18,5,8); g['crumb'](o,x,y,u,.34,6,10)
    if .52<u<.92: g['puff'](o,x-120,y+214,.44,(u-.52)/.40,4); g['puff'](o,x+120,y+214,.44,(u-.52)/.40,5)
def gates(tier,k,fps=24):
    A=Atlas('gopen',k,2048); g=dict(vars(F)); exec(open('fx_gate.py').read(),g); fx=g['FX']['opens'] if LIGHT else (lambda o,x,y,u,top,im: plain_(g,o,x,y,u) if top else None); K=156*.97/(.60*512); n=int(1.24*fps)+1; R=int(205*k)
    for i in range(n):
        u=i/fps; im=pre(FT+'mv/gate/opens_%02d.png'%max(0,min(36,int(u*30+1e-6)))); q=K*k; s=small(im,q); h,w=s.shape[:2]
        def dr(o):
            def f(top):
                if u>0: z=k*K/1.42; F.BM[:]=[z,960.,540.]; c.set_matrix(C.Matrix(z,0,0,z,960,540)); g['BM'][:]=F.BM; fx(o,0,0,min(u,1.08),top,im); space(False)
            f(0); paste(o,s,[[1,0,960-w/2],[0,1,540-h/2]]); f(1)
        A.add('open',matte(dr,960-R,540-R,960+R,540+R),R,R,i,th=6)
    im=pre(FT+'mv/gate/opens_36.png'); s=small(im,K*k); A.add('opened',s)          # open, as the board carries them away
    A.extra['fps']=fps; A.save(G+'/raw_fight/'+tier)
pre=F._spr
def titles(tier,k,L):
    A=Atlas('title_'+L.lower(),k,2048); Z={}
    for n,cy in(('one',-210),('two',-60),('rib',72)): im=small(pre('../renders/title_%s_%s.png'%(L,n)),k/1.5); A.add(n,im,580*k,(410+cy)*k)
    for n,cy in(('one',-210),('two',-60)): m=cv2.imread('../renders/title_%s_%s_m.png'%(L,n),0); m=small(cv2.merge([m]*4),k/3); A.add(n+'_m',m,580*k/2,(410+cy)*k/2); Z[n+'_m']=k/2
    A.extra['z']=Z; A.save(G+'/raw_fight/'+tier)
def big(tier,kg,kd,kt,ks):
    im=WI.gate()[:,298:602]; A=Atlas('gate',kg,2048); im=small(im,kg); A.add('col',im,152*kg,1240*kg); A.save(G+'/raw_fight/'+tier)          # one of its seven bars with all that belongs to it: the gate is as wide as the screen needs. Its point: middle of the bar, lower edge of the closed part
    d=small(IB.plain('C'),kd); A=Atlas('doors',kd,2048,0); A.add('both',d,1040*kd,880*kd); A.save(G+'/raw_fight/'+tier)
    A=Atlas('shield',1.,2048); Z={}
    for (im,r),z in zip(IB.shields(),ks): im=small(im,z); A.add('r%d'%r,im); Z['r%d'%r]=r*z
    A.extra['z']=Z; A.save(G+'/raw_fight/'+tier)
for tier,a in(('hd',(.8,1.25,1.,.8,(.85,1,1))),('sd',(.6,.85,.62,.5,(.5,.7,.8)))):
    gates(tier,a[0])
    if os.environ.get('ONLY')=='gates': continue
    [titles(tier,a[1],L) for L in 'ABC']; big(tier,a[2],a[3],None,a[4])
if os.environ.get('ONLY')=='gates': sys.exit()
import random as R_
def lines(s): r=R_.Random(s); return [round(tw*i/22+r.uniform(-.1,.1),4) for i in range(22)]
rr=R_.Random(3); ray=[]
for j in range(34): a=tw*j/34+rr.uniform(-.05,.05); w=rr.uniform(.012,.045); ray.append([round(a,4),round(w,4),round(rr.uniform(150,330)),round(rr.uniform(150,330))])
json.dump(dict(lines=[lines(7),lines(27)],rays=ray),open(G+'/raw_fight/extra.json','w'))
