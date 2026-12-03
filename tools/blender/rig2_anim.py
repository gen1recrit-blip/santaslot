# Gnome Sweet Gnome - every gnome move, authored in Blender on the Rigify rig (rig2_build.py), then baked for the game.
#   keyed:   torso / hips / chest / head / IK feet / face, with anticipation, overshoot and settle
#   physics: hat, beard, moustache, coat hem and both arms swing on damped springs driven by the body, baked to keys
#   bake:    one small affine per deform bone per frame -> assets/gnome/gnome_anim.json (the game skins the same meshes live)
import bpy, os, math, json
from mathutils import Vector, Quaternion, Matrix
sc=bpy.data.scenes['Gnome2']; bpy.context.window.scene=sc; R=bpy.data.objects['GnomeRig2']; PB=R.pose.bones; S=0.01; FPS=30
D=os.path.expanduser('~/Documents/GnomeSweetGnome/blender')
if R.animation_data: R.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for pb in PB: pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
MESHES=[o for o in sc.collection.all_objects if o.type=='MESH' and 'layer' in o]
# a hand shape or mouth shape shows when the rig's switch says so (works in Blender's own viewport and renders too)
for o in MESHES:
    o.animation_data_clear()
    if 'group' in o:
        for fc in o.driver_add('scale'):
            dr=fc.driver; dr.type='SCRIPTED'; v=dr.variables.new(); v.name='v'; v.type='SINGLE_PROP'; v.targets[0].id=R; v.targets[0].data_path='["%s"]'%o['group']; dr.expression='abs(v-%d)<0.5'%o['gi']
NL={}
def nloc(n):
    if n not in NL: NL[n]=(R.data.bones[n].matrix_local.to_3x3().inverted() @ Vector((0,1,0))).normalized()
    return NL[n]
def rot(n,a,f): PB[n].rotation_quaternion=Quaternion(nloc(n),-a); PB[n].keyframe_insert('rotation_quaternion',frame=f)
def move(n,dx,dz,f): PB[n].location=R.data.bones[n].matrix_local.to_3x3().inverted() @ Vector((dx*S,0,dz*S)); PB[n].keyframe_insert('location',frame=f)
def scl(n,sx,sy,f): PB[n].scale=(sx,sy,1 if n.startswith('F-') else sx); PB[n].keyframe_insert('scale',frame=f)
def prop(k,v,f): R[k]=int(v); R.keyframe_insert('["%s"]'%k,frame=f); SWNOW.append((k,f,int(v)))
SWNOW=[]
REST=dict(tx=0,tz=0,tr=0,hip=0,chest=0,neck=0,head=0,hs=0,flx=0,flz=0,flr=0,frx=0,frz=0,frr=0,aL=0,aR=0,faL=0,faR=0,brow=0,browSad=0,eyeSz=1,eyeS=1,px=0,py=0,mouth=0,mS=1,handL=0,handR=0,sh=1,eyes=0)
DISC=('mouth','handL','handR','eyes')
ARM_OUT=-0.06; ARM_BEND=0.14   # his arms rest at his sides (not held out as if to hug), with a slight bend at the elbow (owner, 2026-12-02); st=dict(REST)
def apply(ch,f):
    v=st[ch]
    if ch in ('tx','tz'): move('torso',st['tx'],st['tz'],f)
    elif ch=='tr': rot('torso',v,f)
    elif ch in ('hip','chest','neck','head'): rot({'hip':'hips'}.get(ch,ch),v,f)
    elif ch=='hs': scl('head',1-0.5*v,1+v,f)
    elif ch in ('flx','flz'): move('foot_ik.R',st['flx'],st['flz'],f)
    elif ch in ('frx','frz'): move('foot_ik.L',st['frx'],st['frz'],f)
    elif ch=='flr': rot('foot_ik.R',v,f)
    elif ch=='frr': rot('foot_ik.L',v,f)
    elif ch=='aL': rot('upper_arm_fk.R',-(v+ARM_OUT),f)
    elif ch=='aR': rot('upper_arm_fk.L',v+ARM_OUT,f)
    elif ch=='faL': rot('forearm_fk.R',-(v-ARM_BEND),f)
    elif ch=='faR': rot('forearm_fk.L',v-ARM_BEND,f)
    elif ch=='brow': move('F-brow.L',0,v,f); move('F-brow.R',0,v,f)
    elif ch=='browSad': rot('F-brow.R',v,f); rot('F-brow.L',-v,f)
    elif ch in ('eyeSz','eyeS'): scl('F-eye.L',st['eyeS'],st['eyeS']*st['eyeSz'],f); scl('F-eye.R',st['eyeS'],st['eyeS']*st['eyeSz'],f)
    elif ch in ('px','py'): move('F-pupil.L',st['px'],st['py'],f); move('F-pupil.R',st['px'],st['py'],f)
    elif ch=='mouth': prop('mouth',v,f)
    elif ch=='mS': scl('F-mouth',1,v,f)
    elif ch in ('handL','handR','eyes'): prop(ch,v,f)
    elif ch=='sh': scl('F-shadow',v,v,f)
