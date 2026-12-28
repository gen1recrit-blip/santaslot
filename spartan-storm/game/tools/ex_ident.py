"""The sounds of the studio intro (SMUKIEZ), the same ones as in the studio's other games:   python3 tools/ex_ident.py <skiiresort>/frontend/assets
Writes public/a/snd/intro.mp3 and src/ident.json (where each one is), and its line in src/manifest.json."""
import os,sys,json,subprocess; import numpy as np
A=sys.argv[1].rstrip('/')+'/'; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=G+'/public/a/snd/intro.mp3'; SR=44100; MARK=.05
F=dict(land1='sfx_land_brick_1',land2='sfx_land_brick_2',land3='sfx_land_brick_3',hit='sfx_intro_hit_1',whoosh='sfx_intro_whoosh_1',shimmer='sfx_intro_shimmer_1',out='sfx_intro_out_1')
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',A+n+'.ogg','-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2)
L=[np.zeros((int(.15*SR),2),np.float32)]; L[0][int(MARK*SR):int(MARK*SR)+6]=np.array([.35,.9,.95,-.95,-.9,-.35],np.float32)[:,None]; at=len(L[0]); S={}
for n,f in F.items():
    x=rd(f); S[n]=[round(at/SR,5),round(len(x)/SR,4)]; g=np.zeros((int(.09*SR),2),np.float32); L+=[x,g]; at+=len(x)+len(g); print(n,S[n],'peak %.2f'%np.abs(x).max(),'rms first .3 s %.3f'%np.sqrt((x[:int(.3*SR)]**2).mean()))
x=np.concatenate(L); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','112k','-compression_level','0','-map_metadata','-1','-id3v2_version','0',O],input=x.astype(np.float32).tobytes(),check=True)
json.dump(dict(mark=MARK,s=S),open(G+'/src/ident.json','w'),separators=(',',':')); M=json.load(open(G+'/src/manifest.json')); M['files']['snd/intro.mp3']=os.path.getsize(O); open(G+'/src/manifest.json','w').write(json.dumps(M,separators=(',',':'),ensure_ascii=False)); print('intro.mp3',os.path.getsize(O)//1024,'KB',round(len(x)/SR,2),'s')
