"""reads every run in runs/, adds the counts together and works out the numbers.  from report import data   ->  data('B') ; python3 report.py  writes RESULTS.md"""
import json,glob,math,os
H=os.path.dirname(os.path.abspath(__file__)); BIG={'max','most_tumbles','longest'}; KEEP={'mode','cost','cap','seed'}
SY=['helmet','shield','sword','trident','cup','jug','horn','torch','shackles']
def add(a,b,k=''):
    if isinstance(a,dict): return {q:add(a[q],b[q],q) for q in a}
    if isinstance(a,list): return [add(x,y) for x,y in zip(a,b)]
    return a if k in KEEP or isinstance(a,str) else max(a,b) if k in BIG else a+b
def load(v,m):          # all runs of one mode added together; the quarters (what 1 in 4, half and 3 in 4 bonuses pay at most) come from the biggest run
    o=None; best=(0,None)
    for f in sorted(glob.glob(f'{H}/runs/{v}_{m}_*.json')):
        d=json.load(open(f)); q=d.pop('bonus_quarters',None); best=max(best,(d['rounds'],q),key=lambda t:t[0] if t[1] else -1) if q else best; o=d if o is None else add(o,d)
    if o is not None: o['quarters']=best[1]
    return o
def pay(p,cost=1.):          # average, spread, error (one standard error) and how often, all per bet paid
    n=p['n']; m=p['sum_tenths']/10/n; var=max(0,p['sq_tenths']/100/n-m*m); A={float(k):v for k,v in p['at_least'].items()}; f={float(k):x/10/n for k,x in p['sum_from'].items()}; q={float(k):x/100/n for k,x in p['sq_from'].items()}
    return dict(n=n,avg=m,rtp=m/cost,sd=math.sqrt(var),se=math.sqrt(var/n),rtp_se=math.sqrt(var/n)/cost,max=p['max'],every={k:(n/x if x else None) for k,x in A.items()},count=A,money=f,sq=q)
def data(v):
    c=json.load(open(f'{H}/configs/{v}.json')); R=dict(v=v,c=c,price=c['prices'])
    for m in('base','boost'):
        d=load(v,m)
        if not d: continue
        n=d['rounds']; cost=d['cost']; p=pay(d['total'],cost); b=d['base']; g=d['gates']; r=dict(p,hit=n/d['total']['at_least']['0.1'],tumbles=b['tumbles']/n,tumbles_win=b['tumbles']/b['winning_spins'],most=b['most_tumbles'],lands=n/b['spins_with_challenger'],beaten=n/b['spins_with_beaten'],beaten_share=b['challengers_beaten']/b['challengers'],used=b['wilds_used']/max(1,b['challengers_beaten']),bonus=n/sum(g[4:]),tease=n/g[3],five=g[5]/sum(g[4:]),six=(g[6]+g[7])/sum(g[4:]),caps=d['capped_rounds'],cap_every=n/d['capped_rounds'] if d['capped_rounds'] else None)
        r['parts']={k:x/10/n/cost for k,x in d['part_sum_tenths'].items()}; r['each']={k:dict(comes=n/d[k]['bonuses'],**pay(d['pay_'+k])) for k in('night','flood','free') if k in d}; r['bonus_avg']=sum(d['pay_'+k]['sum_tenths'] for k in r['each'])/10/sum(d[k]['bonuses'] for k in r['each']); r['trig']=[x/n for x in(g[4],g[5],g[6]+g[7])]; r['quarters']=d['quarters']; r['spins_only']=(d['part_sum_tenths']['plain']+d['part_sum_tenths']['challenger'])/10/n; R[m]=r
        r['wins']={s:[n/x if x else None for x in b['wins'][i]] for i,s in enumerate(SY)}
    for m in('random','night','flood','free'):
        d=load(v,m)
        if not d: continue
        r=pay(d['total'],c['prices'][m]); r['caps']=d['capped_rounds']; r['cap_every']=d['rounds']/d['capped_rounds'] if d['capped_rounds'] else None; r['quarters']=d['quarters']
        if m!='random':
            q=d[m]; b=q['bonuses']; r.update(spins=q['bonus_spins']/b,nobody=q['nothing_beaten']/b,beaten=q['beaten']/b,more=q['with_more_spins']/b,longest=q['longest'],win=q['spins']/q['winning_spins'],tumbles=q['tumbles']/q['spins'],most=q['most_tumbles'],rounds=[x/b for x in q['rounds_won']],wilds=[x/b for x in q['wilds_at_end']])
            for e in(2,5):
                x=load(v,f'{m}+{e}')
                if x: r[f'avg{e}']=pay(x['total']); r[f'capn{e}']=(x['capped_rounds'],x['rounds'])
        R[m]=r
    L=sorted(glob.glob(f'{H}/runs/{v}_life_*.json'),key=lambda f:json.load(open(f))['players'])      # medians can not be added up: take the biggest run
    if L: R['life']=json.load(open(L[-1]))
    od=c['bonus_odds']; so=sum(od.values())      # the same RTP put together from its parts: much smaller error, because the bonuses were played many more times on their own
    if all(k in R for k in od):          # the random fight is one of the three by their odds
        R['random']['parts_rtp']=sum(od[k]/so*R[k]['avg'] for k in od)/c['prices']['random']; R['random']['parts_se']=math.sqrt(sum((od[k]/so*R[k]['se'])**2 for k in od))/c['prices']['random']
    for m in('base','boost'):
        if m in R and all(k in R and 'avg5' in R[k] for k in od):
            r=R[m]; t=r['trig']; tot=r['spins_only']; var=0.; cap=0.
            for k in od:
                w=od[k]/so
                for q,(a,cn) in zip(t,((R[k],(R[k]['caps'],R[k]['n'])),(R[k]['avg2'],R[k]['capn2']),(R[k]['avg5'],R[k]['capn5']))): tot+=q*w*a['avg']; var+=(q*w*a['se'])**2; cap+=q*w*cn[0]/cn[1]
            s2=sum(x for k,x in r['sq'].items() if k<100); var+=min(s2,25.)/r['n']; var+=(R['random']['avg']**2 if 'random' in R else 1e4)*sum(t)/r['n']
            r['parts_rtp']=tot/(3 if m=='boost' else 1); r['parts_se']=math.sqrt(var)/(3 if m=='boost' else 1); r['parts_cap']=1/cap if cap else None
    return R

