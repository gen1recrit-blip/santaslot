# Gnome Sweet Gnome - the gnome's rig, built the way the studio workflow says to rig a painted character:
#   Rigify (bundled with Blender) metarig -> generated rig with IK legs and a real spine,
#   every picture cut into a grid mesh by its alpha, weights from Blender's automatic (bone-heat) weighting,
#   short bone chains on the loose parts (hat, beard, moustache, coat hem) for baked secondary motion.
import bpy, os, json, math, addon_utils
import numpy as np
from mathutils import Vector, Matrix
addon_utils.enable('rigify', default_set=True)
D=os.path.expanduser('~/Documents/GnomeSweetGnome/blender'); PD=D+'/parts'; L=json.load(open(PD+'/layout.json')); S=0.01
sc=bpy.data.scenes.get('Gnome2') or bpy.data.scenes.new('Gnome2'); bpy.context.window.scene=sc
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for o in list(sc.collection.all_objects): bpy.data.objects.remove(o,do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
# ---- proportions (owner, 2026-12-02: "make him look taller and a little more skinny") ----
KL,KT,KS,KH=1.26,1.06,0.87,0.93; HIP=1500; NECK=1010      # longer legs, a slightly longer trunk, a slimmer body, a slightly smaller head
def wy(y):
    if y>=HIP: return 1855-(1855-y)*KL
    h2=1855-(1855-HIP)*KL
    return h2-(HIP-y)*KT if y>=NECK else h2-(HIP-NECK)*KT-(NECK-y)
def WB(x,y): return (747+(x-747)*KS,wy(y))                       # body pieces and bones
def WHD(x,y): return (747+(x-747)*KH,wy(NECK)+(y-NECK)*KH)       # head, hat, beard and face: riding the neck
unhead=lambda y:NECK+(y-wy(NECK))/KH                             # back to the drawing's own height, for the pins below
def P(x,y,layer=0,fm=WB): x,y=fm(x,y); return Vector(((x-747)*S,-layer*0.03,(1855-y)*S))
def B(x,y,yy=0.0,fm=WB): x,y=fm(x,y); return Vector(((x-747)*S,yy,(1855-y)*S))
MX=lambda p:(1494-p[0],p[1])
# ---------------- metarig, fitted to the design ----------------
bpy.ops.object.armature_basic_human_metarig_add(); M=bpy.context.view_layer.objects.active; M.location=(0,0,0)
bpy.ops.object.mode_set(mode='EDIT'); eb=M.data.edit_bones
for n in ('breast.L','breast.R'): eb.remove(eb[n])
def setb(n,h,t,yh=0.0,yt=0.0,fm=WB): b=eb[n]; b.head=B(*h,yh,fm); b.tail=B(*t,yt,fm)
sp=[(747,1500),(747,1390),(747,1275),(747,1150),(747,1010),(747,970),(747,930),(747,660)]
for i,n in enumerate(['spine','spine.001','spine.002','spine.003','spine.004','spine.005','spine.006']): setb(n,sp[i],sp[i+1],fm=WB if i<4 else WHD)
SH=(1012,1020); WR=(1176,1335); dv=Vector((WR[0]-SH[0],WR[1]-SH[1])); ln=dv.length; dv.normalize(); EL=(SH[0]+dv.x*ln/2+10.6,SH[1]+dv.y*ln/2-5.5); HT=(WR[0]+dv.x*80,WR[1]+dv.y*80)
limb={'shoulder':((800,1000),(1000,1012)),'upper_arm':(SH,EL),'forearm':(EL,WR),'hand':(WR,HT),'pelvis':((747,1500),(860,1420)),'thigh':((920,1500),(925,1655)),'shin':((925,1655),(925,1800))}
for n,(h,t) in limb.items(): setb(n+'.L',h,t); setb(n+'.R',MX(h),MX(t))
# knees bend toward the viewer, as a real knee does seen from the front: in the picture the leg just shortens, it never bows out sideways
for sd in ('.L','.R'): eb['thigh'+sd].tail.y=-0.35; eb['shin'+sd].head.y=-0.35
for sd,f in (('.L',lambda p:p),('.R',MX)):
    setb('foot'+sd,f((925,1800)),f((925,1846)),0.0,-0.6); setb('toe'+sd,f((925,1846)),f((925,1846)),-0.6,-1.0); setb('heel.02'+sd,f((893,1855)),f((957,1855)),0.3,0.3)
bpy.ops.object.mode_set(mode='OBJECT')
for n in ('upper_arm.L','upper_arm.R','thigh.L','thigh.R','spine','spine.004'):
    p=M.pose.bones[n].rigify_parameters
    for k,v in (('segments',1),('bbones',1)):
        try: setattr(p,k,v)
        except Exception as e: print('param',n,k,e)
bpy.ops.object.select_all(action='DESELECT'); M.select_set(True); bpy.context.view_layer.objects.active=M
bpy.ops.pose.rigify_generate()
R=M.data.rigify_target_rig or bpy.data.objects['rig']; R.name='GnomeRig2'; M.hide_viewport=True; M.hide_render=True
for b in R.data.bones: b.bbone_segments=1
for sd in ('.L','.R'): R.pose.bones['upper_arm_parent'+sd]['IK_FK']=1.0     # arms hang free (FK + physics); legs stay IK so his feet plant
# ---------------- extra bones: loose parts and the face ----------------
bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode='EDIT'); eb=R.data.edit_bones; HEAD='DEF-spine.006'
def nb(name,h,t,parent,connect=False,deform=True,fm=WHD):
    b=eb.new(name); b.head=B(*h,0.0,fm); b.tail=B(*t,0.0,fm); b.align_roll(Vector((0,-1,0))); b.parent=eb[parent]; b.use_connect=connect; b.use_deform=deform; return b