ed=bpy.context.preferences.edit
def keyset(chs,f):
    for ch in chs:
        ed.keyframe_new_interpolation_type='CONSTANT' if ch in DISC else 'BEZIER'; apply(ch,f)
    ed.keyframe_new_interpolation_type='BEZIER'
CLIPS={}; cur=[1]; SWK={}
def clip(name,dur,keys,loop=False,tail=0.5):
    global st
    f0=cur[0]; n=round((dur+(0 if loop else tail))*FPS); st=dict(REST); keyset(list(REST),f0)
    for t,d in sorted(keys,key=lambda k:k[0]): st.update(d); keyset(list(d),f0+round(t*FPS))
    st=dict(REST); keyset(list(REST),f0+round(dur*FPS))
    if not loop: keyset(list(REST),f0+n)
    CLIPS[name]=dict(start=f0,end=f0+n,loop=loop); cur[0]=f0+n+3
    SWK[name]={}
    for k,f,v in SWNOW: SWK[name].setdefault(k,[]).append((f-f0,v))
    SWNOW.clear()
# ---- faces ----
happy=dict(brow=9,mouth=1); excited=dict(brow=17,eyeS=1.08,mouth=1,mS=1.15); surprised=dict(brow=22,eyeS=1.15,mouth=2,mS=1.1)
hopeful=dict(brow=14,browSad=.2,py=6,mouth=2,mS=.7); sad=dict(brow=2,browSad=.26,py=-7,mouth=3); neutral=dict(brow=0,browSad=0,eyeSz=1,eyeS=1,px=0,py=0,mouth=0,mS=1,eyes=0)
def blink(t): return [(t,dict(eyes=2)),(t+.12,dict(eyes=0))]
def osc(ch,t0,t1,n,lo,hi): return [(t0+(t1-t0)*i/(2*n),{ch:(hi if i%2 else lo)}) for i in range(2*n+1)]
def jump(t,h,crouch=24,air=.36,spread=0):
    # anticipation crouch -> push off -> apex -> land with squash -> overshoot up -> settle
    return [(t,dict(tz=0)),(t+.13,dict(tz=-crouch,hs=-.05,aL=.05,aR=.05)),(t+.22,dict(tz=h*.55,flz=h*.25,frz=h*.25,hs=.07,sh=.9)),
            (t+.22+air/2,dict(tz=h+10,flz=h,frz=h,hs=.02,aL=.12,aR=.12,flx=-spread,frx=spread,sh=max(.55,1-h/260))),
            (t+.22+air,dict(tz=6,flz=0,frz=0,hs=0,aL=.06,aR=.06,sh=1)),(t+.29+air,dict(tz=-crouch*.9,hs=-.08,aL=0,aR=0)),
            (t+.42+air,dict(tz=5,hs=.03)),(t+.54+air,dict(tz=0,hs=0,flx=0,frx=0))]
# ---- the moves ----
clip('idle',4.0,[(1.0,dict(tz=-6,chest=.010,head=-.012,tx=4)),(2.0,dict(tz=3,chest=-.008,head=.014,tx=-3,hs=.012)),(3.0,dict(tz=-4,chest=.006,head=-.006,tx=2,hs=0)),(1.5,dict(px=0)),(1.8,dict(px=-6)),(2.5,dict(px=-6)),(2.9,dict(px=0))]+blink(3.3),loop=True)
clip('watchSpin',1.1,[(.08,dict(head=-.03,tx=3)),(.3,dict(head=.11,chest=.05,tx=-12,tz=-4,px=-10,brow=9)),(.42,dict(head=.085,chest=.04)),(.78,dict(head=.09,chest=.04,tx=-12,tz=-4,px=-10,brow=9)),(1.0,dict(head=-.01,chest=0,tx=1,tz=0,px=0,brow=0))])
clip('nod',1.7,[(.1,dict(tz=-13,hs=-.04)),(.26,dict(tz=9,hs=.05,head=-.05,**happy)),(.42,dict(tz=-9,hs=-.04,head=.04)),(.58,dict(tz=6,hs=.03,head=-.03)),(.74,dict(tz=-5,hs=-.02,head=.02)),(.9,dict(tz=2,hs=0,head=0)),(1.25,dict(tz=0,**happy)),(1.5,dict(**neutral))])
clip('hop',1.6,[(.02,dict(**happy))]+jump(.05,62)+[(1.2,dict(**happy)),(1.45,dict(**neutral))])
wg=[]
for i in range(6):
    s=1 if i%2==0 else -1; t=.18+i*.2; wg+=[(t,dict(hip=.075*s,chest=-.06*s,tx=11*s,head=.04*s,tz=-7)),(t+.1,dict(tz=1))]
