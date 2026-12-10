import bpy,math
from mathutils import Vector
def apply(s):
    def get(n):return next(o for o in s.objects if o.name.split('.')[0]=='V4_'+n)
    def key(o,t,p):
        o.location=p;o.keyframe_insert(data_path='location',frame=1+round(t*60))
    cam=get('ContinuousCamera');aim=get('CameraTarget')
    cam.animation_data_clear();aim.animation_data_clear()
    path=[(0,(-6.40,-7.55,2.65),(-6.15,.64,1.89)),(2.1,(-6.31,-7.3,2.60),(-6.09,.64,1.86)),(5.5,(-6.0,-6.85,2.85),(-6.14,.55,1.84)),(9.5,(-6.0,-6.85,2.85),(-6.14,.55,1.84)),(12,(-.95,-7.55,2.65),(-.95,.6,1.83)),(16,(-.95,-7.55,2.65),(-.95,.6,1.83)),(19,(.30,-4.65,2.70),(.28,.8,2.40)),(22.5,(.30,-4.65,2.70),(.28,.8,2.40)),(24.6,(.57,-4.50,2.72),(.57,.8,2.37)),(26.8,(.57,-4.50,2.72),(.57,.8,2.37)),(30,(5.45,-5.8,2.75),(5.45,.8,2.3)),(34.5,(5.45,-5.8,2.75),(5.45,.8,2.3)),(38.8,(-6.40,-7.55,2.65),(-6.15,.64,1.89)),(41,(-6.40,-7.55,2.65),(-6.15,.64,1.89))]
    for t,p,q in path:key(cam,t,p);key(aim,t,q)
    # Improve contrast of paper samples and preserve the flat silhouette.
    # Keep the opening action visible before the first camera transition.
    for tag in ['Luka','Keeper']:
        h=get(tag+'_HeadPivot');h.animation_data_clear()
        for t,ang in [(0,0),(.4,0),(1.05,-.14),(1.65,-.18),(2.4,.06),(3.2,0),(5.5,0),(8,.09),(11.5,0),(13.6,-.06),(15.2,-.19),(16.3,.04),(19,-.08),(21.4,.07),(24.0,-.09),(27,0),(35,0),(38,0),(41,0)]:
            h.rotation_euler=(0,ang,0);h.keyframe_insert(data_path='rotation_euler',frame=1+round(t*60))
    # Memo-line meshes must follow their own animated notes rather than float in space.
    notes=[get('MemoNote'+str(j)) for j in range(6)]
    for o in s.objects:
        if o.name.startswith('V4_MemoLine'):
            owner=min(notes,key=lambda n:abs(n.location.x-o.location.x)+abs(n.location.z-o.location.z))
            x,z=o.location.x-owner.location.x,o.location.z-owner.location.z
            o.parent=owner;o.location=(x,-.023,z)
    # Match caption state at start/end via a narrative wrap, not an artificial text fade.
    s['production_version']='V4.0-alpha3';s['motion_scope']='object demonstrations; stationary presenter gestures; no locomotion claim'
    return {'camera_path':path,'motion_scope':s['motion_scope'],'memo_lines_parented':sum(o.name.startswith('V4_MemoLine') and o.parent is not None for o in s.objects)}
