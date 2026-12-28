"""All sounds of the game out of ../snd/wav:   python3 tools/ex_sound.py      (then node tools/build.mjs)
Writes public/a/snd/*.mp3, src/snd.json (where each one is) and the snd/ lines of src/manifest.json. To swap a sound: change its letter here and run it again."""
PICK=dict(sword='A',shackles='I',beaten='A',clash='B',sand='A',sea='B',night='B',gasp='A')
import os,sys,json,subprocess; import numpy as np; from scipy.io import wavfile
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=os.path.join(os.path.dirname(G),'snd','wav')+'/'; O=G+'/public/a/snd/'; SR=44100; os.makedirs(O,exist_ok=True)
new=lambda no,k,n:'new/%s%s_%s.wav'%(no,PICK[k],n)
# name in the game: file.   FX comes with the game, LATE once the board stands
FX=dict(press='01_spin_press.wav',land1='02_symbols_land_1_clay.wav',land2='03_symbols_land_2_stone.wav',land3='04_symbols_land_3_metal.wav',helmet='05_win_helmet.wav',shield='06_win_shield.wav',sword=new('07','sword','win_sword'),trident='08_win_trident.wav',cup='09_win_cup.wav',jug='10_win_jug.wav',horn='11_win_horn.wav',torch='12_win_torch.wav',
    shackles=new('13','shackles','win_shackles'),wild='14_wild.wav',gate='15_gate_opens.wav',chland='16_challenger_lands.wav',chhit='17_challenger_hit.wav',chbeat=new('18','beaten','challenger_beaten'),knock='19_symbols_knocked_off.wav',tick='20_count_tick.wav',end='21_count_end.wav',sand=new('23','sand','big_sword_in_sand'),gasp=new('30','gasp','crowd_gasps'))
LATE=dict(clash=new('22','clash','swords_clash'),cheers='29_crowd_cheers.wav',start='31_bonus_starts.wav',total='32_total_win.wav',near='24_thunder_near.wav',far='25_thunder_far.wav')
LOOPS=dict(music=('new/music_2_big_movie_score.wav',128),crowd=('28_crowd_talking_loop.wav',112),sea=(new('26','sea','rain_and_sea_loop'),112),night=(new('27','night','night_torches_loop'),112))
PRE=.25          # a loop file begins with its own last quarter of a second and ends with its first: any stretch of exactly one round inside it runs on without a gap, whatever the browser adds in front
MARK=.05         # every other file begins with a click at this moment: the game looks for it and so knows where the sounds really are
def wav(f):
    r,x=wavfile.read(W+f); assert r==SR,f; x=x.astype(np.float32)/32768; return x if x.ndim==2 else np.column_stack([x,x])
def trim(x,fl=.0011):          # without the silence at the end
    n=np.where(np.abs(x).max(1)>fl)[0][-1]+1; n=min(len(x),n+int(.02*SR)); x=x[:n].copy(); k=min(n,int(.03*SR)); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
def lone():          # one symbol landing by itself, six of them: the same pieces the big landing is made of (../snd/fx.py), for the few that drop after a win
    sys.path.insert(0,os.path.dirname(W[:-1])); import fx; r=fx.R(77); o={}
    for n,k in enumerate(('clay','stone','bronze','wood','stone','clay')):
        q=fx.mix(.5); mk,eta,Ts,g,tau,lv=fx.KIND[k]; f=mk(r); fx.add(q,fx.lev(fx.ring(fx.push(.03,[(0,r.uniform(*tau),1.),(.016,r.uniform(*tau),.18)]),f,fx.loss(f,Ts,eta),np.array(g)*r.uniform(.7,1.2,len(f)),.45,.12,0,r),lv),0)
        fx.add(q,fx.lev(fx.ring(fx.push(.02,[(0,.0022,1.)]),np.array([152,218,305,402])*r.uniform(.9,1.1),[.060,.050,.042,.034],[.7,.8,.8,.5],.25,.1,0,r),-6),0); q=fx.verb(q,'small',-15); q=fx.lp(q,8800,1) if hasattr(fx,'lp') else q; o['drop%d'%(n+1)]=np.asarray(q*(.45/np.abs(q).max()),np.float32)
    return o
def mp3(x,name,kb):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-threads','1','-c:a','libmp3lame','-b:a','%dk'%kb,'-compression_level','0','-map_metadata','-1','-id3v2_version','0',O+name+'.mp3'],stdin=subprocess.PIPE); p.communicate(np.clip(x,-1,1).astype('<f4').tobytes()); assert p.returncode==0
def sprite(name,D,kb):
    L=[np.zeros((int(.15*SR),2),np.float32)]; L[0][int(MARK*SR):int(MARK*SR)+6]=np.array([.35,.9,.95,-.95,-.9,-.35],np.float32)[:,None]; at=len(L[0]); S={}
    for n,x in D.items(): x=trim(x); S[n]=[round(at/SR,5),round(len(x)/SR,4)]; g=np.zeros((int(.09*SR),2),np.float32); L+=[x,g]; at+=len(x)+len(g)
    mp3(np.concatenate(L),name,kb); print(name,round(at/SR,1),'s',os.path.getsize(O+name+'.mp3')//1024,'KB'); return S
T=dict(mark=MARK,pre=PRE,s={},loop={}); fx_={n:wav(f) for n,f in FX.items()}; fx_.update(lone()); T['s']['fx']=sprite('fx',fx_,112); del fx_; T['s']['late']=sprite('late',{n:wav(f) for n,f in LATE.items()},112)
for n,(f,kb) in LOOPS.items():
    x=wav(f); k=int(PRE*SR); mp3(np.concatenate([x[-k:],x,x[:k]]),n,kb); T['loop'][n]=round(len(x)/SR,6); print(n,T['loop'][n],'s',os.path.getsize(O+n+'.mp3')//1024,'KB')
json.dump(T,open(G+'/src/snd.json','w'),separators=(',',':')); M=json.load(open(G+'/src/manifest.json')); M['files']={k:v for k,v in M['files'].items() if not k.startswith('snd/')}
for n in ('fx','late',*LOOPS): M['files']['snd/%s.mp3'%n]=os.path.getsize(O+n+'.mp3')
open(G+'/src/manifest.json','w').write(json.dumps(M,separators=(',',':'),ensure_ascii=False)); print('all',round(sum(v for k,v in M['files'].items() if k.startswith('snd/'))/1048576,2),'MB', PICK)
