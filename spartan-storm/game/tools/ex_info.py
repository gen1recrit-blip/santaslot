"""The little pictures of the info pages, cut out of the pages the film code draws.   cd ../blender && python3 ../game/tools/ex_info.py     -> ../game/raw/info/*.webp"""
import sys,os; sys.path.insert(0,os.getcwd()); BAR=sys.argv[1:]==['bar']; sys.argv=['x']          # 'bar': only the two pictures of the bar
import infopages as I,cv2,numpy as np; from PIL import Image
O='/home/claude/gladiator/game/raw/info/'; os.makedirs(O,exist_ok=True); R=[]; rim=I.rim
def rim_(o,x,y,w,h,b=13): rim(o,x,y,w,h,b); R.append((int(x)-b-4,int(y)-b-4,int(x+w)+b+4,int(y+h)+b+4))
bad=I.badge; I.rim=rim_; I.badge=lambda *a,**k:None; I.redsign=lambda *a,**k:None; L=I.LOOKS[2]; pic=type(L).picture
def pic_(s,o,r,h,f): y=pic(s,o,r,h,f); i=s.inset; R.append((int(r[0]+i),int(r[1]+i),int(r[2]-i),y)); return y
type(L).picture=pic_
def save(n,q,k,q_=86): q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGR2RGB)).save(O+n+'.webp',quality=q_,method=6); print(n,q.shape[1],q.shape[0],os.path.getsize(O+n+'.webp')//1024,'KB')
for i,N in(() if BAR else ((1,('win_1','win_2','win_3')),(2,('ch_1','ch_2','ch_3','ch_4')),(3,('clash',)),(4,('night','flood','free')))):
    R.clear(); o=I.page(i,2)
    for n,(x0,y0,x1,y1) in zip(N,R): save(n,o[y0:y1,x0:x1],.72 if i<3 else .8)
import shieldfull as SF_,buybtn as BB
def shieldpic(k,W2):          # the whole gold shield with the two words of the text file
    w=SF_._word2; SF_._word2=lambda s,*a,**q:w(W2[0] if s=='BUY' else W2[1],*a,**q)
    try: return BB.picture(2,k)
    finally: SF_._word2=w
I.badge=bad; I.shieldpic=shieldpic
for n_,so in(('bar',False),('bar_s',True)): o=I.page(5,2,so); d=I.load_(so); g=I.LOOKS[2]; x0,y0,x1,y1=g.draw(np.zeros((1080,1920,3),np.uint8),[(270,[1]),(0,[1]*5),(0,[1]*5)])[0][0]; k=g.inset; save(n_,o[int(y0+k):int(y1-k),int(x0+k):int(x1-k)],.72)
if BAR: sys.exit()
for s in('helmet','shield','sword','trident','cup','jug','horn','torch','shackles','gate'):
    im=cv2.imread('../renders/tv_%s_f.png'%s,-1); ys,xs=np.where(im[...,3]>20); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32); a=im[...,3:]/255; im[...,:3]*=a; k=190/max(im.shape[:2]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); a=np.maximum(im[...,3:],1)/255; im[...,:3]/=a; Image.fromarray(cv2.cvtColor(np.clip(im+.5,0,255).astype(np.uint8),cv2.COLOR_BGRA2RGBA)).save(O+s+'.webp',quality=88,method=6)
import shutil; [shutil.copy(I.INFO+f,'/home/claude/gladiator/game/src/win/'+f) for f in('pages.json','pages_social.json')]
print('all',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB')
