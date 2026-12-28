"""Referee for the written rounds. Knows only EVENTS.md and the rules in configs/A.json, nothing from model.c. It plays every round again from its events and works
out each win, hit, fall and spin count by itself.
python3 check_books.py sample          the sample rounds
python3 check_books.py all [n]         the big files: every line for order, sums and steps of 0.1x, and n rounds a mode (default 20,000) replayed in full; then the weight tables"""
import json,sys,os,io,math,random
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(f'{H}/configs/A.json')); S=list(C['pay']); CAP=C['cap']*100; PL=[(c,r) for c in range(6) for r in range(5)]; WORDS=set(S)|{'gate','wild','ch1','ch2'}|{f'wild{m}' for m in C['multipliers']}; SPINS={4:10,5:12,6:15}
def need(ok,*why):
    if not ok: raise AssertionError(' '.join(map(str,why)))
def pays(s,n): return round(100*C['pay'][s][sum(n>=b for b in C['bands'])-1])
near=lambda a,b:abs(a[0]-b[0])+abs(a[1]-b[1])==1; num=lambda w:int(w[4:] or 0)
def expect(g):          # what must pay on this board
    W=[p for p in PL if g[p[0]][p[1]].startswith('wild')]; h=min(len(W),C['wilds_that_count']); o={}
    for s in S:
        at=[p for p in PL if g[p[0]][p[1]]==s]
        if at and len(at)+h>=C['bands'][0]: o[s]=(len(at)+h,at)
    return o,W
