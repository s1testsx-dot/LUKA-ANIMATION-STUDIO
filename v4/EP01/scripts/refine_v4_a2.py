import bpy,math
from mathutils import Vector
def apply(s):
    def get(n):return next(o for o in s.objects if o.name.split('.')[0]=='V4_'+n)
    def isolate(o):
        if o.data and o.data.users>1:o.data=o.data.copy()
        if o.animation_data and o.animation_data.action and o.animation_data.action.users>1:
            a=o.animation_data.action;slot=o.animation_data.action_slot;o.animation_data.action=a.copy()
            if slot:
                q=next((q for q in o.animation_data.action.slots if q.identifier==slot.identifier),None)
                if q:o.animation_data.action_slot=q
    def key(o,t,loc=None,rot=None):
        fr=1+round(t*60)
        if loc is not None:o.location=loc;o.keyframe_insert(data_path='location',frame=fr)
        if rot is not None:o.rotation_euler=rot;o.keyframe_insert(data_path='rotation_euler',frame=fr)
    cam=get('ContinuousCamera');aim=get('CameraTarget')
    for o in [cam,aim]:isolate(o);o.animation_data_clear()
    path=[(0,(-6.05,-5.9,2.75),(-6.05,.68,2.14)),(2.1,(-5.86,-5.6,2.68),(-5.86,.68,2.17)),(5.5,(-6.0,-6.85,2.85),(-6.0,.55,1.98)),(9.5,(-6.0,-6.85,2.85),(-6.0,.55,1.98)),(12,(-.95,-7.05,2.85),(-.95,.6,1.96)),(16,(-.95,-7.05,2.85),(-.95,.6,1.96)),(19,(-.20,-4.85,2.70),(-.20,.8,2.35)),(22.5,(-.20,-4.85,2.70),(-.20,.8,2.35)),(24.6,(.15,-4.60,2.78),(.15,.8,2.36)),(26.8,(.15,-4.60,2.78),(.15,.8,2.36)),(30,(5.45,-5.8,2.75),(5.45,.8,2.3)),(34.5,(5.45,-5.8,2.75),(5.45,.8,2.3)),(38.8,(-6.05,-5.9,2.75),(-6.05,.68,2.14)),(41,(-6.05,-5.9,2.75),(-6.05,.68,2.14))]
    for t,p,q in path:key(cam,t,p);key(aim,t,q)
    # Position Luka clear of the table and keep feet planted; no translated walking.
    get('Luka_Root').location.x=-6.86;get('Luka_Root').location.y=-.72
    get('Keeper_Root').location.x=-1.57;get('Keeper_Root').location.y=-.70
    note=get('FallingNote');isolate(note);note.animation_data_clear()
    for t,z,y,rx,ry in [(0,2.54,.738,0,0),(.32,2.54,.738,0,0),(1.0,1.84,.58,.2,.12),(1.42,1.34,.27,1.57,.16),(2.2,1.33,.27,1.57,.16),(5.2,1.33,.27,1.57,.16),(7.0,2.54,.738,0,0),(8.0,2.54,.738,0,0),(35,2.54,.738,0,0),(41,2.54,.738,0,0)]:key(note,t,(-5.5,y,z),(rx,ry,0))
    get('WeakLabel').location.z=1.73
    # Match note paper and lines (avoid detached printed line before arrival).
    for o in s.objects:
        if o.name.startswith('V4_MemoLine'):
            o.hide_render=False
    # Put a restrained dark subtitle backing behind camera-local captions.
    m=bpy.data.materials.new('V4_A2_SubtitleBacking');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.009,.013,.018,1);em.inputs['Strength'].default_value=1;out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs['Surface'])
    me=bpy.data.meshes.new('V4_A2_CaptionBacking');me.from_pydata([(-.229,-.395,-1.014),(.229,-.395,-1.014),(.229,-.287,-1.014),(-.229,-.287,-1.014)],[],[(0,1,2,3)]);me.update();me.materials.append(m)
    ob=bpy.data.objects.new('V4_A2_CaptionBacking',me);s.collection.objects.link(ob);ob.parent=cam
    for o in s.objects:
        if o.name.startswith('V4_Subtitle'):
            isolate(o);o.data.size=.035;o.location.y=-.341
    # Increase color separation, reduce blown-out windows and ambient fill.
    for o in s.objects:
        if o.type=='LIGHT':
            isolate(o)
            if 'TaskKey' in o.name:o.data.energy*=.80
            if 'WindowFill' in o.name:o.data.energy*=.57
            if 'FrontBounce' in o.name:o.data.energy*=.43
    if s.world.users>1:s.world=s.world.copy()
    s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.28
    s.view_settings.exposure=-.15
    # Add dark ceiling, warm structural beams, and believable material boundaries.
    def box(name,loc,dim,mat):
        a,b,c=[v/2 for v in dim];me=bpy.data.meshes.new(name);me.from_pydata([(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();me.materials.append(mat);o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.location=loc
    ceiling=bpy.data.materials.new('V4_A2_Ceiling');ceiling.use_nodes=True;bs=ceiling.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.17,.19,.18,1);bs.inputs['Roughness'].default_value=.86
    box('V4_A2_Ceiling',(0,.8,5.56),(17.5,8,.18),ceiling)
    for x in range(-8,9,2):box('V4_A2_CeilingBeam',(x,.8,5.32),(.16,8,.24),ceiling)
    s['production_version']='V4.0-alpha2';return {'camera_path':path,'caption_backing':True,'note_fall_lies_flat':True,'light_pass':'reduced ambient and window fill, ceiling added','character_staging':'root repositioned once; stationary feet'}
