"""the last decimals of version A and its long official runs. Everything it plays for the record is kept in runs/ (seed 2)"""
import sys,time; from solve import *
t0=time.time(); log=lambda *a:print(f'[{time.time()-t0:5.0f}s]',*a,flush=True); c=cfg('A'); T=.9650; P=PRICE['A']; F_=f'{HERE}/configs/A.json'
def save(): json.dump(c,open(F_+'.tmp','w'),indent=1); os.replace(F_+'.tmp',F_)
def keep(m,n,e=0,seed=2):
    f=f'{HERE}/runs/A_{m}{"" if not e else f"+{e}"}_{seed}.json'
    if not os.path.exists(f): d=run(c,m,n,seed*1000+650+len(m)+e,e); json.dump(d,open(f+'.part','w')); os.replace(f+'.part',f)
    return json.load(open(f))
solve_top([0,0,0,0,0,0,0,0,100]); setw(c,'night',.03); N=c['night']; x=2.358
if '--runs' not in sys.argv:
    tg=T*P['night']; N['thick_times']=x; a,_=avg(c,'night',8e6,61); N['thick_times']=x+.02; hi,_=avg(c,'night',1e6,62); N['thick_times']=x-.02; lo,_=avg(c,'night',1e6,62); x2=round(x+(tg-a)*.04/(hi-lo),4); N['thick_times']=x2; log('night thick',x,'%.3f'%a,'->',x2,'target %.3f'%tg); save()
AV={}
for m,n in(('night',2e7),('flood',2e7),('free',4e7)):
    for e in(0,2,5): AV[m,e]=ps(keep(m,n if not e else n/5,e)['total'])[0]
    log(m,'pays %.3f / %.3f / %.3f with 10 / 12 / 15 spins, RTP %.3f%%'%(AV[m,0],AV[m,2],AV[m,5],100*AV[m,0]/P[m]))
od=c['bonus_odds']; so=sum(od.values()); G=lambda e:sum(od[m]/so*AV[m,e] for m in od)
def spins(mode,n,seed):
    d=run(c,mode,n,seed); n=d['rounds']; g=d['gates']; q=[g[4]/n,g[5]/n,(g[6]+g[7])/n]; return d['total']['sum_tenths']/n/10,q[0]*G(0)+q[1]*G(2)+q[2]*G(5),sum(q),n/d['total']['at_least']['0.1']
S,F,Pb,H=spins('spins',2e8,71); log('spins %.3f%% bonuses %.3f%% total %.3f%% bonus 1 in %.2f hit 1 in %.3f gate %s'%(S*100,F*100,(S+F)*100,1/Pb,H,c['base']['gate_per_cell']))
g0=c['base']['gate_per_cell']; g1=round(round(g0*((T-S)/F)**(1/3.75)*65536)/65536,7); c['base']['gate_per_cell']=g1; S,F,Pb,H=spins('spins',3e8,72); log('gate %s -> %s: spins %.3f%% bonuses %.3f%% total %.3f%% bonus 1 in %.2f hit 1 in %.3f'%(g0,g1,S*100,F*100,(S+F)*100,1/Pb,H))
for i in range(3):
    Sb,Fb,Pc,Hb=spins('boostspins',6e7 if i<2 else 1.5e8,73+i); log('boost: spins %.3f%% bonuses %.3f%% RTP %.3f%% x%.4f'%(Sb*100,Fb*100,(Sb+Fb)/3*100,Pc/Pb),c['boost'])
    if i<2: b=c['boost']; b['gate_per_cell']=round(round(b['gate_per_cell']*(5*Pb/Pc)**(1/3.4)*65536)/65536,7); b['thick_times']=round(b['thick_times']+(3*T-Sb-Fb*5*Pb/Pc)/.60,4)
save(); log('config saved')
for m,n in(('random',1e7),('boost',2e8),('life',1e5),('base',1e9)): keep(m,n); log(m,'done')
log('ALL DONE')