def chain(prefix,pts,parent):
    for i in range(len(pts)-1): nb('%s.%03d'%(prefix,i+1),pts[i],pts[i+1],parent if i==0 else '%s.%03d'%(prefix,i),i>0)
chain('J-hat',[(720,690),(705,530),(680,370),(630,215),(390,315)],HEAD)
chain('J-beard',[(747,800),(747,950),(747,1090),(747,1235)],HEAD)
nb('J-must.L',(747,832),(960,815),HEAD); nb('J-must.R',(747,832),(534,815),HEAD)
nb('J-hem.L',(870,1400),(1010,1560),'DEF-spine',fm=WB); nb('J-hem.R',MX((870,1400)),MX((1010,1560)),'DEF-spine',fm=WB)
FACE={'F-brow.L':(862,596),'F-brow.R':(631,596),'F-eye.L':(849.5,691),'F-eye.R':(645.5,691),'F-mouth':(747,880)}
for n,(x,y) in FACE.items(): nb(n,(x,y),(x,y-40),HEAD)
nb('F-pupil.L',(845,695),(845,655),'F-eye.L'); nb('F-pupil.R',(650,695),(650,655),'F-eye.R')
nb('F-shadow',(747,1855),(747,1815),'root',fm=WB)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in R.pose.bones: pb.rotation_mode='QUATERNION'
R['handL']=0; R['handR']=0; R['mouth']=0; R['eyes']=0
# ---------------- pictures -> grid meshes cut by alpha ----------------
MATS={}
def imat(name):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new('g2_'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    img=bpy.data.images.load(PD+'/'+name+'.png',check_existing=True); img.reload()
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.extension='CLIP'
    e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(t.outputs['Color'],e.inputs['Color']); nt.links.new(t.outputs['Alpha'],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs['Surface'])
    m.surface_render_method='BLENDED'; MATS[name]=m; return m
def cmat(name,col,alpha=1):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new('g2_'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*col,1); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=alpha; out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs['Surface']); m.surface_render_method='BLENDED'; m['col']=list(col); m['alpha']=alpha; MATS[name]=m; return m
ORDER=[]
def finish(o,layer,**props):
    sc.collection.objects.link(o)
    if o.data.polygons and o.data.polygons[0].normal.y>0: o.data.flip_normals()
    o['layer']=layer
    for k,v in props.items(): o[k]=v
    ORDER.append(o); return o
