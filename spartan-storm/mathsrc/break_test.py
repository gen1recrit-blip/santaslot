"""does the referee notice faults? Changes one value in a written round on purpose, many times.  python3 break_test.py [tries a round]"""
import sys,json,random,copy,collections; N=int(sys.argv[1]) if len(sys.argv)>1 else 100; sys.argv=['x']; import check_books as K
R=random.Random(9); seen=0; same=0; missed=collections.Counter()
def leaves(o,path=()):
    if isinstance(o,(dict,list)):
        for k,v in (o.items() if isinstance(o,dict) else enumerate(o)): yield from leaves(v,path+(k,))
    else: yield path,o
def quiet(E,p):          # a board with no win after it: another symbol there is another round that could really happen
    return p[1]=='grid' and not(p[0]+1<len(E) and E[p[0]+1]['t']=='win')
for m in('base','boost','random','night','flood','free'):
    for x in open(f'{K.H}/publish/sample/{m}.jsonl'):
        b=json.loads(x); E=b['events']; L=list(leaves(E)); K.replay(b,m)
        for _ in range(N):
            p,v=R.choice(L); c=copy.deepcopy(b); q=c['events']
            for k in p[:-1]: q=q[k]
            q[p[-1]]=(v+R.choice((-1,1,2))) if isinstance(v,int) else R.choice([w for w in sorted(K.WORDS) if w!=v])
            try: K.replay(c,m)
            except Exception: seen+=1; continue
            if quiet(E,p): same+=1
            else: missed[(E[p[0]]['t'],p[1],v,q[p[-1]])]+=1
print(f'{seen+same+sum(missed.values()):,} changes: {seen:,} noticed, {same:,} only made another round that could really happen (a symbol on a board where nothing pays), {sum(missed.values())} missed',dict(missed.most_common(8)))
