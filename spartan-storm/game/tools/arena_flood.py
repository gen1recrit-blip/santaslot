"""The arena of the FLOODED ARENA for ex_arena.py: crowd, banners and fires in the storm's light, clear where the sky is. What is under the sea is one flat blue. The sea itself, the clouds, the rain and the bolts are drawn by the game (src/world_flood.ts)."""
import film as F,cv2,numpy as np,math; from film import W,H; from pack import Atlas
FD='../flood/'
class Arena:
    parts=[(121,586,118,126),(1683,586,118,126),(655,612,102,112),(1165,612,102,112),(449,655,182,150),(1340,651,144,154),(296,352,72,54),(1552,352,72,54),(1283,386,62,56),(576,389,60,54),(815,403,60,52),(1045,407,58,54)]
    fires=[(174,690,.83),(704,700,.60),(1215,700,.60),(1747,692,.83)]
    def __init__(s):
        s.ar=np.load(FD+'arena/s.npy',mmap_mode='r'); s.iv=cv2.imread(FD+'arena/iv.png',0); s.TH=int(np.where(s.iv.max(1)>2)[0].max())+2; yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); g=np.zeros((H//4,W//4),np.float32)
        for x,y,k in F.FIRES: g+=np.clip(1-np.hypot((xx*4-x)/1.05,yy*4-y+20)/(250*k),0,1)**1.7*.40
        s.G=cv2.resize(cv2.merge([np.clip(g,0,1)*v for v in(6,26,52)]),(W,H),interpolation=cv2.INTER_LINEAR)/110+1
    def pic(s,k):
        o=np.zeros((H,W,3),np.uint8); o[:]=(128,68,28); q=np.array(s.ar[k%48]); o[:832]=np.clip(q[:832].astype(np.float32)*s.G[:832]+.5,0,255).astype(np.uint8); a=np.full((H,W),255,np.uint8); a[:s.TH]=255-s.iv[:s.TH]; o[:s.TH]=cv2.min(o[:s.TH],cv2.merge([a[:s.TH]]*3)); return np.dstack([o,a])
    def seen(s):          # the whole place between two bolts, without ship and raft: for the dark panel of the board
        import floodfilm as L; L.Galley=lambda:None; L.Gold=lambda ks:None; S=L.Flood([]); S.ship=S.raft=lambda *a:None; S.tip=lambda n,k:(1596,268); L.STRIKES[:]=[]; L.RN[:]=[]; L.CRAWL[:]=[]; L.rings=lambda *a:None; return S.back(3.)
    def tintplate(s,pl): return np.clip(pl.astype(np.float32)*np.array((1.,.90,.86),np.float32),0,255).astype(np.uint8)
    def sky(s,out):
        t=np.linspace(0,1,260,dtype=np.float32)[:,None]; h=lambda v:np.array([int(v[i:i+2],16) for i in(5,3,1)],np.float32); g=np.repeat((h('#0f1634')*(1-t)+h('#43538c')*t)[:,None],8,1); g=np.vstack([g,np.repeat(g[-1:],s.TH-260,0)]).astype(np.uint8); A=Atlas('flood_sky',1.,512); A.add('grad',np.dstack([g,np.full((s.TH,8),255,np.uint8)]),0,0); A.extra.update(h=s.TH); A.save(out)
