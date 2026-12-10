import bpy,math
from mathutils import Vector
def apply(s):
    # Lower and widen silhouettes without altering the character stage.
    scales={'Near':.80,'Middle':.71,'Far':.56}
    for layer,k in scales.items():
        o=next(o for o in s.objects if o.name.split('.')[0]=='LUKA_A12_Mountain_'+layer)
        if o.data.users>1:o.data=o.data.copy()
        for v in o.data.vertices:v.co.z*=k
        o.data.update()
    # Low-energy directional moonlight gives the ridges a coherent light direction.
    d=bpy.data.lights.new('LUKA_A13_RidgeMoon','SUN');d.energy=.32;d.color=(.63,.76,1);d.angle=math.radians(4.0)
    o=bpy.data.objects.new('LUKA_A13_RidgeMoon',d);s.collection.objects.link(o);o.rotation_euler=Vector((.65,.32,-.72)).to_track_quat('-Z','Y').to_euler()
    # Moderate far-range haze and reduced normal strength on distant rocks.
    for layer,haze in [('Near',.06),('Middle',.22),('Far',.52)]:
        o=next(o for o in s.objects if o.name.split('.')[0]=='LUKA_A12_Mountain_'+layer)
        m=o.data.materials[0].copy();o.data.materials[0]=m
        for n in m.node_tree.nodes:
            if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.72*(1-haze)
    return {'height_multipliers':scales,'moon_energy':d.energy,'moon_angle_degrees':4.0}
# A nondestructive edit. Each source interval uses inclusive frames at 60 fps.
# Source camera markers and story order are preserved; final export must sample at output cadence.
EDL=[
 ('Hook: stopped clock',1,180,3.0),
 ('Courier',361,720,4.5),
 ('Keeper explains',721,1080,4.5),
 ('Clock proof',1081,1290,3.0),
 ('Search',1441,1800,5.0),
 ('Empty socket',1801,2040,3.0),
 ('Discovery',2161,2520,4.5),
 ('Return',2521,2880,4.5),
 ('Clock restarts',2881,3240,4.5),
 ('Twist and reaction',3241,3600,4.5)]
def timeline(fps=60):
    out=[];cursor=1
    for label,a,b,d in EDL:
        n=round(d*fps)
        out.append({'beat':label,'source_first':a,'source_last':b,'output_first':cursor,'output_last':cursor+n-1,'seconds':d,'speed':round((b-a+1)/60/d,4)})
        cursor+=n
    return {'source_fps':60,'output_fps':fps,'frames':cursor-1,'seconds':(cursor-1)/fps,'beats':out}