clip('wiggle',1.8,[(.08,dict(tz=-8,**happy))]+wg+[(1.42,dict(hip=0,chest=0,tx=0,head=0,tz=0)),(1.6,dict(**neutral))])
clip('celebrate',3.3,[(.02,dict(**excited))]+jump(.05,62,spread=6)+[(.98,dict(tr=.04))]+jump(1.0,95,26,.42,spread=10)+[(2.0,dict(tr=-.04))]+jump(2.02,122,30,.46,spread=14)+[(3.0,dict(tr=0,**excited)),(3.25,dict(**neutral))])
clip('laugh',3.0,[(.2,dict(head=-.08,chest=-.02,brow=12,eyes=1,mouth=1,mS=1.2,tz=-4))]+osc('tz',.25,2.45,8,-9,3)+osc('hs',.25,2.45,8,-.03,.03)+osc('mS',.25,2.45,8,1.3,.95)+osc('chest',.25,2.45,4,-.035,.0)+[(2.5,dict(head=-.08,brow=12,eyes=1,mouth=1,tz=-2)),(2.8,dict(head=0,chest=0,tz=0,hs=0,**neutral))])
dn=[]
for i in range(4):
    s=1 if i%2==0 else -1; t=.2+i*.76; lift=('flz','flx') if s>0 else ('frz','frx')
    dn+=[(t,dict(tx=30*s,hip=-.07*s,chest=.055*s,head=-.05*s,tz=-9,**{lift[0]:30,lift[1]:14*s})),(t+.2,dict(tz=6)),(t+.38,dict(tz=-12,hs=-.03,**{lift[0]:0,lift[1]:0})),(t+.5,dict(tz=2,hs=.02)),(t+.62,dict(tz=-3,hs=0))]
