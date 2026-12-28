"""names example rounds in the big files (for tests and the reviewers' replay list): publish/cases.json, same words as sample/index.json"""
import json,os; from sample import kinds; from check_books import lines,H
W=sorted({x['what'] for x in json.load(open(f'{H}/publish/sample/index.json'))}); out=[]
for m in('base','boost','random','night','flood','free'):
    got={}; want={x['what'] for x in json.load(open(f'{H}/publish/sample/index.json')) if x['mode']==m}
    for k,x in enumerate(lines(m)):
        if k<12000 or '"t":"max"' in x or (k<120000 and ('"spins":15' in x or '"spins":12' in x)):
            b=json.loads(x)
            for q in kinds(b):
                if len(got.setdefault(q,[]))<3: got[q].append((k,b['payoutMultiplier']))
        if k>12000 and want<=set(got) and any(q.startswith('max') for q in got): break
    out+=[dict(mode=m,id=k,pays=p,what=q) for q,L in sorted(got.items()) for k,p in L]; print(m,len(got),'kinds; not in the first part of the file:',sorted(want-set(got)),flush=True)
json.dump(out,open(f'{H}/publish/cases.json','w'),indent=0)
