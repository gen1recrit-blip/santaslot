"""helper for tuning: load a config, change it, run a mode, read the result.   from tune import *"""
import json,subprocess,math,copy,os
SY=['helmet','shield','sword','trident','cup','jug','horn','torch','shackles']; HERE=os.path.dirname(os.path.abspath(__file__))
def cfg(n): return json.load(open(f'{HERE}/configs/{n}.json'))
def run(c,mode,n,seed=1,extra=0):
    f=f'/tmp/spartan_{os.getpid()}.json'; json.dump(c,open(f,'w')); return json.loads(subprocess.run(['nice','-n','15',f'{HERE}/model',f,mode,str(int(n)),str(seed),str(extra)],check=True,capture_output=True,text=True).stdout)
def ps(p): n=p['n']; m=p['sum_tenths']/10/n; v=max(0,p['sq_tenths']/100/n-m*m); return m,math.sqrt(v),math.sqrt(v/n)
def parts(d): return {k:v/10/d['rounds']*100 for k,v in d['part_sum_tenths'].items()}
def at(p,x): return p['at_least'][x]/p['n']
def base(d):
    n=d['rounds']; b=d['base']; g=d['gates']; m,sd,se=ps(d['total']); r=parts(d)
    print(f"base {n/1e6:.0f}M RTP {m*100:.2f}+-{se*100:.2f}% SD {sd:.1f} | hit 1 in {n/d['total']['at_least']['0.1']:.2f} tumbles {b['tumbles']/n:.3f} | parts "+' '.join(f'{k} {v:.2f}' for k,v in r.items())+f" | bonus 1 in {n/sum(g[4:]):.1f} 3 gates 1 in {n/g[3]:.0f} | chal 1 in {n/b['spins_with_challenger']:.1f} beaten {b['challengers_beaten']/b['challengers']*100:.1f}% = 1 in {n/b['spins_with_beaten']:.0f} used {b['wilds_used']/b['challengers_beaten']*100:.0f}% | >=1x 1 in {1/at(d['total'],'1'):.1f}  >=10x 1 in {1/at(d['total'],'10'):.0f}  >=100x 1 in {1/at(d['total'],'100'):.0f}  >=1000x 1 in {1/max(1e-12,at(d['total'],'1000')):,.0f}  cap 1 in {n/max(1,d['capped_rounds']):,.0f} ({d['capped_rounds']})")
def bonus(d,price=None):
    k=d['mode']; q=d[k]; p=d['pay_'+k]; b=q['bonuses']; m,sd,se=ps(p); A=p['at_least']; s=q['spins']
    print(f"{k} {b/1e6:.2f}M pays {m:.2f}+-{se:.2f} SD {sd:.0f}"+(f" RTP {m/price*100:.2f}%" if price else '')+f" | spins {q['bonus_spins']/b:.1f} win 1 in {s/q['winning_spins']:.2f} tumbles/spin {q['tumbles']/s:.2f} most {q['most_tumbles']} chal/spin {q['challengers']/s:.2f} beaten {q['beaten']/b:.2f} none {q['nothing_beaten']/b*100:.1f}% | "+(' '.join(f'{i}:{x/b*100:.1f}' for i,x in enumerate(q['rounds_won']) if x/b>1e-4) if k=='night' else ' '.join(f'{i}:{x/b*100:.1f}' for i,x in enumerate(q['wilds_at_end']) if x/b>1e-4))+' | '+' '.join(f"{a}x:{A[a]/b*100:.3g}%" for a in('10','20','50','100','200','500','1000','2000','5000','10000','25000'))+f" cap 1 in {b/max(1,q['capped']):,.0f}")
def value(c,d,k):            # what the coefficients say with the pay table of c (no cap): x bet per round of mode k
    q=d[k]; n=q.get('bonuses') or q['spins']; return sum(c['pay'][s][b]*q['coef'][i][b] for i,s in enumerate(SY) for b in range(4))/n
