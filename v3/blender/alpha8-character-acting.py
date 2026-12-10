import bpy, math
from mathutils import Vector, Matrix
from math import pi,sin,cos
def get(s,n):return next(o for o in s.objects if o.name.split('.')[0]==n)
def isolate(o):
    if o.data and o.data.users>1:o.data=o.data.copy()
    for d in [o,o.data,getattr(o.data,'shape_keys',None)]:
        if d and d.animation_data and d.animation_data.action and d.animation_data.action.users>1:
            a=d.animation_data.action;slot=d.animation_data.action_slot;d.animation_data.action=a.copy()
            if slot:
                q=next((q for q in d.animation_data.action.slots if q.identifier==slot.identifier),None)
                if q:d.animation_data.action_slot=q
def ease(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def apply(s,data):
    count=0
    # (brow lift, eye opening, mouth width, mouth half-height, smile curvature)
    moods=[(0,.95,.055,.018,0),(0,.90,.058,.012,0),(.04,1.03,.07,.036,-.012),(-.014,.82,.065,.012,-.02),(.014,.91,.065,.018,-.015),(.04,1.09,.052,.038,-.012),(.065,1.18,.078,.053,.035),(.025,1.04,.078,.024,.027),(.045,1.12,.084,.037,.045),(-.005,.88,.075,.018,-.012)]
    for idx,tag in enumerate(['Luka','Keeper']):
        eyes=[];brows=[];lids=[]
        for i in range(2):
            for label,group in [('Pupil',eyes),('Eyebrow',brows),('UpperLid',lids)]:
                o=get(s,'LUKA12_'+tag+'_'+label+str(i));isolate(o);o.animation_data_clear()
                center=sum((Vector(c) for c in o.bound_box),Vector())/8
                o.data.transform(Matrix.Translation(-center))
                o.location=center;o.rotation_euler=(0,0,0);o.scale=(1,1,1)
                group.append((o,center.copy()))
        mouth=get(s,'LUKA14_'+tag+'_Mouth');isolate(mouth)
        for p in data['cast'][idx]:
            fr=p['frame'];sh=p['sh'];u=p['u'];env=ease(u/.16)*(1-ease((u-.86)/.14))
            lift,open_,width,ht,smile=moods[sh]
            if idx==1 and sh in [2,4,9]:lift+=.025;smile-=.012
            blink=min(abs(u-.25),abs(u-.73));blink=ease(blink/.026)
            gaze=(.055 if idx==0 else -.045)*env if sh in [2,4,6,7,8,9] else .018*sin(2*pi*u)
            for i,side in enumerate([-1,1]):
                eye,c=eyes[i];eye.location=c+Vector((gaze,0,.006*env));eye.scale=(1,1,max(.06,open_*blink));eye.keyframe_insert(data_path='location',frame=fr);eye.keyframe_insert(data_path='scale',frame=fr)
                brow,c=brows[i];brow.location=c+Vector((0,0,lift*env));brow.rotation_euler.y=side*(.17 if sh in [4,5,9] else -.12 if sh in [6,8] else .02)*env
                brow.keyframe_insert(data_path='location',frame=fr);brow.keyframe_insert(data_path='rotation_euler',frame=fr)
                lid,c=lids[i];lid.location=c+Vector((0,0,.028*(open_-1)*env-.035*(1-blink)));lid.keyframe_insert(data_path='location',frame=fr)
            block=mouth.data.shape_keys.key_blocks['F%04d'%fr]
            for j,v in enumerate(block.data):
                t=2*pi*j/len(block.data);x=width*cos(t);z=-.265+ht*sin(t)+smile*cos(t)**2
                v.co=(x,-.117,z)
            count+=1
    return {'face_pose_samples':count,'moods':len(moods),'pivot_corrected_objects':12,'speech_lipsync':False}
