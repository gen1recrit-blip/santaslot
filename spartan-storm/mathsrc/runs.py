"""python3 runs.py first|more <seed> [versions] : plays the versions in configs/ and keeps every run in runs/<version>_<mode>_<seed>.json (more seeds = smaller errors)"""
import subprocess,sys,os,time
H=os.path.dirname(os.path.abspath(__file__)); size,seed=sys.argv[1],int(sys.argv[2]); V=sys.argv[3] if len(sys.argv)>3 else 'BAC'
N=dict(first=dict(base=2.5e8,boost=6e7,night=2e6,flood=4e6,free=6e6,random=2e6,life=6e3),more=dict(night=1.5e7,flood=1.5e7,free=3e7,base=1e9,boost=2e8,random=1e7,life=1e5))[size]
EX=dict(night=(2,5),flood=(2,5),free=(2,5))
for v in V:
    for m,n in N.items():
        for e in (0,)+EX.get(m,()):
            f=f'{H}/runs/{v}_{m}{"" if not e else f"+{e}"}_{seed}.json'
            if os.path.exists(f): continue
            t=time.time(); n_=n if not e else n/5
            o=subprocess.run(['nice','-n','15',f'{H}/model',f'{H}/configs/{v}.json',m,str(int(n_)),str(seed*1000+ord(v)*10+len(m)+e),str(e)],capture_output=True,text=True,check=True).stdout; open(f+'.part','w').write(o); os.rename(f+'.part',f); print(v,m,e,f'{n_:.0f} rounds {time.time()-t:.0f}s',flush=True)
