"""The iron of the windows (menu, autoplay, bets, messages, info pages) as small pictures for the page, and both typefaces cut down to what is used.
cd ../blender && python3 ../game/tools/ex_win.py          -> ../game/src/win/*.webp, *.woff2 (they go inside the script)   ../game/raw/ui/info/*.webp (fetched when the info pages open)"""
import sys,os; sys.path.insert(0,os.getcwd()); sys.argv=['x']
import settings_ui as S,numpy as np,cv2,subprocess; from settings_ui import *
G='/home/claude/gladiator/game/'; O=G+'src/win/'; os.makedirs(O,exist_ok=True); Z=1.5
from PIL import Image
def save(n,q,d=O,**k): Image.fromarray(cv2.cvtColor(q,cv2.COLOR_BGRA2RGBA) if q.shape[2]==4 else cv2.cvtColor(q,cv2.COLOR_BGR2RGB)).save(d+n+'.webp',**(k or dict(lossless=True,quality=90,method=6)))
def put(n,f,w,h,pad,z=Z): q=picture(f,w,h,z,pad); save(n,q); return q
# plates that are stretched (their corners stay): name, drawing, units, corner, room round it. panel.ts knows the same numbers
put('back',lambda:(poly(cut(4,4,96,96,18),9),c.set_source_rgb(*INK),c.fill()),100,100,2)
put('dark',lambda:steel(cut(1,1,99,99,15),8,'#2b2733','#201c27','#8b8798'),100,100,6)
put('key',lambda:plate(rect(0,0,64,95)),64,95,6); put('keyon',lambda:plate(rect(0,0,64,95),True),64,95,6)
put('go',lambda:steel(cut(0,0,120,112,16),8,IRON_,IRON_,'#d9d6e6',4.6,2.6),120,112,6)
put('red',lambda:(steel(cut(0,0,100,54,14),7,'#c02630','#8f1a26','#ffb3a8',4.,2.2)),100,54,6)
put('knob',lambda:knob(38,38),76,76,1); put('grip',lambda:steel(rect(0,0,66,66),13,IRON_,IRON_,'#e6e3f0',3.6,2.2) or [(c.new_path(),c.set_line_cap(C.LINE_CAP_ROUND),c.set_source_rgb(.10,.09,.13),c.set_line_width(4.6),c.move_to(33+q,21.8),c.line_to(33+q,44.2),c.stroke()) for q in(-11,0,11)],66,66,5)
put('x',lambda:closex(38,38,34),76,76,1)
for k in('sound','mute','music','fast','space','info','home','+','-','x','stop','menu','auto'): put('g_'+{'+':'plus','-':'minus'}.get(k,k),lambda:glyph(k,26,26,1.62),52,52,1)
put('g_left',lambda:[(c.set_line_cap(C.LINE_CAP_ROUND),c.set_line_join(C.LINE_JOIN_ROUND),c.set_source_rgb(*col),c.set_line_width(7),c.new_path(),c.move_to(31,12+d),c.line_to(18,26+d),c.line_to(31,40+d),c.stroke()) for d,col in((2.4,(.10,.08,.13)),(0,(1,1,1)))],52,52,1)
put('g_spin',lambda:[icon('spin',26,26+d,1.5,col) for d,col in((2.4,(.10,.08,.13)),(0,(1,1,1)))],52,52,1)
# ------------------------------------------------------------------ letters
U="U+0020-007E,U+00A0,U+00A3,U+00A5,U+00A9,U+00B7,U+00D7,U+2013,U+2019,U+20AC,U+2212,U+2022"
for n,f in(('cinzel','Cinzel-Black'),('fredoka','Fredoka-Bold')): subprocess.run([sys.executable,'-m','fontTools.subset','../fonts/%s.ttf'%f,'--unicodes='+U,'--flavor=woff2','--layout-features=kern','--output-file=%s%s.woff2'%(O,n)],check=True)
print('parts',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB',len(os.listdir(O)))
