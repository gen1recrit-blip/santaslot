"""python3 calib.py A|B|C : finds the last decimals of a version (multiplier odds, gate chance, boost) and writes configs/<v>.json"""
import sys,time; from solve import *
nm=sys.argv[1]; T=.9640; t0=time.time(); c=start(nm); log=lambda *a:print(f'[{time.time()-t0:5.0f}s]',nm,*a,flush=True); q=lambda x:1/x if x else 0
# how lively and how wild each version is
SET=dict(
 A=dict(night=([0,75,25],2.4,.05,TOP),flood=((0,30,50,20),3.35,10.5,.5,TOP),free=((0,50,40,10),3.4,10.5,.6,HEAVY)),
 B=dict(night=([0,50,40,10],2.15,.08,TOP),flood=((0,30,50,20),3.4,10.5,.6,TOP),free=((0,50,40,10),3.4,10.5,1.0,HEAVY)),
 C=dict(night=([0,30,45,20,5],1.96,.12,TOP),flood=((0,50,40,10),3.4,10.5,.6,TOP),free=((0,50,40,10),3.4,10.5,.8,HEAVY)))[nm]
AV={}
chl,x,w,tp=SET['night']; solve_top(tp); setw(c,'night',w); c['night']['challengers_per_spin']=chl; tg=T*PRICE[nm]['night']
x,v=tune(c,'night','thick_times',tg,x-.35,x+.35,8e4,5); a,_=avg(c,'night',1e6,11); lo,_=avg(c,'night',2.5e5,12); c['night']['thick_times']=x+.03; hi,_=avg(c,'night',2.5e5,12); x=round(x+(tg-a)*.03/(hi-lo),4); c['night']['thick_times']=x; log('night thick',x,'was %.2f, target %.2f'%(a,tg))
for m in('flood','free'):
    first,th,h,u,tp=SET[m]; solve_top(tp); tg=T*PRICE[nm][m]; c[m].update(weights=W2(h,.08),thick_times_by_wilds=[th,1,1],challengers_per_spin_by_wilds=chal(u,first)[:c[m]['max_wilds']]+[[1]]); setw(c,m,0.); a0,_=avg(c,m,1.5e5)
    if a0>tg*.985: x,_=tune(c,m,'thick_times_by_wilds',tg*.97,2.6,th,1e5,5,idx=0); log(m,'opening boards calmer',x)
    w,_=tune_w(c,m,tg,1.5e5,0.,.3,5); a,_=avg(c,m,2e6,11); d_=.1*w+.002; setw(c,m,w+d_); hi,_=avg(c,m,4e5,12); setw(c,m,w-min(d_,w)); lo,_=avg(c,m,4e5,12); s=(hi-lo)/(d_+min(d_,w)); w=max(0,w+(tg-a)/s); setw(c,m,w); log(m,'w %.4f'%w,'was %.2f, target %.2f'%(a,tg))
json.dump(c,open(f'{HERE}/configs/{nm}.json','w'))
for m,n in(('night',1.5e6),('flood',3e6),('free',4e6)):          # these are kept as the first official runs
    for e in(0,2,5):
        f=f'{HERE}/runs/{nm}_{m}{"" if not e else f"+{e}"}_1.json'
        if not os.path.exists(f): d=run(c,m,n if not e else n/4,1000+ord(nm)*10+len(m)+e,e); json.dump(d,open(f,'w'))
        AV[m,e]=ps(json.load(open(f))['total'])[0]
    log(m,'pays %.2f / %.2f / %.2f x with 10 / 12 / 15 spins, RTP %.2f%%'%(AV[m,0],AV[m,2],AV[m,5],100*AV[m,0]/PRICE[nm][m]))
od=c['bonus_odds']; so=sum(od.values()); G=lambda e:sum(od[m]/so*AV[m,e] for m in od)
def spins(mode,n=3e7,seed=5):
    d=run(c,mode,n,seed); n=d['rounds']; g=d['gates']; S=d['total']['sum_tenths']/n/10; P=[g[4]/n,g[5]/n,(g[6]+g[7])/n]; return S,P[0]*G(0)+P[1]*G(2)+P[2]*G(5),sum(P),n/d['total']['at_least']['0.1']
S,F,P,H=spins('spins'); log('start: spins %.2f%% bonuses %.2f%% 1 in %.1f hit 1 in %.3f'%(S*100,F*100,1/P,H))
for _ in range(2):          # ordinary spins to 49.1%, bonuses to 47.4%
    tt=c['base']['thick_times']; c['base']['thick_times']=c['boost']['thick_times']=round(tt+(.491-S)/.60,4); c['base']['gate_per_cell']=round(c['base']['gate_per_cell']*(.474/F)**(1/3.75),6); S,F,P,H=spins('spins'); log('spins %.2f%% bonuses %.2f%% total %.2f%% bonus 1 in %.1f hit 1 in %.3f'%(S*100,F*100,(S+F)*100,1/P,H),c['base']['thick_times'],c['base']['gate_per_cell'])
c['base']['gate_per_cell']=round(c['base']['gate_per_cell']*((.965-S)/F)**(1/3.75),6); S,F,P,H=spins('spins',8e7,6); log('final base: spins %.2f%% bonuses %.2f%% total %.2f%% bonus 1 in %.1f hit 1 in %.3f'%(S*100,F*100,(S+F)*100,1/P,H))
for _ in range(3):          # five times the fights, and the boost in the middle of the band
    Sb,Fb,Pb,Hb=spins('boostspins'); c['boost']['gate_per_cell']=round(c['boost']['gate_per_cell']*(5*P/Pb)**(1/3.4),6); c['boost']['thick_times']=round(c['boost']['thick_times']+(3*.9640-Sb-Fb*5*P/Pb)/.60,4)
Sb,Fb,Pb,Hb=spins('boostspins',8e7,6); log('boost: spins %.2f%% bonuses %.2f%% RTP %.2f%% chance x%.3f bonus 1 in %.1f hit 1 in %.3f'%(Sb*100,Fb*100,(Sb+Fb)/3*100,Pb/P,1/Pb,Hb),c['boost'])
json.dump(c,open(f'{HERE}/configs/{nm}.json','w')); log('saved')