def replay(b,mode):
    E=b['events']; i=0; total=0; tp=lambda L:[tuple(p) for p in L]
    need(b['payoutMultiplier']%10==0 and 0<=b['payoutMultiplier']<=CAP,'pay',b['payoutMultiplier']); buy=mode not in('base','boost')
    def nxt(t):
        nonlocal i
        need(i<len(E) and E[i]['t']==t,'expected',t,'got',E[i]['t'] if i<len(E) else None,'at',i); i+=1; return E[i-1]
    def spin(kind,step,sticky,tally):          # from the reveal to the last tumble. sticky: {place: number}
        nonlocal i,total
        e=nxt('reveal'); g=e['grid']; need(e['mode']==kind and len(g)==6 and all(len(c)==5 for c in g) and all(w in WORDS for c in g for w in c),'board'); ch={p for p in PL if g[p[0]][p[1]][:2]=='ch'}; need(all(g[c][r]=='ch2' for c,r in ch),'new challengers have 2 health'); new=0; need(kind!='base' or not any(w[:4]=='wild' and w!='wild' for c in g for w in c),'a new wild has no number')
        if kind in('flood','free'):
            need(len(sticky)+len(ch)<=C[kind]['max_wilds'],'too many')
        while True:
            w,W=expect(g)
            if kind=='night' or kind in('flood','free'): need(all(num(g[c][r])>0 for c,r in W),'wild without number in a bonus')
            if not w: need(not(i<len(E) and E[i]['t']=='win'),'win on a board that does not pay'); return e,g,False,new
            v=nxt('win'); need({x['s']:(x['n'],sorted(tp(x['at'])),x['amt']) for x in v['wins']}=={s:(n,at,pays(s,n)) for s,(n,at) in w.items()},'wins'); need(sorted((tuple(x['at']),x['m']) for x in v['wilds'])==sorted((p,num(g[p[0]][p[1]])) for p in W),'wilds')
            base=sum(pays(s,n) for s,(n,_) in w.items()); m=math.prod(max(1,num(g[c][r])) for c,r in W); amt=min(base*m*step,CAP-total); need((v['base'],v['mult'],v['step'],v['amt'])==(base,m,step,amt),'amounts',v['base'],v['mult'],v['step'],v['amt'],'want',base,m,step,amt); total+=amt; need(v['total']==total,'total')
            if total==CAP: need(nxt('max')['amt']==CAP,'max'); return e,g,True,new
            hit={}
            for p in ch:
                k=sum(1 for n,at in w.values() if any(near(p,q) for q in at) or any(near(p,q) for q in W))
                if k: hit[p]=max(0,int(g[p[0]][p[1]][2])-k)
            if hit: need({tuple(x['at']):x['hp'] for x in nxt('hurt')['list']}==hit,'hurt')
            dead=[p for p in hit if hit[p]==0]; g=[c[:] for c in g]
            for p in hit: g[p[0]][p[1]]=f'ch{hit[p]}'
            if dead:
                L=nxt('beaten')['list']; need(sorted(tuple(x['at']) for x in L)==sorted(dead) and all(x['m'] in C['multipliers'] for x in L),'beaten')
                for x in L:
                    p=tuple(x['at']); g[p[0]][p[1]]=f"wild{x['m']}"; ch.discard(p); new+=1
                    if kind in('flood','free'): sticky[p]=x['m']
                    if tally is not None: need(x['beaten']==min(3,tally+new),'beaten count')
            gone={p for _,at in w.values() for p in at}|({p for p in W} if kind not in('flood','free') else set()); t=nxt('tumble'); G,F=t['grid'],t['from']; mv={}
            for c in range(6):
                spots=[r for r in range(5) if not(kind in('flood','free') and (c,r) in sticky)]; keep=[r for r in spots if (c,r) not in gone]; n=len(spots)-len(keep); want=[-n+k for k in range(n)]+keep
                need([F[c][r] for r in spots]==want and all(F[c][r]==r for r in range(5) if r not in spots),'from, column',c)
                for r in range(5):
                    f=F[c][r]
                    if f>=0: need(G[c][r]==g[c][f],'fell wrong'); mv[c,f]=(c,r)
                    else: need(G[c][r] in S or G[c][r]=='gate' or (G[c][r]=='wild' and kind=='base'),'new symbol',G[c][r])
            ch={mv[p] for p in ch}; g=G
    gates=lambda g:[p for p in PL if g[p[0]][p[1]]=='gate']
    e,g,cap,_=spin('base',1,{},None); need('left' not in e,'left in the base game')
    if buy: q=gates(g); need(len(q)==4 and len({c for c,_ in q})==4 and total==0 and i==1 and not any(w[:2] in('wi','ch') for c in g for w in c),'board of a buy')
    if not cap and len(gates(g))>=C['gates_needed']:
        a=nxt('gates'); need(sorted(tp(a['at']))==gates(g) and a['spins']==SPINS[min(6,len(gates(g)))],'gates'); k=nxt('fight')['winner']; need(mode in('base','boost','random') or k==mode,'winner'); x=nxt('enter'); need(x['mode']==k and x['spins']==a['spins'],'enter')
        left=a['spins']; step=1; tally=0; st={}; rounds=0
        while left and not cap:
            left-=1; old=dict(st); r=E[i]
            if k=='flood':
                fl=r.get('float') or []; need(sorted((tuple(f['from']),f['m']) for f in fl)==sorted(old.items()),'float from'); st={tuple(f['to']):f['m'] for f in fl}; need(len(st)==len(old),'float to')
            need(all(r['grid'][c][q]==f'wild{m}' for (c,q),m in st.items()) and sum(w.startswith('wild') for c in r['grid'] for w in c)==len(st),'standing wilds'); need(r['left']==left and (r.get('step')==step if k=='night' else 'step' not in r),'left or step')
            e,g,cap,new=spin(k,step,st,tally if k=='night' else None)
            if cap: break
            if len(gates(g))>=C['gates_in_a_bonus']['needed']: m=nxt('more'); left+=C['gates_in_a_bonus']['extra_spins']; need(sorted(tp(m['at']))==gates(g) and m['add']==5 and m['left']==left,'more')
            if k=='night':
                tally+=new
                while tally>=3:
                    tally-=3
                    if rounds<C['night']['max_rounds']: rounds+=1; step+=1; left+=3; q=nxt('round'); need((q['round'],q['add'],q['step'],q['left'],q['beaten'])==(rounds,3,step,left,tally),'round')
        need(nxt('total')['amt']==total,'total')
    need(nxt('end')['amt']==total==b['payoutMultiplier'] and i==len(E),'end'); return True
