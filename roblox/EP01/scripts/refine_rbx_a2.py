
import bpy, math,random
from mathutils import Vector
def apply(s,folder):
 rng=random.Random(971)
 def get(n):return next(o for o in s.objects if o.name.split('.')[0]=='RBX_'+n)
 def mat(n,c,rough=.6,metal=0,em=0):
  m=bpy.data.materials.new('RBX_A2_'+n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
  if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
  return m
 def mesh(n,vs,fs,m,parent=None,loc=(0,0,0)):
  me=bpy.data.meshes.new('RBX_A2_'+n);me.from_pydata(vs,[],fs);me.update();me.materials.append(m)
  o=bpy.data.objects.new('RBX_A2_'+n,me);s.collection.objects.link(o);o.parent=parent;o.location=loc;return o
 def box(n,p,dim,m,parent=None):
  a,b,c=[x/2 for x in dim]
  return mesh(n,[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,parent,p)
 # Actual photographic sky, preserving animated day-to-dark lighting.
 if s.world.users>1:s.world=s.world.copy()
 nt=s.world.node_tree;n=nt.nodes;l=nt.links;bg=n.get('Background')
 if nt.animation_data:nt.animation_data_clear()
 im=bpy.data.images.load(str(folder/'textures'/'kloofendal_38d_partly_cloudy_puresky_2k.hdr'),check_existing=False);im.pack()
 env=n.new('ShaderNodeTexEnvironment');env.image=im
 tc=n.new('ShaderNodeTexCoord');rot=n.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE';rot.inputs['Axis'].default_value=(0,0,1);rot.inputs['Angle'].default_value=.70;l.new(tc.outputs['Normal'],rot.inputs['Vector']);l.new(rot.outputs['Vector'],env.inputs['Vector']);l.new(env.outputs['Color'],bg.inputs['Color'])
 for t,v in [(0,.38),(8,.38),(11,.065),(16,.065),(21,.16),(26,.38),(28,.38)]:
  bg.inputs['Strength'].default_value=v;bg.inputs['Strength'].keyframe_insert(data_path='default_value',frame=1+round(t*30))
 # Raise direct lighting contrast without blowing out the sky.
 for o in s.objects:
  if o.type=='LIGHT':
   if o.data.users>1:o.data=o.data.copy()
   if 'SkyFill' in o.name:o.data.energy=900
   if 'Rim' in o.name:o.data.energy=1050
 # Add visible roof panel seams, side windows, stone corner bases.
 dark=mat('RoofSeam',(.075,.075,.070),.82);trim=mat('WindowTrim',(.86,.77,.62));pane=mat('SideGlass',(.14,.28,.38),.27,.1);stone=next(m for m in bpy.data.materials if m.name=='RBX_Stone')
 house_roots=[o for o in s.objects if o.type=='EMPTY' and (o.name.startswith('RBX_FloatingHome') or o.name.startswith('RBX_AnchorHouse'))]
 for root in house_roots:
  body=next(o for o in root.children if o.name.startswith('RBX_HouseBody'));w,d,h=body.dimensions;z0=.32+h;rw=w+.42;rd=d+.46;rh=w*.37
  # Roof stripes follow the real gable slopes, not floating above the mesh.
  vs=[];fs=[]
  for side in [-1,1]:
   for k in range(1,9):
    u=k/9;x=side*rw*.5*u;z=z0+rh*(1-u)+.014
    a=len(vs);vs.extend([(x-.012,-rd/2,z),(x+.012,-rd/2,z),(x+.012,rd/2,z),(x-.012,rd/2,z)]);fs.append((a,a+1,a+2,a+3))
   for j in range(7):
    y=-rd/2+rd*j/6
    a=len(vs);vs.extend([(0,y-.014,z0+rh+.021),(side*rw*.5,y-.014,z0+.021),(side*rw*.5,y+.014,z0+.021),(0,y+.014,z0+rh+.021)]);fs.append((a,a+1,a+2,a+3))
  mesh('RoofTileSeams',vs,fs,dark,root)
  for side in [-1,1]:
   for zz in [1.45, .32+h*.77]:
    xx=side*(w/2+.045)
    box('SideFrame',(xx,0,zz),(.11,.75,.78),trim,root)
    box('SidePane',(xx+side*.07,0,zz),(.025,.61,.64),pane,root)
    box('SideMullion',(xx+side*.087,0,zz),(.025,.05,.64),trim,root)
    box('SideMullion',(xx+side*.087,0,zz),(.025,.61,.045),trim,root)
 # Ground lower trunks and irregular verge grass batches.
 grass=mat('Grass',(.15,.28,.065),.96)
 vs=[];fs=[]
 for j in range(1250):
  x=rng.choice([-1,1])*rng.uniform(4.55,10.4);y=rng.uniform(-9,21)
  for k in range(3):
   xx=x+rng.uniform(-.10,.10);yy=y+rng.uniform(-.12,.12);hh=rng.uniform(.12,.36);a=len(vs)
   vs.extend([(xx-.012,yy,-.02),(xx+.012,yy,-.02),(xx+rng.uniform(-.10,.10),yy+rng.uniform(-.10,.10),hh)]);fs.append((a,a+1,a+2))
 mesh('GrassVerge',vs,fs,grass)
 # Original captions, short lines with a subtle dark outline behind.
 white=mat('Subtitle',(.95,.95,.93),.8,0,1.1);black=mat('SubtitleShadow',(.006,.008,.012),.9,0,1)
 captions=['EVERY HOUSE\nFLOATS.','EXCEPT ONE.','LUKA THOUGHT HIS\nHOME WAS BROKEN.','THEN THE SKY\nWENT DARK.','HIS HOME HELD\nTHE LANDING SIGNAL.','ONE LIGHT SHOWED\nTHEM THE WAY.','THE HOUSES\nCAME HOME.','THE HOUSE THAT STAYED\nSAVED THE TOWN.']
 for j,cap in enumerate(captions,1):
  cam=get('Cam'+str(j));markers=sorted(s.timeline_markers,key=lambda m:m.frame);a=markers[j-1].frame;b=markers[j].frame if j<len(markers) else 841
  # camera-local scale compensates for each lens
  size=.029*40/cam.data.lens;z=-1.05;y=-.30*40/cam.data.lens
  for q,m,offset in [('Shadow',black,.0018),('Text',white,0)]:
   cu=bpy.data.curves.new('RBX_A2_Caption'+q+str(j),'FONT');cu.body=cap.replace('\\n','\n');cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.space_line=.95;cu.materials.append(m)
   o=bpy.data.objects.new(cu.name,cu);s.collection.objects.link(o);o.parent=cam;o.location=(offset,y-offset,z-(.004 if q=='Shadow' else 0));o.rotation_euler=(0,0,0)
   for fr,hide in [(1,True),(max(1,a-1),True),(a,False),(b,True)]:
    o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=fr)
 # Beacon light must visibly change rather than be lit continuously.
 lens=get('BeaconLens')
 old=lens.data.materials[0];m=old.copy();lens.data.materials[0]=m;bs=m.node_tree.nodes.get('Principled BSDF')
 for t,e in [(0,0),(12.9,0),(14.2,5.0),(24,5),(27,2.5),(28,0)]:
  bs.inputs['Emission Strength'].default_value=e;bs.inputs['Emission Strength'].keyframe_insert(data_path='default_value',frame=1+round(t*30))
 # Expressive brow and mouth adjustments with independent animation data.
 head=get('HeadPivot')
 brow=[o for o in head.children if o.name.startswith('RBX_Brow')]
 for i,o in enumerate(sorted(brow,key=lambda x:x.location.x)):
  side=-1 if i==0 else 1
  for t,v in [(0,.1),(2.6,.35),(5,.22),(9,.18),(12,.4),(16,.18),(25,-.08),(28,.1)]:
   o.rotation_euler.y=side*v;o.keyframe_insert(data_path='rotation_euler',frame=1+round(t*30))
 mouth=get('Mouth')
 for t,z in [(0,1),(2.4,2.1),(5,.8),(11,1.9),(16,1),(25,.8),(28,1)]:
  mouth.scale=(1,1,z);mouth.keyframe_insert(data_path='scale',frame=1+round(t*30))
 s['production_version']='RBX-A2'
 return {'new_sky':im.name,'house_roots':len(house_roots),'grass_blades':3750,'caption_count':8,'objects':len(s.objects)}
