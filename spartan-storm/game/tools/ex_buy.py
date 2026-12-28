"""The bonus buy menu, FOUR GATES: stones and boards, the iron that rattles, the worlds behind, plates and buttons, all from blender/buymenu_film.py.
cd ../blender && python3 ../game/tools/ex_buy.py <out dir> <pixels per unit> <map step>"""
import sys,os,json,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); OUT,Z,QQ=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); sys.argv=['x','none']
import buymenu_film as B,cv2,numpy as np,clip; from buymenu_film import *; from pack import Atlas
A=Atlas('buy',Z,2048 if Z>.7 else 1024); rs=lambda q,z:cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
# a gate stands on its middle at the foot of its board (YE); the hole is clear. Drawn twice as big, then brought down
for i,k in enumerate(ORDER): q=rs(unit(i,2),Z/2); A.add('u_'+k,q,BX0*Z,(YE-BY0)*Z)
def draw(w,h,f,z=Z):
    with on(w,h,2,-w/2,-h/2) as a: f()
    return rs(a,z/2)
def plate_():
    w,h=212,98; steel(cut(-w/2,-h/2,w/2,h/2,12),6,IRON_,IRON_,'#d9d6e6',4.2,2.4); [rivet(q*(w/2-14),-20,4.4) for q in(-1,1)]; steel(cut(-w/2+15,9,w/2-15,h/2-8,7),5,'#2b2733','#201c27','#8b8798',2.6,1.6)
mid=lambda q:(q.shape[1]/2,q.shape[0]/2); q=draw(PLW,PLH,plate_); A.add('plate',q,*mid(q))
def ask():
    b=22; x0,x1,y0,y1=-QW/2,QW/2,-QH/2,QH/2; planks(x0+b,y0+b,x1-b,y1-b,4,9); woodframe(x0,y0,x1,y1,b,77,4.2,2.3)
q=draw(QW+60,QH+60,ask); A.add('ask',q,*mid(q)); QH=430; q=draw(QW+60,QH+60,ask); A.add('ask2',q,*mid(q)); QH=300          # the taller one also says what the bonus does (phones)
def btn(gold):
    w,h=208,88; col,rim=('#f9c22e','#fff0b4') if gold else (IRON_,'#d9d6e6'); steel(cut(-w/2,-h/2,w/2,h/2,12),6,col,col,rim,4.6,2.4)
    if gold: c=B.c; c.save(); poly(cut(-w/2,-h/2,w/2,h/2,12),6,2.6); c.clip(); block(-w/2,h/2-15,w/2,h/2,'#d9931d'); c.restore()
    [rivet(q*(w/2-15),0,4.6) for q in(-1,1)]
for n,g in(('yes',True),('no',False)): q=draw(230,110,lambda:btn(g)); A.add(n,q,*mid(q))
q=draw(96,96,lambda:closex(0,0)); A.add('x',q,*mid(q)); q=draw(500,110,lambda:steel(cut(-235,-44,235,44,14),8,'#2b2733','#201c27','#8b8798')); A.add('line',q,*mid(q)); q=draw(76,76,lambda:steel(rect(-30,-30,30,30),10,IRON_,IRON_,'#d9d6e6',3.2,2.2)); A.add('key',q,*mid(q))
# RANDOM FIGHT: the light behind the iron, and the iron by itself (it is thrown about). Window units: its middle at the top of the window, 292 x 378
hm=hole(); a0=B.blows; back=[]
def split(t):          # iron() draws light and bars in one go: the bars are what does not change when the light does
    return iron(t).astype(np.int16)
src=open('buymenu_film.py').read(); body=src[src.index('def iron('):src.index('# ------------------------------------------------------------------ the three worlds')]
light=body.replace('def iron(','def light_(').split("        c.translate(3.0*B_")[0]+'    return a[...,:3].copy()\n'
bars=body.replace('def iron(','def bars_(').replace("q('#5a1a22')","None",1); i=bars.index('        for j,(hw,top,col)'); j=bars.index('        c.translate(3.0*B_'); bars=bars[:i]+bars[j:]; bars=bars.replace('return a[...,:3].copy()','return a.copy()').replace('with on(WW,WH,1.,-RI,0) as a:','with on(WW+60,WH+40,2.,-RI-30,-20) as a:').replace('c.new_path(); c.rectangle(-RI-4,-4,WW+8,WH+8); None','None'); exec(light+bars,B.__dict__)
d=cv2.dilate(hm,np.ones((7,7),np.uint8)); cutm=lambda im:np.dstack([cv2.multiply(im,cv2.merge([d]*3),scale=1/255),d])
W2,H2=clip.fit(WW*Z,QQ),clip.fit(WH*Z,QQ); M=np.float32([[Z,0,0],[0,Z,0]]); wp=lambda q:cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.42/Z) if Z<.8 else q,M,(W2,H2),flags=cv2.INTER_LINEAR)
q=rs(B.bars_(0.),Z/2); A.add('iron',q,(RI+30)*Z,20*Z); J={}
# the light breathes slowly: a loop of 4 s, 8 pictures
FR=[wp(cutm(B.light_(k/24*(2*math.pi*round(5.1*4/(2*math.pi))/(5.1*4))))) for k in range(96)]; J['r']=clip.save(OUT,'buy_r',FR,True,list(range(0,96,12)),Z,QQ)
for k in 'nfd':
    L=np.load(LIVE+k+'.npy',mmap_mode='r'); e=lambda a,b:float(np.abs(L[a].astype(np.int16)-L[b]).mean()); best=min(range(72,121,24),key=lambda n:e(n,0)); print(k,'loop',best,'jump',round(e(best,0),2),'next',round(e(1,0),2)); n=best; FR=[wp(cutm(np.array(L[i]))) for i in range(n)]; J[k]=clip.save(OUT,'buy_'+k,FR,True,list(range(0,n,8)),Z,QQ)
A.extra.update(clips=J,win=[WW,WH,RI,YS-RI,YE],gx=GX,pw=PW,ply=PLY); A.save(OUT)