clip('dance',3.5,[(.08,dict(tz=-8,**happy))]+dn+[(3.25,dict(tx=0,hip=0,chest=0,head=0,tz=0,flz=0,frz=0,flx=0,frx=0)),(3.4,dict(**neutral))])
clip('lean',2.6,[(.1,dict(tz=-8,tr=-.015)),(.36,dict(tz=13,tr=.075,head=.065,chest=.03,tx=-10,px=-11,hs=.03,**hopeful)),(.5,dict(tz=10,tr=.062))]+osc('tx',.55,2.1,10,-11.5,-8.5)+osc('tz',.55,2.1,5,9,12)+[(2.12,dict(tz=10,tr=.066,head=.07,chest=.03,px=-11,**hopeful)),(2.32,dict(tz=-5,tr=-.01,head=-.01,chest=0,tx=2,hs=-.02)),(2.5,dict(tz=0,tr=0,head=0,tx=0,hs=0,**neutral))])
clip('slump',2.1,[(.08,dict(tz=5,hs=.02)),(.42,dict(tz=-26,hs=-.06,head=.085,chest=.03,tx=-4,**sad)),(.6,dict(tz=-22,hs=-.04)),(1.0,dict(tz=-18,hs=-.02,chest=.015)),(1.5,dict(tz=-25,hs=-.05,head=.09,chest=.03,**sad)),(1.85,dict(tz=3,hs=.02,head=-.01,chest=0,tx=0)),(2.0,dict(tz=0,hs=0,head=0,**neutral))])
clip('sigh',2.0,[(.5,dict(tz=11,hs=.045,chest=-.02,head=-.03,brow=8,browSad=.2,mouth=2,mS=.8)),(.62,dict(tz=12)),(1.0,dict(tz=-17,hs=-.05,chest=.03,head=.07,py=-7,brow=1,browSad=.26,mouth=3)),(1.15,dict(tz=-13,hs=-.03)),(1.5,dict(tz=-15,head=.07,py=-7,browSad=.26,mouth=3)),(1.8,dict(tz=2,hs=.01,chest=0,head=-.01)),(1.95,dict(tz=0,hs=0,head=0,**neutral))])
clip('shake',1.9,[(.15,dict(tz=-6,brow=1,browSad=.24,mouth=3))]+osc('head',.2,1.25,3,.095,-.095)+osc('px',.2,1.25,3,7,-7)+osc('chest',.2,1.25,3,-.02,.02)+[(1.3,dict(head=0,px=0,chest=0,tz=-8,py=-6,browSad=.24,mouth=3)),(1.65,dict(tz=1,py=0)),(1.8,dict(tz=0,**neutral))])
clip('lookAround',2.9,[(.1,dict(head=-.02)),(.36,dict(px=-11,head=.085,chest=.03,tx=-8,brow=6)),(.48,dict(head=.07)),(1.0,dict(px=-11,head=.072,chest=.03,tx=-8,brow=6)),(1.34,dict(px=11,head=-.085,chest=-.03,tx=8,brow=10)),(1.46,dict(head=-.07)),(2.1,dict(px=11,head=-.072,chest=-.03,tx=8,brow=10)),(2.5,dict(px=0,head=.01,chest=0,tx=0,brow=0)),(2.7,dict(head=0))]+blink(1.14))
tp=[]
for i in range(5): t=.45+i*.3; tp+=[(t,dict(frz=0,frr=0)),(t+.13,dict(frz=17,frr=.1)),(t+.22,dict(frz=0,frr=0))]
clip('footTap',2.5,[(.3,dict(tx=-11,hip=.04,chest=-.03,head=-.06,brow=-3,py=5,px=-5))]+tp+[(2.0,dict(tx=-11,hip=.04,chest=-.03,head=-.06,brow=-3,py=5,px=-5)),(2.3,dict(tx=1,hip=0,chest=0,head=.01,brow=0,py=0,px=0)),(2.45,dict(tx=0,head=0))])
clip('yawn',3.1,[(.2,dict(tz=-5)),(.9,dict(tz=13,hs=.06,head=-.075,chest=-.03,brow=13,eyes=2,mouth=2,mS=1.0)),(1.5,dict(tz=15,hs=.07,mS=1.75)),(2.0,dict(tz=10,hs=.04,head=-.07,brow=12,eyes=2,mouth=2,mS=1.4)),(2.4,dict(tz=-9,hs=-.04,head=.02,chest=.01,brow=0,eyes=0,mouth=0,mS=1)),(2.75,dict(tz=1,hs=0,head=0,chest=0)),(3.0,dict(tz=0))])
rk=[]
for i in range(4): s=1 if i%2==0 else -1; t=.2+i*.55; rk+=[(t,dict(tr=.05*s,tx=-15*s,head=-.03*s,**({'frz':9} if s>0 else {'flz':9}))),(t+.4,dict(frz=0,flz=0))]
clip('rock',2.7,[(.05,dict(**happy))]+rk+[(2.4,dict(tr=0,tx=0,head=0,frz=0,flz=0)),(2.6,dict(**neutral))])
clip('bow',2.1,[(.1,dict(tz=6,hs=.02)),(.45,dict(tz=-30,hs=-.05,head=.13,chest=.05,eyes=1,brow=6,mouth=1,mS=.8)),(.58,dict(tz=-26)),(1.1,dict(tz=-28,head=.12,chest=.05,eyes=1,mouth=1)),(1.42,dict(tz=8,hs=.04,head=-.02,chest=0,eyes=0,brow=8)),(1.6,dict(tz=-3,hs=-.01,head=0)),(1.8,dict(tz=0,hs=0,**happy)),(2.0,dict(**neutral))])
for nm,ex in (('happy',happy),('excited',excited),('surprised',surprised),('hopeful',hopeful),('disappointed',sad)): clip('face_'+nm,1.5,[(.2,dict(ex)),(1.15,dict(ex)),(1.4,dict(neutral))],tail=.1)
sc.frame_start=1; sc.frame_end=cur[0]; sc['clips']=json.dumps(CLIPS); sc['swkeys']=json.dumps(SWK)
# a switch (which hand, mouth or eye shape shows) must jump, never glide through the shapes in between
try:
    act=R.animation_data.action; slot=R.animation_data.action_slot; nfix=0
    for layer in act.layers:
        for strip in layer.strips:
            for fc in strip.channelbag(slot).fcurves:
                if fc.data_path.startswith('["'):
                    for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
                    fc.update(); nfix+=1
    print('switch curves set to step:',nfix)
