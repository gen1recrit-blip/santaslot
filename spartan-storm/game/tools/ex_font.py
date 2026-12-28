"""Both typefaces as distance pictures: letters stay sharp at any size and take almost no memory.   python3 ex_font.py <out dir>
red = Cinzel (the gold lettering), green = Fredoka (the control bar). 0.5 is the edge, the range is RG em each way."""
import sys,os,json,math,numpy as np,cv2; from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
OUT=sys.argv[1]; FD='/home/claude/gladiator/fonts/'; os.makedirs(OUT,exist_ok=True); RG=.17; SS=640.          # working size: pixels for one em
CUR='$€£¥₹₩₽₫₱₺₦₿₴₡₲₵₸฿'
SETS=[('c',FD+'Cinzel-Black.ttf',"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,+-!%':&/$€£¥",84.),('f',FD+'Fredoka-Bold.ttf',"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,+-!?%':;&/()×#*"+CUR,56.)]
def glyph(gs,cm,em,ch):
    p=DecomposingRecordingPen(gs); g=gs[cm[ord(ch)]]; g.draw(p); C=[]; cur=None; pts=[]
    bez=lambda P,n=24:[tuple(sum(math.comb(len(P)-1,i)*(1-t)**(len(P)-1-i)*t**i*P[i][k] for i in range(len(P))) for k in(0,1)) for t in np.linspace(0,1,n+1)[1:]]
    for op,a in p.value:
        if op=='moveTo': pts=[a[0]]; cur=a[0]
        elif op=='lineTo': pts.append(a[0]); cur=a[0]
        elif op=='curveTo': pts+=bez([cur]+list(a)); cur=a[-1]
        elif op=='qCurveTo':
            for j in range(len(a)-1): h=a[j]; e=a[j+1] if j==len(a)-2 else ((a[j][0]+a[j+1][0])/2,(a[j][1]+a[j+1][1])/2); pts+=bez([cur,h,e]); cur=e
        else: C.append(np.array(pts,float)/em); pts=[]
    return C,g.width/em
def inside(C,x0,y0,w,h):          # how often the outline goes round each point, row by row: an outline that crosses itself (the 8) stays whole. Filling it the ordinary way cut a hole at each crossing
    s=np.zeros((h,w+1),np.int32); ys=np.arange(h)
    for P in C:
        X=P[:,0]*SS-x0; Y=y0-P[:,1]*SS; X2=np.roll(X,-1); Y2=np.roll(Y,-1)
        for xa,ya,xb,yb in zip(X,Y,X2,Y2):
            if ya==yb: continue
            lo,hi=min(ya,yb),max(ya,yb); r=ys[max(0,int(math.ceil(lo))):max(0,min(h,int(math.ceil(hi))))]
            if len(r)==0: continue
            c=np.clip(np.ceil(xa+(r-ya)*(xb-xa)/(yb-ya)),0,w).astype(int); np.add.at(s,(r,c),1 if yb>ya else -1)
    return np.cumsum(s,1)[:,:w]!=0
L=[]; MET={}
# signs Fredoka does not have (won, rupee, ruble, peso, dong, lira ...): from Montserrat ExtraBold, as tall as Fredoka's own capitals, corners rounded. Without them the game wrote a minus
from fontTools.varLib.instancer import instantiateVariableFont as inst_
SGN=inst_(TTFont('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'),{'wght':800}); SG=(SGN.getGlyphSet(),SGN.getBestCmap(),SGN['head'].unitsPerEm)
cap=lambda gs,cm,em:max(P[:,1].max() for P in glyph(gs,cm,em,'H')[0])
def soft_(m,r): d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)>r; return cv2.distanceTransform((~d).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)<=r
for ci,(nm,fp,chars,PX) in enumerate(SETS):
    f=TTFont(fp); gs,cm,em=f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm; miss=[c for c in chars if ord(c) not in cm]; print(nm,'not in the font:',''.join(miss)); G={}
    for ch in chars:
        far=nm=='f' and ord(ch) not in cm and ord(ch) in SG[1]
        if ord(ch) not in cm and not far: continue
        C,adv=glyph(*(SG if far else (gs,cm,em)),ch)
        if far: z=cap(gs,cm,em)/cap(*SG); C=[P*z for P in C]; adv*=z
        if nm=='c' and ch=='+':          # the plus of this lettering is so thin that it reads as a minus on a phone: the fat one of film.path()
            l,t=.27,.085; C=[np.array([(.31+u,.345+v) for u,v in((-t,-l),(t,-l),(t,-t),(l,-t),(l,t),(t,t),(t,l),(-t,l),(-t,t),(-l,t),(-l,-t),(-t,-t))])]; adv=.62
        if not C: G[ch]=[round(adv,4)]; continue
        A=np.vstack(C); x0,y1=A[:,0].min()-RG,A[:,1].max()+RG; w=int(math.ceil((A[:,0].max()+RG-x0)*PX))+1; h=int(math.ceil((y1-A[:,1].min()+RG)*PX))+1; k=SS/PX; W,H=int(w*k)+2,int(h*k)+2; m=inside(C,x0*SS,y1*SS,W,H); m=soft_(m,SS*.022) if far else m
        if not m.any(): print('empty',ch); continue
        d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)-cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE); xs=(np.arange(w)+.5)*k-.5; ys=(np.arange(h)+.5)*k-.5; mx,my=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32)); q=cv2.remap(cv2.GaussianBlur(d,(0,0),k*.25),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); v=np.clip(.5+q/SS/(2*RG),0,1); L.append((ci,ch,(v*255+.5).astype(np.uint8))); G[ch]=[round(adv,4),round(x0,4),round(y1,4),w,h]
    MET[nm]=dict(px=PX,g=G,ci=ci)
# each colour channel is packed by itself
WD=512 if len(sys.argv)<3 else int(sys.argv[2]); HT=0; pos={}
for ci in(0,1):
    x=y=rh=0
    for c_,ch,v in sorted([q for q in L if q[0]==ci],key=lambda q:-q[2].shape[0]):
        h,w=v.shape
        if x+w+1>WD: x=0; y+=rh+1; rh=0
        pos[(ci,ch)]=(x,y); x+=w+1; rh=max(rh,h); HT=max(HT,y+h+1)
HT=(HT+3)//4*4; im=np.zeros((HT,WD,3),np.uint8)
for ci,ch,v in L: x,y=pos[(ci,ch)]; im[y:y+v.shape[0],x:x+v.shape[1],2-ci]=v; MET['cf'[ci]]['g'][ch]+=[x,y]
cv2.imwrite(OUT+'/sdf_0.png',im); json.dump(dict(p=[['sdf_0.png',WD,HT]],rg=RG,fonts=MET),open(OUT+'/sdf.json','w'),separators=(',',':'),ensure_ascii=False); print('letters',WD,'x',HT,'%.1f MB'%(WD*HT*4/1048576))
