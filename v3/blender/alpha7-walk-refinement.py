import bpy, math
from mathutils import Vector
from math import sin,cos,pi
def get(s,n):return next(o for o in s.objects if o.name.split('.')[0]==n)
def isolate(o):
    if o.data and o.data.users>1:o.data=o.data.copy()
    for d in [o,o.data,getattr(o.data,'shape_keys',None)]:
        if d and d.animation_data and d.animation_data.action and d.animation_data.action.users>1:
            a=d.animation_data.action;slot=d.animation_data.action_slot;d.animation_data.action=a.copy()
            if slot:
                q=next((q for q in d.animation_data.action.slots if q.identifier==slot.identifier),None)
                if q:d.animation_data.action_slot=q
def ik(a,b,l,bend):
    d=b-a;dist=d.length;assert dist<=2*l+1e-6
    return (a+b)*.5+Vector((-d.y,d.x)).normalized()*math.sqrt(max(0,l*l-dist*dist/4))*bend
def ribbon(a,k,b,y,w0,w1):
    p=a.lerp(k,.70);q=k.lerp(b,.30)
    pts=[a.lerp(p,j/8) for j in range(9)]+[(1-t)**2*p+2*t*(1-t)*k+t*t*q for t in [j/8 for j in range(1,9)]]+[q.lerp(b,j/8) for j in range(1,9)]
    L=[];R=[]
    for j,p in enumerate(pts):
        d=pts[min(24,j+1)]-pts[max(0,j-1)]
        if d.length<1e-8:d=Vector((0,1))
        n=Vector((-d.y,d.x)).normalized();w=w0+(w1-w0)*j/24
        L.append((p.x+n.x*w,y,p.y+n.y*w));R.append((p.x-n.x*w,y,p.y-n.y*w))
    return L+R[::-1]
def shoe(b,y,ang):
    pts=[(-.046,-.007),(-.043,.026),(.022,.025),(.078,.002),(.139,-.012),(.15,-.033),(.128,-.069),(-.035,-.069),(-.058,-.047)]
    return [(b.x+x*cos(ang)-z*sin(ang),y,b.y+x*sin(ang)+z*cos(ang)) for x,z in pts]
def apply(s,data):
    root=get(s,'LUKA12_Luka_Root');torso=get(s,'LUKA12_Luka_Torso');head=get(s,'LUKA12_Luka_Head')
    for o in [torso,head]:isolate(o)
    parts={}
    for i in range(2):
        for n in ['Arm','Hand','Leg','Foot']:
            o=get(s,'LUKA14_Luka_'+n+str(i));isolate(o);parts[n+str(i)]=o
    rows=[];maxerr=0
    for p in data['cast'][0]:
        if not p['walk']:continue
        f=p['frame'];u=p['u'];d=p['x']-(-2.4 if p['sh']==1 else .3)
        phase=d/.86*2*pi;amp=min(1,max(0,u*8),max(0,(1-u)*8))
        # Lower swing lift, and nearly extend the supporting leg. No change to world foot X or contact Z.
        ends=[Vector((l['b']['x'],.069+(l['b']['z']-.069)*.50)) for l in p['legs']]
        reach=[b.y+math.sqrt(max(0,1.177**2-(b.x-(2*i-1)*.16)**2)) for i,b in enumerate(ends)]
        hip=min(1.244+.007*cos(2*phase)*amp,*reach)
        lean=.065*amp+.018*sin(phase)*amp
        torso.location.z=1.15+hip-1.14;torso.rotation_euler.y=lean
        head.rotation_euler.y=-lean*.72+.023*sin(phase-.5)*amp
        torso.keyframe_insert(data_path='location',frame=f);torso.keyframe_insert(data_path='rotation_euler',frame=f);head.keyframe_insert(data_path='rotation_euler',frame=f)
        for i,side in enumerate([-1,1]):
            a=Vector((side*.16,hip));b=ends[i];k=ik(a,b,.59,1)
            maxerr=max(maxerr,abs((k-a).length-.59),abs((b-k).length-.59))
            # Retain the experimental depth lanes from Alpha 5.
            yy=side*(.07-.18)
            vals={'Leg'+str(i):ribbon(a,k,b,yy,.036,.028),'Foot'+str(i):shoe(b,yy-.004,p['legs'][i]['foot']['angle']*.5)}
            # Both wrists now swing in the same world direction with opposite phase, rather than mirror-opening both arms.
            a=Vector((side*.36,.88))
            if p['mode']=='carry' and i==1:
                b=Vector((p['arms'][i]['b']['x'],p['arms'][i]['b']['z']))
                k=Vector((p['arms'][i]['k']['x'],p['arms'][i]['k']['z']))
            else:
                sw=.145*sin(phase+i*pi-.22)*amp
                b=Vector((side*.55+sw,.105+.05*abs(sw)))
                # Small bend, using equal-length links for clean cartoon silhouette.
                if (b-a).length>.812:b=a+(b-a).normalized()*.812
                k=ik(a,b,.41,side)
            ay=-.31 if i==0 else -.21
            vals.update({'Arm'+str(i):ribbon(a,k,b,ay,.036,.028),'Hand'+str(i):[(b.x+.05*cos(j*pi/12),ay-.006,b.y+.048*sin(j*pi/12)) for j in range(24)]})
            for n,vs in vals.items():
                block=parts[n].data.shape_keys.key_blocks['F%04d'%f]
                assert len(block.data)==len(vs)
                for v,co in zip(block.data,vs):v.co=co
        rows.append(f)
    # Reattach held prop in carry sequence to the evaluated hand after pose changes.
    token=get(s,'LUKA12_MinuteToken');isolate(token);hand=parts['Hand1']
    for f in [f for f in data['frames'] if 2521<=f<=2880]:
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=hand.evaluated_get(dg);m=e.to_mesh()
        try:p=sum((e.matrix_world@v.co for v in m.vertices),Vector((0,0,0)))/len(m.vertices)
        finally:e.to_mesh_clear()
        token.location=p+Vector((.02,-.11,.085));token.keyframe_insert(data_path='location',frame=f)
    return {'walking_pose_samples':len(rows),'max_leg_link_error':maxerr,'foot_lift_scale':.5,'arm_swing_amplitude':.145}