def one(n,d=0):          # 1 in how many
    return 'not seen' if not n else f'1 in {n:,.{d}f}' if n<1e6 else f'1 in {n/1e6:.1f} million'
def results(V='ABC',out=f'{H}/RESULTS.md'):
    D={v:data(v) for v in V}; L=[]; w=L.append; pc=lambda x,d=2:f'{100*x:.{d}f}%'; nm=dict(random='Random fight',night='Night Tournament',flood='Flooded Arena',free='Fight for Freedom'); BY=('random','night','flood','free'); feel=dict(A='A, CALM',B='B',C='C')
    row=lambda t,f:w(f'| {t} | '+' | '.join(f(D[v]) for v in V)+' |')
    head=lambda t='':(w(f'| {t} | '+' | '.join(feel[v] for v in V)+' |'),w('|---|'+'---|'*len(V)))
    b=lambda f:(lambda d:f(d['base'])); o=lambda f:(lambda d:f(d['boost']))
    import numpy as np; K=json.load(open(f'{H}/publish/check.json')); d=D[V[0]]; r,q=d['base'],d['boost']; T={}
    for m in K: t=np.loadtxt(f'{H}/publish/lookUpTable_{m}_0.csv',delimiter=',',dtype=np.int64); t=t[np.argsort(t[:,2])]; W=np.cumsum(t[:,1].astype(float)); T[m]=dict(typical=t[np.searchsorted(W,W[-1]/2),2]/100,big=W[-1]/t[t[:,2]>=10000,1].sum())
    w('# SPARTAN STORM: the payouts (version A, CALM)\n'); w('| | |\n|---|---|')
    for t,v in((('The whole game pays back (RTP)',pc(K['base']['rtp'])),('You win something',f"every {K['base']['win_1_in']:.1f} spins"),('You win 100x or more',f"every {T['base']['big']:,.0f} spins"),('A bonus comes',f"every {r['bonus']:.0f} spins"),('A typical bonus pays',f"{r['quarters'][1]:.0f}x (half pay more, half pay less)"),('The average bonus pays',f"{r['bonus_avg']:.0f}x (rare big ones pull it up)"),('Boost, 3 bets a spin',f"a bonus every {q['bonus']:.0f} spins, RTP {pc(K['boost']['rtp'])}"),('A challenger lands / is beaten',f"every {r['lands']:.0f} spins / every {r['beaten']:.0f} spins"),('Top win, 50,000x',f"{one(K['base']['cap_1_in'])} spins, with the boost {one(K['boost']['cap_1_in'])}"),('100 bets last a typical player',f"about {round(d['life']['median'],-1)} spins"))): w(f'| {t} | **{v}** |')
    w('\n| Buy | Price | RTP | A typical one pays | The average | 50,000x |\n|---|---|---|---|---|---|')
    for k in BY: w(f"| {nm[k]} | **{d['price'][k]}x** | {pc(K[k]['rtp'])} | {T[k]['typical']:.0f}x | {K[k]['rtp']*K[k]['cost']:.0f}x | {one(K[k]['cap_1_in'])} |")
    w('\nRTP, wins and 50,000x rates in these two tables are worked out from the files in `publish/`. How often bonuses and challengers come, and how long 100 bets last, are counted in the simulator.\n'); w('# The full count\n\nThis part is the simulator alone, before the weight tables bring every mode to exactly 96.50%. "±" is one standard error; the true value is within twice that about 95 times in 100.\n')
    w('## The whole game\n'); head('')
    row('**RTP, added up from its parts**',b(lambda r:f"**{pc(r['parts_rtp'])}** ± {100*r['parts_se']:.2f}")); row('RTP, counted directly',b(lambda r:f"{pc(r['rtp'])} ± {100*r['rtp_se']:.2f}")); row('Spins played (1x a spin)',b(lambda r:f"{r['n']/1e9:.2f} billion"))
    row('Any win',b(lambda r:one(r['hit'],2)+' spins')); row('Tumbles a spin, on average',b(lambda r:f"{r['tumbles']:.2f}")); row('Tumbles in a winning spin',b(lambda r:f"{r['tumbles_win']:.2f}")); row('Challenger lands',b(lambda r:one(r['lands'],1))); row('Challenger beaten',b(lambda r:f"{one(r['beaten'],1)} spins ({pc(r['beaten_share'],0)} of those that land)")); row('His wild then joins a win',b(lambda r:pc(r['used'],0)))
    row('A bonus starts',b(lambda r:one(r['bonus'],1))); row('A bonus pays, on average',b(lambda r:f"{r['bonus_avg']:.1f}x")); row('A typical bonus pays (half pay more, half less)',b(lambda r:f"{r['quarters'][1]:.1f}x")); row('... the weak quarter stays under / the good quarter is over',b(lambda r:f"{r['quarters'][0]:.1f}x / {r['quarters'][2]:.1f}x")); row('... started by 5 gates / 6 or more',b(lambda r:f"{pc(r['five'],1)} / {pc(r['six'],1)}")); row('3 gates (one short)',b(lambda r:one(r['tease'],1)))
    for k in('night','flood','free'): row(nm[k],b(lambda r,k=k:f"{one(r['each'][k]['comes'])}, pays {r['each'][k]['avg']:.1f}x"))
    row('Spread (standard deviation, in bets)',b(lambda r:f"{r['sd']:.1f}")); row('... leaving out wins of 5,000x and more',b(lambda r:f"{math.sqrt(max(0,sum(x for k,x in r['sq'].items() if k<5000)-sum(x for k,x in r['money'].items() if k<5000)**2)):.1f}")); row('Biggest win seen',b(lambda r:f"{r['max']:,.0f}x")); row('The 50,000x cap, from the bonus runs',b(lambda r:one(r['parts_cap']))); row('... its share of the RTP',b(lambda r:f"{100*50000/r['parts_cap']:.2f} points")); row('The 50,000x cap, counted directly',b(lambda r:f"{one(r['cap_every'])} ({r['caps']} times)"))
    if all('life' in D[v] for v in V): row('100 bets last (typical player, 1 a spin)',lambda d:f"{d['life']['median']:,} spins"); row('... unlucky quarter / lucky quarter',lambda d:f"{d['life']['p25']:,} / {d['life']['p75']:,}{'+' if d['life']['p75']>=d['life']['limit'] else ''}")
    w('\n## Where the money comes back (points of RTP)\n'); head('')
    for k,t in(('plain','Ordinary wins'),('challenger',"Ordinary spins, wins with a beaten challenger's wild"),('night',nm['night']),('flood',nm['flood']),('free',nm['free'])): row(t,b(lambda r,k=k:f"{100*r['parts'][k]:.2f}"))
    w('\nSplit by the size of the win:\n'); head('')
    for t,a,z in(('under 10x',0,10),('10x to 100x',10,100),('100x to 1,000x',100,1000),('1,000x to 5,000x',1000,5000),('5,000x and more',5000,1e9)): row(t,b(lambda r,a=a,z=z:f"{100*sum(x for k,x in r['money'].items() if a<=k<z):.2f}"))
    w('\n## How often big wins come (1x spins)\n'); head('at least')
    for k in(1,5,10,20,50,100,500,1000,5000,10000,50000): row(f'{k:,}x',b(lambda r,k=k:one(r['every'][float(k)],1 if k<20 else 0)))
    w('\n## The boost: 3 bets a spin\n'); head('')
    row('**RTP, added up from its parts**',o(lambda r:f"**{pc(r['parts_rtp'])}** ± {100*r['parts_se']:.2f}")); row('RTP, counted directly',o(lambda r:f"{pc(r['rtp'])} ± {100*r['rtp_se']:.2f}")); row('Spins played',o(lambda r:f"{r['n']/1e6:,.0f} million")); row('A bonus starts',o(lambda r:one(r['bonus'],1))); row('Times as often as without',lambda d:f"{d['base']['bonus']/d['boost']['bonus']:.2f}"); row('Any win',o(lambda r:one(r['hit'],2))); row('Spread, per bet paid',o(lambda r:f"{r['sd']/3:.1f}")); row('100x or more / 1,000x or more (of one bet)',o(lambda r:f"{one(r['every'][100.])} / {one(r['every'][1000.])}")); row('The 50,000x cap',o(lambda r:one(r['parts_cap'])))
    w('\n## The four buys\n')
    for v in V:
        d=D[v]; w(f'**{feel[v]}**\n'); w('| Buy | Price | Pays on average | Typical (half pay more) | RTP | Error | Rounds played | Good ones | 1,000x+ | 5,000x+ | 10,000x+ | 50,000x cap | Spread |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        for k in BY:
            r=d[k]; pr=d['price'][k]; q=[x for x in(50,100,200,500) if x<=pr][-1]; w(f"| {nm[k]} | {pr}x | {r['avg']:.2f}x | {(str(round(r['quarters'][1],1))+'x') if r['quarters'] else '-'} | **{pc(r.get('parts_rtp',r['rtp']))}** | ± {100*r.get('parts_se',r['rtp_se']):.2f} | {r['n']/1e6:.0f} million | {100*r['count'][float(q)]/r['n']:.0f}% pay {q}x or more | {100*r['count'][1000.]/r['n']:.2f}% | {100*r['count'][5000.]/r['n']:.3f}% | {100*r['count'][10000.]/r['n']:.3f}% | {one(r['cap_every'])} | {r['sd']:.0f}x |")
        w('')
    w('The RTP of the random fight is added up from the three bonuses, which were played far more often than the random fight itself.\n')
    w('## Inside the bonuses (bought, 10 spins to start)\n')
    for k in('night','flood','free'):
        w(f'**{nm[k]}**\n'); head(''); q=lambda f,k=k:(lambda d:f(d[k])); row('Spins played, on average / most seen',q(lambda r:f"{r['spins']:.1f} / {r['longest']}")); row('Wins',q(lambda r:one(r['win'],2)+' spins')); row('Tumbles a spin / most in one spin',q(lambda r:f"{r['tumbles']:.2f} / {r['most']}")); row('Challengers beaten, on average',q(lambda r:f"{r['beaten']:.2f}")); row('Nobody beaten all bonus',q(lambda r:pc(r['nobody'],1))); row('3 or more gates give 5 spins at least once',q(lambda r:pc(r['more'],1)))
        if k=='night': row('Rounds won: none / 1 / 2 / 3 or more',q(lambda r:' / '.join(f'{100*x:.0f}%' for x in(r['rounds'][0],r['rounds'][1],r['rounds'][2],sum(r['rounds'][3:])))))
        else: row('Wilds at the end: 0 / 1 / 2 / 3 / 4 or more',q(lambda r:' / '.join(f'{100*x:.0f}%' for x in(*r['wilds'][:4],sum(r['wilds'][4:])))))
        row('Pays with 10 / 12 / 15 spins to start',q(lambda r:f"{r['avg']:.0f}x / {r['avg2']['avg']:.0f}x / {r['avg5']['avg']:.0f}x")); w('')
    w('## Pay tables (times the bet)\n')
    for v in V:
        c=D[v]['c']; bd=c['bands']; w(f'**{feel[v]}**\n'); w('| Symbol | '+' | '.join([f'{x}-{y-1}' for x,y in zip(bd,bd[1:])]+[f'{bd[-1]}+'])+' | 8 or more lands |\n|---|---|---|---|---|---|')
        for s in SY: ws=D[v]['base']['wins'][s]; w(f"| {s} | "+' | '.join(f'{x:g}' for x in c['pay'][s])+f" | 1 in {1/sum(1/x for x in ws if x):.0f} |")
        w('')
    return D,L,w,out
if __name__=='__main__':
    D,L,w,out=results('A'); extra=f'{H}/notes.md'
    if os.path.exists(extra): L.append(open(extra).read())
    open(out,'w').write('\n'.join(L)+'\n'); print('written',out)