def lines(m):
    import zstandard; f=open(f'{H}/publish/books_{m}.jsonl.zst','rb'); return io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f,read_size=1<<20),encoding='utf-8')
if __name__=='__main__':
    bad=0
    if sys.argv[1]=='sample':
        for m in('base','boost','random','night','flood','free'):
            L=[json.loads(x) for x in open(f'{H}/publish/sample/{m}.jsonl')]
            for n,b in enumerate(L):
                try: need(b['id']==n,'id'); replay(b,m)
                except (AssertionError,KeyError,IndexError) as x: bad+=1; print('BAD',m,b['id'],type(x).__name__,x)
            print(m,len(L),'rounds replayed')
    else:
        full=int(float(sys.argv[2])) if len(sys.argv)>2 else 20000; R=random.Random(5); IX=json.load(open(f'{H}/publish/index.json'))['modes']; table={}
        for M in IX:
            m=M['name']; LUT=[tuple(map(int,x.split(','))) for x in open(f"{H}/publish/{M['weights']}")]; n=len(LUT); pick=set(R.sample(range(n),min(n,full))); W=sum(w for _,w,_ in LUT); done=cnt=raw=big=0; cost=M['cost']
            for k,x in enumerate(lines(m)):
                cnt+=1; raw+=len(x); big=max(big,len(x)); a=x.index('"payoutMultiplier":')+19; p=int(x[a:x.index(',',a)]); z=x.rindex('"amt":')+6; q=int(x[z:x.index('}',z)])
                if not(x.startswith('{"id":%d,'%k) and LUT[k][0]==k and LUT[k][2]==p==q and p%10==0 and 0<=p<=CAP and LUT[k][1]>0): bad+=1; print('BAD LINE',m,k) if bad<20 else None
                if k in pick or p==CAP:
                    try: replay(json.loads(x),m); done+=1
                    except (AssertionError,KeyError,IndexError) as err: bad+=1; print('BAD',m,k,type(err).__name__,err) if bad<20 else None
            need(cnt==n,'lines',cnt,n); sh=lambda f:sum(w for _,w,p in LUT if f(p))/W; mean=sum(w*p for _,w,p in LUT)/W/100; sq=sum(w*p*p for _,w,p in LUT)/W/1e4; best=max(LUT,key=lambda t:t[1])
            table[m]=dict(cost=cost,rounds=n,replayed=done,rtp=mean/cost,win_1_in=1/sh(lambda p:p>0),cap_1_in=1/sh(lambda p:p>=CAP),over_5000x=sh(lambda p:p>500000),over_10000x=sh(lambda p:p>1000000),spread_per_bet_paid=math.sqrt(sq-mean*mean)/cost,different_pays=len({p for _,_,p in LUT}),heaviest_round=best[1]/W,sum_of_weights=W,sum_below_2_64=W<2**64,biggest_round_bytes=big,unpacked_bytes=raw)
            t=table[m]; print(f"{m:7s} {n:,} rounds, {done:,} replayed | RTP {100*t['rtp']:.6f}% | win 1 in {t['win_1_in']:.3f} | 50,000x 1 in {t['cap_1_in']:,.0f} | >5,000x {t['over_5000x']:.2e} >10,000x {t['over_10000x']:.2e} | spread {t['spread_per_bet_paid']:.1f} | {t['different_pays']:,} different pays, heaviest round {100*t['heaviest_round']:.4f}%",flush=True)
        v=[t['rtp'] for t in table.values()]; ok=all(.96<=x<=.967 for x in v) and max(v)-min(v)<=.005 and all(t['cap_1_in']<1e7 and t['win_1_in']<50 and t['sum_below_2_64'] and t['biggest_round_bytes']<1e6 and t['unpacked_bytes']<2**32 and t['rounds']>=100000 for t in table.values()); print('limits kept' if ok else 'LIMITS BROKEN'); bad+=not ok; json.dump(table,open(f'{H}/publish/check.json','w'),indent=1)
    print('ALL FINE' if not bad else f'{bad} PROBLEMS'); sys.exit(bad>0)
