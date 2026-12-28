"""every round of the big files, quickly: the wins inside add up to the pay, the pay equals the table, whole steps of 0.1x; and the file is the one the referee went through"""
import json,re,os,zstandard; from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))+'/publish/'; K=json.load(open(H+'check.json')); W=re.compile(rb'"amt":(\d+),"total":(\d+)\}')
def one(M):
    m=M['name']; T=[tuple(map(int,x.split(','))) for x in open(H+M['weights'])]; bad=n=raw=0; f=open(H+M['events'],'rb'); r=zstandard.ZstdDecompressor().stream_reader(f); rest=b''
    while True:
        b=r.read(1<<24); raw+=len(b); L=(rest+b).split(b'\n'); rest=L.pop()
        for x in L:
            a=x.index(b'"payoutMultiplier":')+19; p=int(x[a:x.index(b',',a)]); w=W.findall(x); s=sum(int(q) for q,_ in w); end=int(x[x.rindex(b'"amt":')+6:x.rindex(b'}]}')]); i,_,t=T[n]; n+=1
            bad+=not(s==p==t==end and i==n-1 and p%10==0 and (int(w[-1][1]) if w else 0)==p and x.startswith(b'{"id":%d,'%i))
        if not b: break
    S=sum(w for _,w,_ in T); return m,n,len(T)==n and not rest,bad,sum(w*p for _,w,p in T)/S/100/M['cost'],max(p for *_,p in T)/100,raw==K[m]['unpacked_bytes'],os.path.getsize(H+M['events'])/1e6
if __name__=='__main__':
    with ProcessPoolExecutor(2) as P:
        for m,n,full,bad,rtp,top,same,mb in P.map(one,json.load(open(H+'index.json'))['modes']): print(f'{m:7s} {n:,} rounds, complete {full}, wrong {bad} | RTP {100*rtp:.6f}% | highest {top:,.0f}x | same file as checked {same} | {mb:.0f} MB',flush=True)
