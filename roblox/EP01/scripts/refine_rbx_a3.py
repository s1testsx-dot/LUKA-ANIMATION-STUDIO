
import bpy,math
from mathutils import Vector
def apply(s,folder):
 def get(n):return next(o for o in s.objects if o.name.split('.')[0]=='RBX_'+n)
 def isolate(o):
  if o.data and o.data.users>1:o.data=o.data.copy()
  if o.animation_data and o.animation_data.action and o.animation_data.action.users>1:
   a=o.animation_data.action;slot=o.animation_data.action_slot;o.animation_data.action=a.copy()
   if slot:
    q=next((q for q in o.animation_data.action.slots if q.identifier==slot.identifier),None)
    if q:o.animation_data.action_slot=q
 # Use separate photo skies for the bright start and dramatic cloud interval.
 if s.world.users>1:s.world=s.world.copy()
 nt=s.world.node_tree;n=nt.nodes;l=nt.links;bg=n.get('Background');storm=next(x for x in n if x.type=='TEX_ENVIRONMENT')
 day=n.new('ShaderNodeTexEnvironment');im=bpy.data.images.load(str(folder/'textures'/'qwantani_mid_morning_puresky_2k.hdr'),check_existing=False);im.pack();day.image=im
 if storm.inputs['Vector'].is_linked:l.new(storm.inputs['Vector'].links[0].from_socket,day.inputs['Vector'])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(day.outputs['Color'],mix.inputs[1]);l.new(storm.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],bg.inputs['Color'])
 if nt.animation_data:nt.animation_data_clear()
 for t,fac,e in [(0,0,.40),(8,0,.40),(11,1,.09),(16,1,.09),(21,.7,.18),(26,0,.40),(28,0,.40)]:
  fr=1+round(t*30);mix.inputs[0].default_value=fac;mix.inputs[0].keyframe_insert(data_path='default_value',frame=fr);bg.inputs['Strength'].default_value=e;bg.inputs['Strength'].keyframe_insert(data_path='default_value',frame=fr)
 s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.18
 # Raise soles to the actual cobblestone top and move the control within the articulated arm's reach.
 root=get('Luka_Root');ped=get('SignalPedestal');sh=get('Shoulder1');el=get('Elbow1');hand=get('Hand') if False else next(o for o in el.children if o.name.startswith('RBX_Hand'));handle=get('SwitchHandle')
 for o in [root,sh,el]:isolate(o)
 ped.location.y+=.16
 for fr in range(1,842,2):
  root.location.z=.038;root.keyframe_insert(data_path='location',index=2,frame=fr)
 # Solve reach on each actual source frame; elbow bends down, original FK blended around the grip.
 old=s.frame_current;rows=[];targets=[]
 for fr in range(362,486):
  s.frame_set(fr);bpy.context.view_layer.update()
  t=(fr-1)/30;weight=max(0,min(1,(t-12.1)/.7,(16.15-t)/.7))
  if weight<=0:continue
  A=sh.location.copy();target=sh.parent.matrix_world.inverted()@handle.matrix_world.translation
  delta=target-A;dist=delta.length;direction=delta.normalized();length=max(.05,min(.950,dist))
  a=(.49**2-.462**2+length**2)/(2*length);height=math.sqrt(max(0,.49**2-a*a))
  bend=Vector((0,0,-1))-direction*direction.dot(Vector((0,0,-1)))
  if bend.length<.01:bend=Vector((1,0,0))
  B=A+direction*a+bend.normalized()*height;C=A+direction*length
  q1=(B-A).to_track_quat('-Z','Y');q2=(C-B).to_track_quat('-Z','Y')
  orig1=sh.rotation_euler.to_quaternion();orig2=el.rotation_euler.to_quaternion()
  targets.append((fr,orig1.slerp(q1,weight).to_euler(),orig2.slerp(q1.inverted()@q2,weight).to_euler(),weight))
 for fr,q1,q2,w in targets:
  sh.rotation_euler=q1;el.rotation_euler=q2;sh.keyframe_insert(data_path='rotation_euler',frame=fr);el.keyframe_insert(data_path='rotation_euler',frame=fr)
 for fr in [400,420,435,450]:
  s.frame_set(fr);bpy.context.view_layer.update();rows.append({'frame':fr,'hand_to_handle':round((hand.matrix_world.translation-handle.matrix_world.translation).length,4)})
 s.frame_set(old)
 # Add a motivated visible beam through an actual low-density volumetric column.
 b=get('BeaconHead')
 m=bpy.data.materials.new('RBX_A3_BeaconVolume');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();vol=nt.nodes.new('ShaderNodeVolumePrincipled');vol.inputs['Density'].default_value=.012;vol.inputs['Color'].default_value=(1,.74,.36,1);vol.inputs['Emission Color'].default_value=(1,.72,.28,1);vol.inputs['Emission Strength'].default_value=.035;out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(vol.outputs['Volume'],out.inputs['Volume'])
 nseg=24;vs=[(r*math.cos(i*2*math.pi/nseg),r*math.sin(i*2*math.pi/nseg),z) for r,z in [(.27,0),(1.45,9.0)] for i in range(nseg)];fs=[tuple(reversed(range(nseg))),tuple(range(nseg,2*nseg))]+[(i,(i+1)%nseg,(i+1)%nseg+nseg,i+nseg) for i in range(nseg)]
 me=bpy.data.meshes.new('RBX_A3_BeamVolume');me.from_pydata(vs,[],fs);me.update();me.materials.append(m);o=bpy.data.objects.new('RBX_A3_BeamVolume',me);s.collection.objects.link(o);o.parent=b;o.location=(0,0,.55)
 for t,hidden in [(0,True),(13.8,True),(14.0,False),(25.5,False),(26.5,True)]:
  o.hide_render=hidden;o.keyframe_insert(data_path='hide_render',frame=1+round(t*30))
 s['production_version']='RBX-A3'
 return {'day_hdri':im.name,'root_z':.038,'grip_samples':rows,'reach_keys':len(targets),'objects':len(s.objects)}