except Exception as e: print('could not set the switch curves to step in Blender (the bake still steps):',e)

# ---- physics: damped springs on the loose chains, driven by the keyed body, baked to keys on every frame ----
CHAINS=[(['J-hat.001','J-hat.002','J-hat.003','J-hat.004'],[620,260,120,70],.38,[.05,.22,.42,.5]),(['J-beard.001','J-beard.002','J-beard.003'],[420,200,110],.4,.4),
        (['J-must.L'],[260],.35,.3),(['J-must.R'],[260],.35,.3),(['J-hem.L'],[170],.4,.45),(['J-hem.R'],[170],.4,.45),
        # arms swing from the shoulder and stay nearly straight. (owner, 2026-12-03: "make his hands less floppy") the wrist is
        # rigid now - the hand wagged to its 3-degree stop on nearly every move - the elbow gives half what it did, and the
        # shoulder swing is smaller, stiffer and settles sooner (was [62,190,300], .5, [.22,.08,.05])
        (['upper_arm_fk.L','forearm_fk.L','hand_fk.L'],[110,260,300],.7,[.13,.035,0]),(['upper_arm_fk.R','forearm_fk.R','hand_fk.R'],[110,260,300],.7,[.13,.035,0])]
SUB=6; wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
phys_max=0.0; BASE={}
for cn,c in CLIPS.items():
    if cn=='hands_check': continue
    F=list(range(c['start'],c['end']+1)); base=[]
    for f in F:
        sc.frame_set(f); row=[]
        for bones,_,_,_ in CHAINS:
            row.append([(PB[b].head.x,PB[b].head.z,PB[b].tail.x,PB[b].tail.z,PB[b].rotation_quaternion.copy()) for b in bones])
        base.append(row)
    BASE[cn]=(F,base)
# (every clip's keyed pose is read first, before any swing is written: a swing key must never leak into the next clip's base)
for cn,(F,base) in BASE.items():
    c=CLIPS[cn]
    for ci,(bones,ks,zeta,lim) in enumerate(CHAINS):
        n=len(bones); geo=lambda fi:[(math.atan2(b[3]-b[1],b[2]-b[0]),math.hypot(b[3]-b[1],b[2]-b[0])) for b in base[fi][ci]]
        p=[Vector((b[2],b[3])) for b in base[0][ci]]; v=[Vector((0,0)) for _ in range(n)]; out=[[0.0]*n for _ in F]
        for pas in range(3 if c['loop'] else 1):
            for fi in range(len(F)):
                if fi==0 and pas==0: continue
                pf=fi-1 if fi>0 else len(F)-1; g0=geo(pf); g1=geo(fi); h0=Vector(base[pf][ci][0][:2]); h1=Vector(base[fi][ci][0][:2])
                if fi==0: h0=h1; g0=g1     # the loop point: the body is in the same pose, only the swing carries over
                for s_ in range(SUB):
                    u=(s_+1)/SUB; H=h0.lerp(h1,u); pd=0.0; dt=1.0/FPS/SUB
                    for i in range(n):
                        a=g0[i][0]+wrap(g1[i][0]-g0[i][0])*u; Ln=g0[i][1]+(g1[i][1]-g0[i][1])*u; k=ks[i]; cdamp=2*zeta*math.sqrt(k)
                        tgt=H+Vector((math.cos(a+pd),math.sin(a+pd)))*Ln
                        v[i]+=(k*(tgt-p[i])-cdamp*v[i])*dt; p[i]+=v[i]*dt
                        dvec=p[i]-H; dl=wrap(math.atan2(dvec.y,dvec.x)-a); lm=lim[i] if isinstance(lim,(list,tuple)) else lim; dl=max(pd-lm,min(pd+lm,dl))
                        p[i]=H+Vector((math.cos(a+dl),math.sin(a+dl)))*Ln; pd=dl; H=p[i]
                        if s_==SUB-1: out[fi][i]=dl
        for fi,f in enumerate(F):
            prev=0.0
            for i,b in enumerate(bones):
                add=out[fi][i]-prev; prev=out[fi][i]; phys_max=max(phys_max,abs(add))
                PB[b].rotation_quaternion=base[fi][ci][i][4] @ Quaternion(nloc(b),-add); PB[b].keyframe_insert('rotation_quaternion',frame=f)
print('physics baked; biggest swing %.2f rad'%phys_max)

bpy.ops.wm.save_as_mainfile(filepath=D+'/gnome_rig2.blend',copy=True)
print('animated',len(CLIPS),'clips',cur[0],'frames')
