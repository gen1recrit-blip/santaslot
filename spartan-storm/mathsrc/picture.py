"""draws ../sheets/Payout options.png from the simulation runs (report.py). Not one number is typed in here.   python3 picture.py [out.png]"""
import sys,math,os; import numpy as np,cv2,cairocffi as C
from report import data,SY,H
F1,F2=f'{H}/../fonts/Cinzel-Black.ttf',f'{H}/../fonts/Fredoka-Bold.ttf'; W=1920; tw=2*math.pi; _F={}
hexc=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5)); GOLD,WHITE,SOFT=(1,.84,.29),(1,1,1),hexc('#c9cbd8'); INK=(.035,.033,.055)
def glyphs(font):
    if font not in _F:
        from fontTools.ttLib import TTFont; f=TTFont(font); _F[font]=(f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm)
    return _F[font]
def width(s,z,sp,font): gs,cm,em=glyphs(font); return sum((gs[cm[ord(ch)]].width if ch!=' ' else em*.30)+sp*em for ch in s)*z/em-sp*z
def path(c,s,z,x,y,sp,font):          # x: left end, y: baseline
    from fontTools.pens.recordingPen import DecomposingRecordingPen as RP; gs,cm,em=glyphs(font); k=z/em; c.new_path()
    for ch in s:
        if ch!=' ':
            p=RP(gs); gs[cm[ord(ch)]].draw(p); q=lambda v:(x+v[0]*k,y-v[1]*k)
            for op,a in p.value:
                if op=='moveTo': c.move_to(*q(a[0])); cur=a[0]
                elif op=='lineTo': c.line_to(*q(a[0])); cur=a[0]
                elif op=='curveTo': c.curve_to(*q(a[0]),*q(a[1]),*q(a[2])); cur=a[2]
                elif op=='qCurveTo':
                    for j in range(len(a)-1): h=a[j]; e=a[j+1] if j==len(a)-2 else ((a[j][0]+a[j+1][0])/2,(a[j][1]+a[j+1][1])/2); c.curve_to(*q((cur[0]+2/3*(h[0]-cur[0]),cur[1]+2/3*(h[1]-cur[1]))),*q((e[0]+2/3*(h[0]-e[0]),e[1]+2/3*(h[1]-e[1]))),*q(e)); cur=e
                else: c.close_path()
        x+=((gs[cm[ord(ch)]].width if ch!=' ' else em*.30)+sp*em)*k
def text(c,s,x,y,z,col=WHITE,al='c',font=F2,sp=.01,line=0,fit=None):
    w=width(s,z,sp,font)
    if fit and w>fit: z*=fit/w; w=fit
    path(c,s,z,x-(w/2 if al=='c' else w if al=='r' else 0),y+z*.36,sp,font)
    if line: c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*INK); c.set_line_width(line); c.stroke_preserve()
    c.set_source_rgb(*col); c.fill(); return w
def box(c,x,y,w,h,r): c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def plate(c,x,y,w,h,top='#2b2733',bot='#201c27',rim='#8b8798',r=16):          # the plate of the control bar: ink line, two dark tones, light rim
    box(c,x-5,y-5,w+10,h+10,r+4); c.set_source_rgb(*INK); c.fill(); box(c,x,y,w,h,r); g=C.LinearGradient(0,y,0,y+h); g.add_color_stop_rgb(0,*hexc(top)); g.add_color_stop_rgb(1,*hexc(bot)); c.set_source(g); c.fill()
    box(c,x+2.5,y+2.5,w-5,h-5,r-2); g=C.LinearGradient(0,y,0,y+h); k=hexc(rim); g.add_color_stop_rgba(0,*k,1); g.add_color_stop_rgba(.3,*k,.45); g.add_color_stop_rgba(1,*k,.6); c.set_source(g); c.set_line_width(3); c.stroke()
def pic(c,kind,cx,cy,s):
    p=cv2.imread(f'{H}/../renders/tv_{kind}_f.png',-1); a=p[...,3]; ys,xs=np.where(a>8); p=p[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=s/max(p.shape[:2]); a=p[...,3:].astype(np.float32)/255; q=np.dstack([p[...,:3]*a,p[...,3:]]).astype(np.uint8); q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); q=np.ascontiguousarray(q)
    im=C.ImageSurface.create_for_data(memoryview(q.reshape(-1)),C.FORMAT_ARGB32,q.shape[1],q.shape[0],q.shape[1]*4); c.set_source_surface(im,cx-q.shape[1]/2,cy-q.shape[0]/2); c.paint(); im.finish()
def every(n):          # how often, in plain words
    if n is None: return 'not seen yet'
    if n>=9.5e5: return f'{n/1e6:.1f} million'
    if n>=1000: k=10**(len(str(int(n)))-2); return f'{round(n/k)*k:,.0f}'
    return f'{n:.0f}' if n>=20 or abs(n-round(n))<.05 else f'{n:.1f}'