def grid(name,imgname,origin,ax,ay,ox,oy,layer,cell=26,fm=WB,**props):
    m=imat(imgname); img=m.node_tree.nodes[0].image if m.node_tree.nodes[0].type=='TEX_IMAGE' else [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'][0].image
    w,h=img.size; a=np.array(img.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1,:,3]; nx=max(1,math.ceil(w/cell)); ny=max(1,math.ceil(h/cell))
    occ=np.zeros((ny,nx),bool)
    for j in range(ny):
        for i in range(nx): occ[j,i]=a[int(j*h/ny):int((j+1)*h/ny)+1,int(i*w/nx):int((i+1)*w/nx)+1].max()>0.02
    o2=occ.copy(); o2[1:]|=occ[:-1]; o2[:-1]|=occ[1:]; o2[:,1:]|=occ[:,:-1]; o2[:,:-1]|=occ[:,1:]
    vid={}; verts=[]; uvs=[]; faces=[]
    def v(i,j):
        if (i,j) not in vid: px=i*w/nx; py=j*h/ny; vid[(i,j)]=len(verts); verts.append(P(origin[0]+ax[0]*(px-ox)+ay[0]*(py-oy),origin[1]+ax[1]*(px-ox)+ay[1]*(py-oy),layer,fm)); uvs.append((px/w,1-py/h))
        return vid[(i,j)]
    for j in range(ny):
        for i in range(nx):
            if o2[j,i]: faces.append((v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); uv=me.uv_layers.new(name='uv')
    for poly in me.polygons:
        for li in poly.loop_indices: uv.data[li].uv=uvs[me.loops[li].vertex_index]
    me.materials.append(m); return finish(bpy.data.objects.new(name,me),layer,img=imgname,**props)
def part(name,layer,img=None,**props): l=L[img or name]; return grid(name,img or name,(l['x'],l['y']),(1,0),(0,1),0,0,layer,**props)
def ell(name,c,rx,ry,mat,layer,bone,n=36,fm=WHD,kr=None,**props):
    kr=KH if kr is None else kr; rx*=kr; ry*=kr; og=P(c[0],c[1],layer,fm); c=fm(c[0],c[1]); vs=[og+Vector((math.cos(i/n*6.2832)*rx*S,0,math.sin(i/n*6.2832)*ry*S)) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],[tuple(range(n))]); me.materials.append(mat); o=finish(bpy.data.objects.new(name,me),layer,ell=[c[0],c[1],rx,ry],**props); rigid(o,bone); return o
def rigid(o,bone):
    g=o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))),1.0,'REPLACE'); o.parent=R; md=o.modifiers.new('arm','ARMATURE'); md.object=R; o['rigid']=bone
def auto(o,allowed):
    keep={b.name:b.use_deform for b in R.data.bones}
    for b in R.data.bones: b.use_deform=b.name in allowed
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); R.select_set(True); bpy.context.view_layer.objects.active=R
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in R.data.bones: b.use_deform=keep[b.name]
    gn={g.index:g.name for g in o.vertex_groups}; bad=0
    segs={n:(R.data.bones[n].head_local.copy(),R.data.bones[n].tail_local.copy()) for n in allowed}
    for v in o.data.vertices:
        ws=[(gn[g.group],g.weight) for g in v.groups if g.weight>1e-4 and gn[g.group] in allowed]
        if not ws:                                   # bone heat found nothing for this vertex: nearest bones by distance instead
            bad+=1; ds=[]
            for n,(h,t) in segs.items():
                d=t-h; u=max(0,min(1,(v.co-h).dot(d)/max(d.length_squared,1e-9))); q=h+d*u; ds.append((n,1.0/max(1e-4,((v.co.x-q.x)**2+(v.co.z-q.z)**2))**2))
            ws=sorted(ds,key=lambda x:-x[1])[:2]
        ws=sorted(ws,key=lambda x:-x[1])[:3]; tot=sum(w for _,w in ws)
        for g in o.vertex_groups: g.remove([v.index])
        for n,w in ws: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index],w/tot,'REPLACE')
    return bad
sm=lambda t:max(0.0,min(1.0,t))**2*(3-2*max(0.0,min(1.0,t)))
def pin(o,bone,wfun):
    # part of a loose piece that must not slide on what it sits on: the hat's brim and the top of the beard stay glued to the head
    if bone not in o.vertex_groups: o.vertex_groups.new(name=bone)
    gn={x.index:x.name for x in o.vertex_groups}
    for v in o.data.vertices:
        wh=wfun(1855-v.co.z/S)
        if wh<=0: continue
        ws=[(gn[x.group],x.weight*(1-wh)) for x in v.groups if gn[x.group]!=bone]+[(bone,wh)]
        ws=sorted([w for w in ws if w[1]>1e-4],key=lambda x:-x[1])[:3]; tot=sum(w for _,w in ws)
        for x in o.vertex_groups: x.remove([v.index])
        for n,w in ws: o.vertex_groups[n].add([v.index],w/tot,'REPLACE')
