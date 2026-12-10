
import bpy, math, random
from mathutils import Vector, noise
from pathlib import Path
from math import sin,cos,pi,sqrt
def build(folder):
 s=bpy.context.scene
 assert s.name=='LUKA_New_Empty' and len(s.objects)==0
 s.name='LUKA_RBX_FloatingTown_A1'
 rng=random.Random(510)
 def link(name,data=None,parent=None,loc=(0,0,0)):
  o=bpy.data.objects.new('RBX_'+name,data);s.collection.objects.link(o);o.parent=parent;o.location=loc;return o
 def material(name,c,rough=.6,metal=0,em=0):
  m=bpy.data.materials.new('RBX_'+name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
  if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
  return m
 def pbr(name,asset,tint,scale):
  m=material(name,tint);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');uv=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs['Scale'].default_value=scale;l.new(uv.outputs['Object'],mp.inputs[0])
  for suffix,cs in [('diff','sRGB'),('rough','Non-Color')]:
   p=Path.home()/'Downloads'/'LUKA_V3_Hybrid_Engine_001'/'textures_polyhaven'/(asset+'_'+suffix+'_2k.jpg')
   assert p.is_file(),p.name
   im=bpy.data.images.load(str(p),check_existing=False);im.colorspace_settings.name=cs;im.pack()
   tx=n.new('ShaderNodeTexImage');tx.image=im;tx.projection='BOX';tx.projection_blend=.2;l.new(mp.outputs[0],tx.inputs['Vector'])
   if suffix=='diff':
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);l.new(tx.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],b.inputs['Base Color'])
    gray=n.new('ShaderNodeRGBToBW');l.new(tx.outputs[0],gray.inputs[0]);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.035;l.new(gray.outputs[0],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
   else:l.new(tx.outputs[0],b.inputs['Roughness'])
  return m
 stone=pbr('Stone','rock_face_03',(.72,.69,.62),.65);ground=pbr('Ground','dry_ground_rocks',(.42,.52,.28),.65);wood=pbr('Timber','wood_plank_wall',(.77,.62,.48),1.1);plaster=pbr('Plaster','painted_plaster_wall',(.93,.86,.72),.7)
 road=pbr('Road','dirt',(.8,.79,.72),.85)
 cream=material('Cream',(.87,.78,.58));roofm=[material('RoofRust',(.36,.075,.045)),material('RoofTeal',(.045,.19,.20)),material('RoofSlate',(.105,.14,.20))]
 facade=[material('Ochre',(.72,.38,.10)),material('Blue',(.14,.40,.53)),material('Rose',(.56,.22,.16)),plaster]
 ink=material('Ink',(.018,.022,.028));glass=material('Window',(.10,.23,.31),.21,.1);warm=material('WindowWarm',(.95,.58,.18),.42,0,.8)
 leaves=[material('Pine'+str(i),c,.9) for i,c in enumerate([(.055,.16,.075),(.09,.25,.12),(.14,.32,.15)])]
 gold=material('Brass',(.65,.36,.065),.28,.65);metal=material('Iron',(.11,.15,.17),.35,.65);skin=material('Skin',(.72,.43,.25),.66);hair=material('Hair',(.10,.039,.019),.52);jacket=material('Jacket',(.025,.27,.39),.79);trim=material('JacketTrim',(.055,.11,.16));pants=material('Pants',(.09,.12,.17));shoe=material('Shoes',(.075,.05,.035));white=material('White',(.93,.94,.91));red=material('Red',(.63,.10,.055));yellow=material('Beacon',(.95,.59,.08),.4,0,3)
 def mesh(name,vs,fs,m,parent=None,loc=(0,0,0)):
  me=bpy.data.meshes.new('RBX_'+name);me.from_pydata(vs,[],fs);me.update();me.materials.append(m)
  return link(name,me,parent,loc)
 def box(name,loc,dim,m,parent=None,b=.025):
  a,c,d=[v/2 for v in dim];o=mesh(name,[(-a,-c,-d),(a,-c,-d),(a,c,-d),(-a,c,-d),(-a,-c,d),(a,-c,d),(a,c,d),(-a,c,d)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,parent,loc)
  if b:
   q=o.modifiers.new('Edge softness','BEVEL');q.width=min(b,min(dim)*.24);q.segments=3
   q=o.modifiers.new('Face normals','WEIGHTED_NORMAL')
  return o
 def sphere(name,loc,scale,m,parent=None):
  n=24;z=14;vs=[];fs=[]
  for j in range(z+1):
   a=pi*j/z
   for i in range(n):
    t=2*pi*i/n;vs.append((scale[0]*sin(a)*cos(t),scale[1]*sin(a)*sin(t),scale[2]*cos(a)))
  for j in range(z):
   for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
  o=mesh(name,vs,fs,m,parent,loc)
  for p in o.data.polygons:p.use_smooth=True
  return o
 def cone(name,loc,r1,r2,h,m,parent=None,n=16):
  vs=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for r,z in [(r1,-h/2),(r2,h/2)] for i in range(n)]
  fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  o=mesh(name,vs,fs,m,parent,loc)
  return o
 def key(o,t,loc=None,rot=None,scale=None):
  fr=1+round(t*30)
  for path,value in [('location',loc),('rotation_euler',rot),('scale',scale)]:
   if value is not None:setattr(o,path,value);o.keyframe_insert(data_path=path,frame=fr)
 def label(name,body,loc,size,m,parent=None):
  cu=bpy.data.curves.new('RBX_'+name,'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.materials.append(m);o=link(name,cu,parent,loc);o.rotation_euler=(pi/2,0,0);return o
 def roof(parent,w,d,h,z,m):
  a=w/2;c=d/2
  return mesh('GableRoof',[(-a,-c,0),(a,-c,0),(0,-c,h),(-a,c,0),(a,c,0),(0,c,h)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4),(0,1,4,3)],m,parent,(0,0,z))
 def house(name,x,y,w,d,h,fi,ri,fly):
  root=link(name,None,None,(x,y,0))
  box('Foundation',(0,0,.16),(w+.4,d+.45,.32),stone,root,.04)
  box('HouseBody',(0,0,.32+h/2),(w,d,h),facade[fi],root,.055)
  roof(root,w+.42,d+.46,w*.37,.32+h,roofm[ri])
  for side in [-1,1]:
   box('CornerTimber',(side*(w/2-.06),-d/2-.025,.32+h/2),(.12,.12,h),wood,root)
  box('BeltTimber',(0,-d/2-.04,.32+h*.58),(w,.11,.14),wood,root)
  box('Door',(0,-d/2-.08,1.07),(.66,.12,1.45),wood,root)
  sphere('DoorKnob',(.22,-d/2-.16,1.06),(.037,.03,.037),gold,root)
  box('Step',(0,-d/2-.28,.20),(.9,.58,.19),stone,root)
  for xx in [-w*.30,w*.30]:
   for zz in [1.22, .32+h*.78] if h>3 else [1.48]:
    box('WindowFrame',(xx,-d/2-.07,zz),(.75,.15,.78),cream,root)
    box('WindowPane',(xx,-d/2-.16,zz),(.62,.035,.65),warm if not fly else glass,root)
    box('WindowCross',(xx,-d/2-.185,zz),(.045,.026,.65),cream,root)
    box('WindowCross',(xx,-d/2-.185,zz),(.62,.026,.045),cream,root)
    box('WindowSill',(xx,-d/2-.18,zz-.4),(.82,.25,.08),stone,root)
  box('Chimney',(w*.27,.52,.32+h+w*.31),(.40,.43,.88),stone,root)
  box('ChimneyCap',(w*.27,.52,.32+h+w*.31+.44),(.52,.55,.12),stone,root)
  if fly:
   lag=rng.uniform(0,.65);height=rng.uniform(3.1,6.6)
   for t,z in [(0,0),(.32+lag,0),(2.8+lag,height),(7,height),(12,height+.35),(15,height+.10),(19,height),(23.2+lag,0),(27,0),(28,0)]:key(root,t,(x,y,z))
  return root
 # road and distinct landscaped layers
 box('Ground',(0,8,-.22),(54,54,.38),ground,None,0)
 box('Street',(0,2,-.035),(7.5,31,.09),road,None,.03)
 for x in [-4.0,4.0]:box('Pavement',(x,2,.07),(.85,31,.15),stone,None,.045)
 # batched irregular cobblestones with staggered seams
 vs=[];fs=[]
 for j in range(53):
  y=-12+j*.52
  for i in range(14):
   x=-3.65+i*.52+(.25 if j%2 else 0)
   if x>3.72:continue
   sx=rng.uniform(.20,.25);sy=rng.uniform(.20,.25);z=rng.uniform(.008,.035);a=len(vs)
   for k in range(6):
    t=k*2*pi/6;vs.append((x+sx*cos(t),y+sy*sin(t),z+rng.uniform(-.006,.006)))
   fs.append(tuple(range(a,a+6)))
 mesh('CobbleSurface',vs,fs,stone)
 anchor=house('AnchorHouse',0,6.4,3.7,3.2,3.4,0,1,False)
 label('AnchorSign','LANDING STATION',(0,-1.76,3.55),.24,ink,anchor)
 # rooftop beacon structure (not a real-world mechanism)
 beacon=link('BeaconHead',None,anchor,(0,0,5.12))
 cone('BeaconBase',(0,0,-.16),.55,.48,.35,metal,beacon)
 cone('BeaconLens',(0,0,.12),.40,.40,.48,yellow,beacon)
 cone('BeaconCap',(0,0,.43),.54,.14,.30,roofm[0],beacon)
 for x in [-.41,.41]:
  for y in [-.15,.15]:box('BeaconFrame',(x,y,.12),(.055,.055,.52),metal,beacon)
 # town houses
 for i,(x,y,w,d,h) in enumerate([(-6.1,2.3,3.2,3.3,3.1),(6.1,3.0,3.4,3.2,3.7),(-6.9,8.7,3.9,3.9,3.7),(6.8,10.0,3.7,3.6,3.2),(-3.9,14.8,3.4,3.4,3.3),(3.8,15.4,3.3,3.4,3.6),(-10.5,13.5,3.6,3.2,3.2),(10.5,16.3,3.6,3.4,3.9)]):
  house('FloatingHome'+str(i),x,y,w,d,h,i%4,i%3,True)
 # distant mountains textured with noise ridges
 for j,(cx,cy,wide,height) in enumerate([(-22,30,16,11),(1,35,20,16),(24,36,18,13)]):
  vs=[];fs=[];nx=69;ny=45
  for iy in range(ny):
   yy=cy-12+24*iy/(ny-1)
   for ix in range(nx):
    xx=cx-wide+2*wide*ix/(nx-1);rad=sqrt(((xx-cx)/wide)**2+((yy-cy)/12)**2);edge=max(0,1-rad);v=noise.noise(Vector((xx*.35,yy*.32,j+1)));z=height*edge**1.4*(.84+.36*v)+edge*sin(xx*.9)*.7;vs.append((xx,yy,z-.1))
  for iy in range(ny-1):
   for ix in range(nx-1):
    a=iy*nx+ix;fs.append((a,a+1,a+nx+1,a+nx))
  o=mesh('Mountain'+str(j),vs,fs,stone if j%2 else ground)
  for p in o.data.polygons:p.use_smooth=True
 # pine trees in depth, each three tapered volumes
 for i in range(45):
  x=rng.choice([-1,1])*rng.uniform(10.5,23);y=rng.uniform(0,27);h=rng.uniform(2.1,4.9)
  cone('TreeTrunk',(x,y,h*.30),.12,.085,h*.60,wood,n=10)
  for k in range(3):
   cone('PineCrown',(x,y,h*(.43+k*.19)),h*(.31-.065*k),.06,h*.55,leaves[k],n=12)
 # street props
 for x,y in [(-3.75,-4.7),(3.75,-.5),(-3.75,5.4),(3.75,10.5)]:
  cone('StreetPole',(x,y,1.42),.06,.047,2.84,metal);cone('LampGlass',(x,y,2.93),.17,.20,.28,warm);cone('LampTop',(x,y,3.15),.25,.05,.19,metal)
 for x,y in [(-3.2,-1.0),(3.3,4.8),(-3.3,9.1)]:
  box('Planter',(x,y,.27),(.72,.70,.5),wood)
  for i in range(4):sphere('Shrub',(x+rng.uniform(-.20,.2),y+rng.uniform(-.2,.2),.66),(.24,.23,.32),leaves[i%3])
 # stylized original articulated avatar
 root=link('Luka_Root',None,None,(0,2.0,0))
 pelvis=link('Pelvis',None,root,(0,0,1.13))
 box('Torso',(0,0,.43),(.85,.49,.94),jacket,pelvis,.07)
 box('ShirtOpening',(0,-.257,.43),(.19,.035,.86),cream,pelvis,.01)
 for side in [-1,1]:
  o=box('Collar',(side*.15,-.28,.82),(.22,.045,.25),trim,pelvis,.01);o.rotation_euler.y=side*.35
  box('JacketPocket',(side*.25,-.266,.27),(.23,.035,.19),trim,pelvis,.014)
 for z in [.21,.42,.63]:sphere('Button',(.02,-.29,z),(.026,.016,.026),gold,pelvis)
 box('Belt',(0,0,-.03),(.83,.47,.15),pants,pelvis,.045)
 head=link('HeadPivot',None,pelvis,(0,0,1.12));box('Neck',(0,0,-.19),(.29,.29,.23),skin,head,.05)
 box('Head',(0,-.012,.19),(.77,.73,.76),skin,head,.12)
 box('HairCap',(0,.028,.51),(.82,.76,.26),hair,head,.10)
 for j in range(5):
  o=box('HairLock',(-.31+j*.145,-.292,.49+rng.uniform(-.045,.035)),(.24,.30,.24),hair,head,.085);o.rotation_euler.y=-.25+j*.09
 for side in [-1,1]:
  box('HairSide',(side*.348,.12,.23),(.13,.43,.43),hair,head,.052)
  sphere('Ear',(side*.38,-.01,.13),(.082,.11,.13),skin,head)
  sphere('Eye',(side*.165,-.368,.22),(.096,.031,.114),white,head)
  sphere('Pupil',(side*.16,-.394,.213),(.047,.017,.068),ink,head)
  q=box('Brow',(side*.167,-.386,.366),(.19,.025,.048),hair,head,.014);q.rotation_euler.y=side*.10
 mouth=box('Mouth',(0,-.38,.005),(.20,.033,.048),ink,head,.018)
 arms={};legs={}
 for side in [-1,1]:
  shoulder=link('Shoulder'+str(side),None,pelvis,(side*.59,0,.79))
  box('UpperArm',(0,0,-.245),(.34,.39,.49),jacket,shoulder,.045)
  elbow=link('Elbow'+str(side),None,shoulder,(0,0,-.49))
  box('Forearm',(0,0,-.195),(.32,.37,.39),jacket,elbow,.04)
  box('Cuff',(0,0,-.35),(.34,.39,.12),trim,elbow,.025)
  box('Hand',(0,-.01,-.462),(.30,.33,.23),skin,elbow,.045)
  arms[side]=(shoulder,elbow)
  hip=link('Hip'+str(side),None,pelvis,(side*.225,0,-.04))
  box('Thigh',(0,0,-.235),(.39,.41,.47),pants,hip,.045)
  knee=link('Knee'+str(side),None,hip,(0,0,-.47))
  box('Shin',(0,0,-.235),(.37,.39,.47),pants,knee,.04)
  ankle=link('Ankle'+str(side),None,knee,(0,0,-.47))
  box('Shoe',(0,-.085,-.055),(.41,.64,.20),shoe,ankle,.035)
  box('Sole',(0,-.085,-.145),(.43,.65,.065),cream,ankle,.016)
  legs[side]=(hip,knee,ankle)
 # Grounded analytic two-link stance trajectory in sagittal Y/Z plane, sampled every two frames.
 # World -Y is forward; stance foot remains at its touchdown position.
 for i in range(0,841,2):
  t=i/30;u=max(0,min(1,(t-5.0)/4.0));y=2-3.2*u
  moving=5<=t<9;fade=min(1,max(0,(t-5)*5),max(0,(9-t)*5)) if moving else 0
  bob=.018*fade*cos((t-5)*2*pi*2)
  key(root,t,(0,y,0));key(pelvis,t,(0,0,1.105+bob))
  for side in [-1,1]:
   phase=((t-5)*1.35+(0 if side==-1 else .5))%1
   stride=.8/1.35
   if phase<.6:
    fy=-stride*.30+stride*phase;fz=0
   else:
    a=(phase-.6)/.4;sm=a*a*(3-2*a);fy=stride*.30-stride*.60*sm;fz=.13*sin(pi*a)
   fy*=fade;fz*=fade
   dy=fy;dz=-(1.105+bob-.04-.1775-fz);length=min(.939,max(.01,sqrt(dy*dy+dz*dz)))
   base=math.atan2(dy,-dz);bend=math.acos(min(1,length/(2*.47)))
   a=base-bend;k=2*bend
   hip,knee,ankle=legs[side];key(hip,t,rot=(a,0,0));key(knee,t,rot=(k,0,0));key(ankle,t,rot=(-a-k,0,0))
   sh,el=arms[side]
   swing=.34*fade*sin((t-5)*2*pi*1.35+(0 if side==-1 else pi))
   reach=0
   if side==1:
    reach=max(0,min(1,(t-12.3)/.8,(16.1-t)/.8))
   key(sh,t,rot=(swing-1.13*reach,0,side*.12));key(el,t,rot=(-.12-.44*reach,0,0))
  angle=.09*sin(t*1.1)
  if 1<t<4:angle=-.19*sin((t-1)/3*pi)
  key(head,t,rot=(angle,0,.06*sin(t*.7)))
 # control pedestal positioned near right hand
 pedestal=link('SignalPedestal',None,None,(.62,-2.17,0))
 box('PedestalBase',(0,0,.12),(.72,.63,.24),stone,pedestal)
 box('PedestalBody',(0,0,.70),(.47,.47,1.15),metal,pedestal,.04)
 box('PedestalTop',(0,0,1.32),(.67,.59,.18),wood,pedestal)
 dial=link('LandingSwitch',None,pedestal,(0,-.03,1.45))
 cone('DialBase',(0,0,.0),.20,.20,.11,gold,dial)
 box('SwitchHandle',(0,0,.17),(.11,.11,.30),red,dial,.03)
 for t,a in [(0,0),(12.8,0),(13.9,-.95),(16,-.95),(26,-.95),(28,0)]:key(dial,t,rot=(a,0,0))
 label('SignalLabel','HOME',(0,-.25,1.03),.16,white,pedestal)
 # daytime, fog color and beacon light
 def light(name,typ,loc,target,energy,color,size=4):
  d=bpy.data.lights.new('RBX_'+name,typ);d.energy=energy;d.color=color
  if typ=='AREA':d.shape='DISK';d.size=size
  if typ=='SUN':d.angle=.075
  o=link(name,d,None,loc);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
 sun=light('Sun','SUN',(-9,-12,20),(0,4,0),2.6,(1,.82,.63))
 fill=light('SkyFill','AREA',(0,-6,10),(0,4,0),1500,(.57,.73,1),10)
 rim=light('Rim','AREA',(6,9,10),(0,3,1),1800,(1,.83,.57),8)
 sig=light('LandingLight','POINT',(0,6.4,5.44),(0,0,0),0,(1,.66,.20))
 sig.data.shadow_soft_size=.22
 for t,e in [(0,0),(12.9,0),(14.2,1400),(25,1400),(27,700),(28,0)]:
  sig.data.energy=e;sig.data.keyframe_insert(data_path='energy',frame=1+round(t*30))
 for t,e in [(0,2.6),(8,2.6),(11,.38),(16,.38),(21,1.0),(26,2.6),(28,2.6)]:
  sun.data.energy=e;sun.data.keyframe_insert(data_path='energy',frame=1+round(t*30))
 s.world=bpy.data.worlds.new('RBX_Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.28,.43,.65,1);bg.inputs['Strength'].default_value=.65
 for t,c in [(0,(.28,.43,.65,1)),(8,(.28,.43,.65,1)),(11,(.13,.17,.24,1)),(16,(.13,.17,.24,1)),(26,(.28,.43,.65,1))]:
  bg.inputs['Color'].default_value=c;bg.inputs['Color'].keyframe_insert(data_path='default_value',frame=1+round(t*30))
 # separate animated cameras with explicit cut markers, action-driven.
 shots=[
 (0,2.8,(-2.7,-13,5.1),(0,6.8,4.1),(-1.6,-11.2,4.8),(0,6.5,4.4),35,'EVERY HOUSE FLOATS.'),
 (2.8,5.0,(2.5,-5.5,2.5),(0,4.2,2.0),(1.8,-4.8,2.4),(0,4.0,2.15),39,'EXCEPT ONE.'),
 (5,9,(-3.1,-5.2,2.2),(0,.6,1.45),(-2.7,-7.3,2.15),(0,-1.1,1.40),42,'LUKA THOUGHT HIS HOME WAS BROKEN.'),
 (9,12.3,(-9,-13,7),(0,9,6),(-7,-12,6.8),(0,8,6.2),37,'THEN THE SKY WENT DARK.'),
 (12.3,16.2,(2.0,-5.3,2.1),(.42,-1.75,1.4),(1.65,-4.5,1.9),(.48,-1.75,1.46),51,'BUT HIS HOME HELD THE LANDING SIGNAL.'),
 (16.2,19.3,(4.1,-.4,4.6),(0,6.4,5.0),(3.5,.8,5.5),(0,6.4,5.1),40,'ONE LIGHT SHOWED THEM THE WAY.'),
 (19.3,24.5,(-3.5,-13,6.1),(0,7.8,5.0),(-2.3,-11.7,4.3),(0,7,3.3),35,'THE HOUSES CAME HOME.'),
 (24.5,28,(2.2,-6.2,2.4),(0,-.5,1.65),(1.9,-5.9,2.4),(0,-.5,1.65),40,'THE HOUSE THAT STAYED SAVED THE TOWN.')]
 for j,(a,b,loc,aim,end,aim2,lens,caption) in enumerate(shots):
  d=bpy.data.cameras.new('RBX_Cam'+str(j+1));d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_end=180
  cam=link('Cam'+str(j+1),d);target=link('Aim'+str(j+1));con=cam.constraints.new('TRACK_TO');con.target=target;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
  for t,p,q in [(a,loc,aim),(b,end,aim2)]:key(cam,t,p);key(target,t,q)
  marker=s.timeline_markers.new('Shot '+str(j+1),frame=1+round(a*30));marker.camera=cam
  if j==0:s.camera=cam
 s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.use_raytracing=True;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.render.fps_base=1;s.frame_start=1;s.frame_end=840
 s.view_settings.view_transform='AgX';s.view_settings.exposure=.1;s.frame_set(1)
 s['production_version']='RBX-A1';s['story']='The Town That Floats';s['fictional']=True
 return {'scene':s.name,'objects':len(s.objects),'shots':len(shots),'duration':28,'source_fps':30,'shot_data':shots,'pbr_maps':sum(i.name.startswith(('rock_face_03','dry_ground_rocks','wood_plank_wall','painted_plaster_wall','dirt_')) and bool(i.packed_file) for i in bpy.data.images)}
