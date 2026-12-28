"""finds the odds that give a bonus the average (and the 50,000x chance) it should have.   from solve import *"""
from tune import *
LOW=[78,15,4,1.5,.8,.4,.2,.07,.03]; TOP=[50,8,4,4,6,8,7,6,7]                      # x2 x3 x4 x5 x8 x10 x15 x20 x25: an ordinary list and one full of big ones
def mix(w,lo=LOW,top=TOP): v=[(1-w)*a/sum(lo)+w*b/sum(top) for a,b in zip(lo,top)]; return [round(100*x/sum(v),2) for x in v]
def W2(h,sk): l=(100-4*h)/5; return {k:round(v,2) for k,v in zip(SY,[h*.85,h*.95,h*1.05,h*1.15]+[l*(1+sk*x) for x in(-1,-.5,0,.5,1)])}
def setw(c,m,w): c[m]['multiplier_odds' if m in('night','base') else 'multiplier_odds_by_wilds']=mix(w) if m in('night','base') else [mix(w)]
def avg(c,m,n,seed=1): d=run(c,m,n,seed); return ps(d['pay_'+m])[0],d
def tune_w(c,m,target,n=4e5,lo=0.,hi=.5,it=9,seed=1):
    """share of the 'big' list that gives the average (same random numbers every time, so the search is smooth)"""
    f=lambda w:(setw(c,m,w),avg(c,m,n,seed)[0])[1]; a,b=f(lo),f(hi)
    if a>target: setw(c,m,lo); return lo,a
    if b<target: setw(c,m,hi); return hi,b
    for _ in range(it):
        w=(lo+hi)/2; v=f(w)
        if v<target: lo,a=w,v
        else: hi,b=w,v
    w=lo+(hi-lo)*(target-a)/(b-a); return w,f(w)
def ch(u):   # challengers a spin by how many wilds stand; u = how eager they are once a wild stands
    p=lambda x:[round(100-x),round(x)] if x<=100 else [0,round(200-x),round(x-100)]
    return [[0,20,50,30],p(50*u),p(30*u),p(25*u),p(20*u),p(15*u),p(10*u),p(8*u),[1]]
PRICE=dict(A=dict(random=90,night=60,flood=120,free=240),B=dict(random=100,night=60,flood=150,free=300),C=dict(random=120,night=75,flood=150,free=400))
ODDS=dict(A=dict(night=70,flood=20,free=10),B=dict(night=25,flood=8,free=3),C=dict(night=70,flood=21,free=9))
PAYS=dict(
A=dict(helmet=[4,8,20,60],shield=[2.5,5,15,40],sword=[2,4,10,25],trident=[1.2,2.5,7,20],cup=[.9,1.8,5,12],jug=[.8,1.6,4.5,10],horn=[.7,1.5,4,9],torch=[.6,1.3,3.5,8],shackles=[.5,1.1,3,7]),
B=dict(helmet=[6,15,40,100],shield=[3,8,20,60],sword=[2,5,15,40],trident=[1.5,4,10,30],cup=[.9,2.2,6,15],jug=[.7,1.8,5,12],horn=[.6,1.5,4,10],torch=[.5,1.2,3,8],shackles=[.4,1,2.5,6]),
C=dict(helmet=[10,25,75,250],shield=[4,10,30,100],sword=[2,5,15,50],trident=[1.5,4,12,40],cup=[.8,2,6,20],jug=[.7,1.7,5,15],horn=[.6,1.5,4,12],torch=[.5,1.2,3,10],shackles=[.3,.8,2.5,8]))
HEAVY=[30,3,2,3,4,8,10,12,28]                                                       # like TOP with most of it on x25
def chal(u,first=(0,20,50,30)): return [list(first)]+ch(u)[1:]
def top(t): solve_top(t)
def solve_top(t): mix.__defaults__=(LOW,t)
W0=lambda h,l:{k:round(v,2) for k,v in zip(SY,[h*.85,h*.95,h*1.05,h*1.15]+[l*.94,l*.97,l,l*1.03,l*1.06])}
def start(nm):
    """the frame every version starts from"""
    tt,ct,wild,gate=dict(A=(1.58,2.8,.0025,.0211),B=(1.52,2.85,.0022,.0206),C=(1.43,2.9,.0020,.01965))[nm]
    return dict(name=nm,cap=50000,health=2,wild_in_win_hits=True,wilds_that_count=2,gates_needed=4,extra_spins_by_gates=[0,2,5],gates_in_a_bonus=dict(needed=3,extra_spins=5),bands=[8,10,12,15],pay=PAYS[nm],multipliers=[2,3,4,5,8,10,15,20,25],prices=PRICE[nm],bonus_odds=ODDS[nm],
     base=dict(gate_per_cell=gate,wild_per_cell=wild,weights=W0(9,12.8),thick_symbols=2,thick_times=tt,challenger_spin=dict(chance=1/12,second_challenger=.05,weights=W0(7.5,14),thick_symbols=3,thick_times=ct),multiplier_odds=[40,24,14,10,5,3,2,1,1]),
     boost=dict(cost=3,gate_per_cell=.034,thick_times=tt),
     night=dict(spins=10,gate_per_cell=.0135,beaten_for_a_round=3,extra_spins=3,max_rounds=9,wild_per_cell=0.,weights=W2(5,.15),thick_symbols=3,thick_times=1.9,challengers_per_spin=[0,15,40,30,15],challenger_per_new_cell=0.,multiplier_odds=mix(.02)),
     flood=dict(spins=10,gate_per_cell=.0135,max_wilds=6,weights=W2(9.5,.08),thick_symbols=3,thick_times_by_wilds=[2.9,1,1],challengers_per_spin_by_wilds=chal(.5,(0,10,50,40))[:6]+[[1]],challenger_per_new_cell=0.,multiplier_odds_by_wilds=[mix(.02)]),
     free=dict(spins=10,gate_per_cell=.0135,max_wilds=8,weights=W2(9.5,.08),thick_symbols=3,thick_times_by_wilds=[3.1,1,1],challengers_per_spin_by_wilds=chal(1.4,(0,5,45,50)),challenger_per_new_cell=0.,multiplier_odds_by_wilds=[mix(.02)]))
def tune(c,m,key,target,lo,hi,n=2e5,it=7,seed=1,idx=None):
    """any single dial of a bonus -> average"""
    def f(x):
        if idx is None: c[m][key]=x
        else: c[m][key][idx]=x
        return avg(c,m,n,seed)[0]
    a,b=f(lo),f(hi)
    if not a<target<b: print('   target out of reach',key,lo,'%.1f'%a,hi,'%.1f'%b); x=lo if abs(a-target)<abs(b-target) else hi; return x,f(x)
    for _ in range(it):
        x=(lo+hi)/2; v=f(x)
        if v<target: lo,a=x,v
        else: hi,b=x,v
    x=round(lo+(hi-lo)*(target-a)/(b-a),4); return x,f(x)