def elbow(o,up,fore,Sv,d,ln):
    # a real elbow: the upper arm and the forearm stay straight, and the sleeve only bends in a short stretch around the joint
    for x in o.vertex_groups: x.remove(list(range(len(o.data.vertices))))
    gu=o.vertex_groups.get(up) or o.vertex_groups.new(name=up); gf=o.vertex_groups.get(fore) or o.vertex_groups.new(name=fore)
    for v in o.data.vertices:
        t=((v.co.x/S+747-Sv.x)*d.x+(1855-v.co.z/S-Sv.y)*d.y)/ln; w=sm((t-0.43)/0.14)
        if w<0.999: gu.add([v.index],1-w,'REPLACE')
        if w>0.001: gf.add([v.index],w,'REPLACE')
D_=lambda *pre:[b.name for b in R.data.bones if any(b.name.startswith(p) for p in pre)]
rep={}
for nm,sd in (('legL','.R'),('legR','.L')):
    o=part(nm,0); rep[nm]=auto(o,D_('DEF-thigh'+sd,'DEF-shin'+sd,'DEF-foot'+sd,'DEF-toe'+sd))
    # the boot is one solid piece planted on the foot; the trouser leg stretches between the hip and the top of the boot
    for g in o.vertex_groups: g.remove(list(range(len(o.data.vertices))))
    gt=o.vertex_groups.get('DEF-thigh'+sd) or o.vertex_groups.new(name='DEF-thigh'+sd); gf=o.vertex_groups.get('DEF-foot'+sd) or o.vertex_groups.new(name='DEF-foot'+sd)
    yh=wy(1500); yb=wy(1640)
    for v in o.data.vertices:
        w=sm(((1855-v.co.z/S)-yh)/(yb-yh))
        if w<0.999: gt.add([v.index],1-w,'REPLACE')
        if w>0.001: gf.add([v.index],w,'REPLACE')
o=part('torso',2); rep['torso']=auto(o,['DEF-spine','DEF-spine.001','DEF-spine.002','DEF-spine.003','J-hem.L','J-hem.R'])
# the coat's round shoulders ride the chest exactly, so the arm's top always sits inside its shoulder
gsh=o.vertex_groups.get('DEF-spine.003') or o.vertex_groups.new(name='DEF-spine.003')
for v in o.data.vertices:
    x=v.co.x/S+747; y=1855-v.co.z/S; j1=WB(482,1020); j2=WB(1012,1020)
    if min(math.hypot(x-j1[0],y-j1[1]),math.hypot(x-j2[0],y-j2[1]))<125:
        for g in o.vertex_groups: g.remove([v.index])
        gsh.add([v.index],1.0,'REPLACE')
SLW,SLH=L['sleeve']['w'],L['sleeve']['h']; CAP=70.0; HANDS=['relax','wave','thumb','fist','point','open','hold']
for s,sd,Sx,Wx in (('L','.R',482,318),('R','.L',1012,1176)):
    Sv=Vector((Sx,1020)); Wv=Vector((Wx,1335)); d=Wv-Sv; ln2=d.length; d.normalize(); pr=Vector((-d.y,d.x)); k=ln2/(SLW-CAP)
    for hi,nm in enumerate(HANDS):
        l=L['hd_'+nm]; ax=pr if s=='L' else -pr; o=grid('hand_'+nm+s,'hd_'+nm,(Wv.x,Wv.y),(ax.x,ax.y),(-d.x,-d.y),l['px'],l['py'],3.7,cell=400,group='hand'+s,gi=hi,pivot=list(WB(Wv.x,Wv.y))); rigid(o,'DEF-hand'+sd)
    ay=(-pr if s=='L' else pr)*k*0.95; o=grid('sleeve'+s,'sleeve',(Sv.x,Sv.y),(d.x*k,d.y*k),(ay.x,ay.y),CAP,SLH/2,4,cell=22,wrist=list(WB(Wv.x,Wv.y))); rep['sleeve'+s]=auto(o,D_('DEF-upper_arm'+sd,'DEF-forearm'+sd)); S2=Vector(WB(Sv.x,Sv.y)); d2=Vector(WB(Wv.x,Wv.y))-S2; l2=d2.length; d2.normalize(); elbow(o,'DEF-upper_arm'+sd,'DEF-forearm'+sd,S2,d2,l2)