X=lambda v:f'{v:g}x'
def nice(v):          # a pay in x, no false precision
    return f'{v:.1f}x' if v<10 else f'{v:.0f}x'
def draw(out,V='ABC',note=''):
    D={v:data(v) for v in V}; L,CW,GAP,TOP=520,424,14,262; LX=58; CX=[LX+L+CW/2+i*(CW+GAP) for i in range(3)]; B=D['B']; b=B['base']; bc=B['c']; buys=(('random','Random fight'),('night','Night Tournament'),('flood','Flooded Arena'),('free','Fight for Freedom'))
    ev=lambda n:('every',every(n),'spins'); cap=lambda d:d['base'].get('parts_cap') or d['base']['cap_every']; top=B['c']['cap']
    G=[('WINS',[('You win something',lambda d:ev(d['base']['hit'])),('You win 100x or more',lambda d:ev(d['base']['every'][100.]))]),
       ('BONUS',[('A bonus comes',lambda d:ev(d['base']['bonus'])),('A typical bonus pays',lambda d:('',nice(d['base']['quarters'][1]),'')),('The average bonus pays',lambda d:('',nice(d['base']['bonus_avg']),'')),(f"Boost on ({bc['boost']['cost']}x the bet)",lambda d:('bonus every',every(d['boost']['bonus']),'spins'))]),
       ('PRICE TO BUY',[(t,(lambda k:lambda d:('',f"{d['price'][k]:,}x",''))(k)) for k,t in buys]),
       ('TOP WIN',[('The most you can win',lambda d:('',f"{d['c']['cap']:,}X",'')),('It comes about once in',lambda d:('',every(cap(d)),'spins'))])]
    RH,HH=80,60; hs=sum(HH+RH*len(r)+10 for _,r in G); y0=TOP+150; y1=y0+hs+44; PH=664; SH=236; QH=330; NH=196; H_=int(y1+PH+30+SH+30+QH+30+NH+46)
    sf=C.ImageSurface(C.FORMAT_ARGB32,W,H_); c=C.Context(sf); g=C.LinearGradient(0,0,0,H_); g.add_color_stop_rgb(0,*hexc('#3a3446')); g.add_color_stop_rgb(1,*hexc('#26222f')); c.set_source(g); c.paint()
    text(c,'SPARTAN STORM',W/2,64,42,SOFT,font=F1,sp=.12); text(c,'PAYOUT OPTIONS',W/2,138,104,GOLD,font=F1,sp=.05,line=13); text(c,'Pick A, B or C.',W/2,218,42)
    head=dict(A=('CALM','smaller wins, more often'),B=('MIDDLE','a bit of both (our pick)'),C=('SPICY','rarer, but bigger'))
    for v,x in zip(V,CX):
        me=v=='B'; plate(c,x-CW/2,TOP,CW,y1-TOP-20,'#3b3340' if me else '#2b2733','#2c2530' if me else '#201c27','#ffd64a' if me else '#8b8798'); t,l=head[v]; text(c,v,x-CW/2+66,TOP+62,104,GOLD,font=F1,line=10); text(c,t,x+52,TOP+58,52,WHITE,fit=CW-160); text(c,l,x,TOP+124,33,GOLD if me else SOFT,fit=CW-40)
    y=y0
    for t,rows in G:
        text(c,t,LX,y+HH/2+4,31,GOLD,'l',sp=.08); c.set_source_rgba(*hexc('#8b8798'),.8); c.set_line_width(2.5); c.move_to(LX+width(t,31,.08,F2)+22,y+HH/2+4); c.line_to(LX+L-28,y+HH/2+4); c.stroke(); y+=HH
        for j,(lab,f) in enumerate(rows):
            if j%2==0: box(c,LX-20,y+3,L+3*CW+2*GAP+28,RH-6,12); c.set_source_rgba(1,1,1,.055); c.fill()
            text(c,lab,LX,y+RH/2,38,WHITE,'l',fit=L-22)
            for v,x in zip(V,CX):
                p,n,q_=f(D[v]); z=54 if t!='TOP WIN' or 'X' in n else 46; sm=30; ws=[width(p,sm,.01,F2) if p else 0,width(n,z,.01,F2),width(q_,sm,.01,F2) if q_ else 0]; gp=12; tot=sum(ws)+gp*(bool(p)+bool(q_)); k=min(1,(CW-34)/tot); q=x-tot*k/2
                if p: text(c,p,q,y+RH/2+5*k,sm*k,SOFT,'l'); q+=(ws[0]+gp)*k
                text(c,n,q,y+RH/2,z*k,GOLD if t in('PRICE TO BUY','TOP WIN') and 'mill' not in n else WHITE,'l'); q+=(ws[1]+gp)*k
                if q_: text(c,q_,q,y+RH/2+5*k,sm*k,SOFT,'l')
            y+=RH
        y+=10
    # pay table of B
    plate(c,40,y1,W-80,PH); text(c,'WHAT THE SYMBOLS PAY IN B',W/2,y1+58,56,GOLD,font=F1,sp=.05,line=9); text(c,f"{bc['bands'][0]} or more of the same, anywhere on the board. Numbers are times the bet.",W/2,y1+114,36,SOFT)
    X0,CWp=252,(W-80-252+22)/9; bands=bc['bands']; names=[f'{p} - {q-1}' for p,q in zip(bands,bands[1:])]+[f'{bands[-1]} +']; yp=y1+222
    for j,nm in enumerate(names):
        yy=yp+162+j*78
        if j%2==0: box(c,58,yy-36,W-116,72,12); c.set_source_rgba(1,1,1,.06); c.fill()
        text(c,nm,84,yy,46,SOFT,'l')
    for i,s in enumerate(SY):
        x=X0+CWp*(i+.5); pic(c,s,x,yp-6,146); text(c,s,x,yp+94,33,WHITE,fit=CWp-10)
        for j in range(4): text(c,f"{bc['pay'][s][j]:g}",x,yp+162+j*78,50,GOLD if i<4 else WHITE)
    # the three special symbols
    y2=y1+PH+30; cw=(W-80-2*20)/3; m=bc['multipliers']; xg=bc['extra_spins_by_gates']; ag=bc['gates_in_a_bonus']
    for i,(k,t,ls) in enumerate((('wild','WILD',('Stands in for any symbol.',f'A beaten challenger leaves','one with X%d to X%d on it.'%(m[0],m[-1]))),('challenger','CHALLENGER',(f'Lands every {every(b["lands"])} spins.',f'Two hits beat him: that',f'comes every {every(b["beaten"])} spins.')),('gate','GATE',(f'{bc["gates_needed"]} start the fight.',f'5 = {xg[1]} more spins, 6 = {xg[2]} more.',f'{ag["needed"]} in a bonus = {ag["extra_spins"]} more spins.')))):
        x=40+i*(cw+20); plate(c,x,y2,cw,SH); pic(c,k,x+104,y2+SH/2,156); text(c,t,x+204,y2+48,40,GOLD,'l',font=F1,sp=.04,line=7,fit=cw-226)
        for j,l in enumerate(ls): text(c,l,x+204,y2+104+j*44,33,WHITE,'l',fit=cw-222)
    # one new rule, drawn
    y3=y2+SH+30; plate(c,40,y3,W-80,QH,'#3b3340','#2c2530','#ffd64a'); real=bc['bands'][0]-bc['wilds_that_count']; text(c,'YES OR NO?',W/2,y3+50,48,GOLD,font=F1,sp=.05,line=8); text(c,f'Wilds help, but you need at least {real} real symbols.',W/2,y3+108,46,WHITE,fit=W-160)
    s_=112; xs=W/2-660; yy=y3+212
    for i in range(real): pic(c,'helmet',xs+i*s_,yy,100)
    text(c,'+',xs+real*s_-6,yy,64,WHITE)
    for i in range(bc['wilds_that_count']): pic(c,'wild',xs+(real+.86+i*1.06)*s_,yy,104)
    text(c,'= 8, it pays. More wilds do not',xs+(real+2.70)*s_,yy-22,34,WHITE,'l',fit=W-70-(xs+(real+2.70)*s_)); text(c,'help the count, but all of them multiply.',xs+(real+2.70)*s_,yy+22,34,WHITE,'l',fit=W-70-(xs+(real+2.70)*s_))
    text(c,'Without this rule, a board with four wilds would keep winning almost forever.',W/2,y3+QH-32,32,SOFT,fit=W-160)
    # the plain truth
    y4=y3+QH+30; plate(c,40,y4,W-80,NH); al=[r for v in V for r in (100*D[v]['base'].get('parts_rtp',D[v]['base']['rtp']),100*D[v]['boost'].get('parts_rtp',D[v]['boost']['rtp']),*(100*D[v][k].get('parts_rtp',D[v][k]['rtp']) for k,_ in buys))]; n_=sum(D[v]['base']['n']+D[v]['boost']['n'] for v in V)
    text(c,f'A {top:,}X top win and a medium game pull against each other:',W/2,y4+44,38,WHITE,fit=W-140); text(c,f'the top win has to be very rare (B: once in {every(cap(B))} spins). Almost every player only feels the rest.',W/2,y4+94,35,SOFT,fit=W-140)
    text(c,f"Every spin, boost and buy pays back {min(al):.1f}% to {max(al):.1f}% (RTP). {n_/1e9:.1f} billion test spins{note}.",W/2,y4+146,35,GOLD,fit=W-140)
    sf.flush(); im=np.frombuffer(sf.get_data(),np.uint8).reshape(H_,W,4)[...,:3]; cv2.imwrite(out,im); return D
if __name__=='__main__': draw(sys.argv[1] if len(sys.argv)>1 else f'{H}/../sheets/Payout options.png',note=sys.argv[2] if len(sys.argv)>2 else '')
