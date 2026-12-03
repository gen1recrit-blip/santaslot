# Gnome Sweet Gnome - bakes the Blender animation (rig2_anim.py) for the game, and tests it.
import bpy, os, math, json
from mathutils import Vector, Quaternion, Matrix
sc=bpy.data.scenes['Gnome2']; bpy.context.window.scene=sc; R=bpy.data.objects['GnomeRig2']; PB=R.pose.bones; S=0.01; FPS=30
D=os.path.expanduser('~/Documents/GnomeSweetGnome/blender'); CLIPS=json.loads(sc['clips']); cur=[sc.frame_end]; SWK=json.loads(sc['swkeys'])
def swval(cn,k,fi):
    v=0
    for fr,val in sorted(SWK[cn].get(k,[])):
        if fr<=fi: v=val
    return v
MESHES=[o for o in sc.collection.all_objects if o.type=='MESH' and 'layer' in o]
# ---- bake for the game ----
bnames=[]; 
def bi(n):
    if n not in bnames: bnames.append(n)
    return bnames.index(n)
parts=[]
for o in sorted(MESHES,key=lambda o:o['layer']):
    me=o.data; p=dict(name=o.name.split('.')[0],layer=round(o['layer'],2))
    for k in ('group','gi'):
        if k in o: p[k]=o[k]
    if 'ell' in o:
        cx,cy,rx,ry=o['ell']; m=me.materials[0]; p.update(type='ell',bone=bi(o['rigid']),cx=round(cx-747,1),cy=round(cy-1855,1),rx=rx,ry=ry,color=[round(x,3) for x in m['col']],alpha=m['alpha'])
    else:
        gn={g.index:g.name for g in o.vertex_groups}; uv=me.uv_layers[0]; uvs=[None]*len(me.vertices); vb=[]; vw=[]; vs=[]
        for poly in me.polygons:
            for li in poly.loop_indices: uvs[me.loops[li].vertex_index]=[round(uv.data[li].uv.x,4),round(1-uv.data[li].uv.y,4)]
        for vtx in me.vertices:
            ws=sorted([(bi(gn[g.group]),g.weight) for g in vtx.groups if g.weight>1e-4],key=lambda x:-x[1])[:3]; tot=sum(w for _,w in ws)
            ws+= [(0,0.0)]*(3-len(ws)); vb+=[b for b,_ in ws]; vw+=[round(w/tot,4) for _,w in ws]; vs+=[round(vtx.co.x/S,2),round(-vtx.co.z/S,2)]
        idx=[]
        for poly in me.polygons: q=list(poly.vertices); idx+=[q[0],q[1],q[2],q[0],q[2],q[3]]
        p.update(type='mesh',img=o['img'],v=vs,uv=[x for u in uvs for x in u],idx=idx,vb=vb,vw=vw)
        if 'pivot' in o: p['pivot']=[round(o['pivot'][0]-747,1),round(o['pivot'][1]-1855,1)]
        if 'wrist' in o: p['wrist']=[round(o['wrist'][0]-747,1),round(o['wrist'][1]-1855,1)]
    parts.append(p)
RI={n:R.data.bones[n].matrix_local.inverted() for n in bnames}
out=dict(fps=FPS,bones=bnames,parts=parts,clips={}); offplane=0.0; skin_err=0.0; wrist_worst=0.0; checked=0
SWITCH=('handL','handR','mouth','eyes')
def aff(M): return [round(M[0][0],5),round(-M[2][0],5),round(-M[0][2],5),round(M[2][2],5),round(M[0][3]/S,2),round(-M[2][3]/S,2)]
def ap(m,x,y): return (m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5])
for cn,c in CLIPS.items():
    tr=[[] for _ in bnames]; sw={k:[] for k in SWITCH}; F=list(range(c['start'],c['end']+1))
    for fi,f in enumerate(F):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); Re=R.evaluated_get(dg); ms=[]
        for j,n in enumerate(bnames):
            M=Re.pose.bones[n].matrix @ RI[n]; offplane=max(offplane,abs(M[0][1]),abs(M[2][1])); a=aff(M); tr[j].append(a); ms.append(a)
        for k in SWITCH: sw[k].append(swval(cn,k,fi))
        # the hand's base must sit on the wrist end of the sleeve: check both, every frame
        for s in 'LR':
            sl=[p for p in parts if p['name']=='sleeve'+s][0]; hd=[p for p in parts if p.get('group')=='hand'+s and p['gi']==sw['hand'+s][-1]][0]
            def skin(p,x,y,i):
                X=Y=0.0
                for q in range(3):
                    w=p['vw'][i*3+q]
                    if w: xx,yy=ap(ms[p['vb'][i*3+q]],x,y); X+=w*xx; Y+=w*yy
                return X,Y
            near=sorted(range(len(sl['v'])//2),key=lambda i:(sl['v'][2*i]-sl['wrist'][0])**2+(sl['v'][2*i+1]-sl['wrist'][1])**2)[0]
            wb=sl['vb'][near*3]; wx,wy=ap(ms[wb],*sl['wrist']); hx,hy=ap(ms[hd['vb'][0]],*hd['pivot']); wrist_worst=max(wrist_worst,math.hypot(wx-hx,wy-hy)); checked+=1
        if fi%9==0:   # does the game's skinning land where Blender's own deformation does?
            for o in MESHES:
                if 'ell' in o or 'group' in o: continue
                p=[q for q in parts if q['name']==o.name.split('.')[0]][0]; ev=o.evaluated_get(dg).data.vertices
                for i in range(0,len(ev),7):
                    X=Y=0.0
                    for q in range(3):
                        w=p['vw'][i*3+q]
                        if w: xx,yy=ap(ms[p['vb'][i*3+q]],p['v'][2*i],p['v'][2*i+1]); X+=w*xx; Y+=w*yy
                    skin_err=max(skin_err,math.hypot(X-ev[i].co.x/S,Y+ev[i].co.z/S))
    for j in range(len(bnames)):
        if all(x==tr[j][0] for x in tr[j]): tr[j]=[tr[j][0]]
    for k in SWITCH:
        if all(x==sw[k][0] for x in sw[k]): sw[k]=[sw[k][0]]
    out['clips'][cn]=dict(loop=c['loop'],n=len(F),tr=tr,sw=sw)
used={(k,v) for c_ in out['clips'].values() for k,arr in c_['sw'].items() for v in arr}     # hand and mouth shapes no move uses are left out of the game
out['parts']=[p for p in parts if 'group' not in p or (p['group'],p['gi']) in used]
json.dump(out,open(D+'/gnome_anim2.json','w'),separators=(',',':')); json.dump(dict(wrist_checked=checked,wrist_worst=wrist_worst,skin_err=skin_err,offplane=offplane),open(D+'/rig2_test.json','w'))
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=D+'/gnome_rig2.blend',copy=True)
print('WRIST TEST: %d hand-frames, worst gap %.4f units'%(checked,wrist_worst))
print('SKIN CHECK: game skinning vs Blender deformation, worst %.3f units; off-plane %.5f'%(skin_err,offplane))
print('baked',len(bnames),'bones',len(parts),'parts',cur[0],'frames',os.path.getsize(D+'/gnome_anim2.json'),'bytes')