o=part('head',6,cell=400,fm=WHD); rigid(o,HEAD)
o=part('beard',7,fm=WHD); rep['beard']=auto(o,['J-beard.001','J-beard.002','J-beard.003']); pin(o,HEAD,lambda y:sm((905-unhead(y))/110))
INK=cmat('ink',(0.01,0.01,0.01)); WH=cmat('white',(1,1,1)); LIP=cmat('lip',(0.98,0.49,0.33)); RED=cmat('mouthred',(0.25,0.02,0.03)); PINK=cmat('tongue',(0.9,0.25,0.3)); SHD=cmat('shadow',(0,0,0),0.32)
ell('shadow',(747,1850),300,40,SHD,-2,'F-shadow',fm=WB,kr=1)
ell('mouth_smile',(747,872),52,34,INK,8.0,'F-mouth',group='mouth',gi=0); ell('mouth_smile_in',(747,868),46,30,LIP,8.2,'F-mouth',group='mouth',gi=0)
ell('mouth_open',(747,884),50,40,INK,8.4,'F-mouth',group='mouth',gi=1); ell('mouth_open_in',(747,884),44,34,RED,8.5,'F-mouth',group='mouth',gi=1); ell('mouth_open_tongue',(747,902),26,14,PINK,8.6,'F-mouth',group='mouth',gi=1)
ell('mouth_o',(747,884),24,28,INK,8.7,'F-mouth',group='mouth',gi=2); ell('mouth_o_in',(747,884),18,22,RED,8.8,'F-mouth',group='mouth',gi=2)
ell('mouth_frown',(747,880),40,7,INK,8.9,'F-mouth',group='mouth',gi=3)
o=part('mustache',10,fm=WHD); rep['mustache']=auto(o,['J-must.L','J-must.R'])
for s,sd,cx,px in (('L','.R',645.5,650),('R','.L',849.5,845)):
    ell('eyeRing'+s,(cx,691),50,52,INK,11.0,'F-eye'+sd,group='eyes',gi=0); ell('eyeWhite'+s,(cx,691),44,46,WH,11.2,'F-eye'+sd,group='eyes',gi=0); ell('pupil'+s,(px,695),21,25,INK,11.4,'F-pupil'+sd,group='eyes',gi=0); ell('glint'+s,(px+7,686),7,7,WH,11.6,'F-pupil'+sd,group='eyes',gi=0)
    # eyes that are shut are drawn shut, never squashed: a happy arch for laughing, a soft line for a blink or a yawn
    for gi,nm,dy in ((1,'eye_happy',4),(2,'eye_closed',10)):
        im=imat(nm).node_tree.nodes; w,h=[n for n in im if n.type=='TEX_IMAGE'][0].image.size
        o=grid(nm+s,nm,(cx,691+dy),(1,0),(0,1),w/2,h/2,11.8,cell=400,fm=WHD,group='eyes',gi=gi); rigid(o,'F-eye'+sd)
o=part('nose',13,cell=400,fm=WHD); rigid(o,HEAD)
o=part('hat',14,fm=WHD); rep['hat']=auto(o,['J-hat.001','J-hat.002','J-hat.003','J-hat.004']); pin(o,HEAD,lambda y:sm((unhead(y)-455)/95))
o=part('browL',15,cell=400,fm=WHD); rigid(o,'F-brow.R'); o=part('browR',15,cell=400,fm=WHD); rigid(o,'F-brow.L')
R['order']=[o.name for o in sorted(ORDER,key=lambda o:o['layer'])]
# ---------------- camera, render settings ----------------
cd=bpy.data.cameras.new('GCam2'); cd.type='ORTHO'; cd.ortho_scale=23.0; C=bpy.data.objects.new('GCam2',cd); C.location=(0,-40,9.5); C.rotation_euler=(math.radians(90),0,0); sc.collection.objects.link(C); sc.camera=C
r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x=720; r.resolution_y=920; r.resolution_percentage=100; r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.fps=30
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
R.show_in_front=False; R.hide_render=True
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.update()
defs=sorted(b.name for b in R.data.bones if b.use_deform)
print('deform bones',len(defs),defs)
print('controls',[n for n in ('root','torso','hips','chest','neck','head','foot_ik.L','foot_ik.R','thigh_ik.L','upper_arm_fk.L','forearm_fk.L','hand_fk.L','toe_ik.L','foot_heel_ik.L','foot_spin_ik.L') if n in R.pose.bones])
print('vertices bone-heat could not weight (distance weights used):',rep)
print('verts',{o.name:len(o.data.vertices) for o in ORDER if 'ell' not in o and len(o.data.vertices)>4})
bpy.ops.wm.save_as_mainfile(filepath=D+'/gnome_rig2.blend',copy=True)
