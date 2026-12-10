import bpy, math, random, json
from mathutils import Vector,Matrix
from math import sin,cos,pi
from pathlib import Path

def build(src,folder):
    assert not bpy.data.scenes.get('LUKA_V4_EP01_Weak_Glue')
    old=src.frame_current;src.frame_set(3000)
    dg=bpy.context.evaluated_depsgraph_get()
    s=bpy.data.scenes.new('LUKA_V4_EP01_Weak_Glue')
    rng=random.Random(41)
    def link(o):s.collection.objects.link(o);return o
    def mat(name,c,rough=.65,metal=0,em=0):
        m=bpy.data.materials.new('V4_'+name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
        if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
        return m
    cream=mat('Cream',(.81,.76,.61));teal=mat('Teal',(.035,.25,.25));warm=mat('Mustard',(.85,.49,.055));yellow=mat('Paper',(.95,.76,.13),.86);ivory=mat('BookPages',(.81,.73,.55),.9);red=mat('BookCover',(.25,.035,.025));dark=mat('Ink',(.021,.027,.031));metal=mat('Steel',(.30,.34,.37),.27,.75);glass=mat('GlassTint',(.19,.54,.54),.23,.15);white=mat('CaptionWhite',(.95,.95,.91),.7,0,1.0);glue=mat('Adhesive',(.38,.74,.77),.36,.03);green=mat('Green',(.09,.36,.18));blue=mat('Blue',(.08,.23,.48));pink=mat('PinkPaper',(.84,.36,.42));lamp=mat('Lamp',(.95,.71,.35),.35,0,4)
    def recovered(prefix,fallback):
        return next((m for m in bpy.data.materials if m.name.startswith(prefix)),fallback)
    wood=recovered('LUKA_A9_PBR_floor',cream);plaster=recovered('LUKA_A9_PBR_plaster',cream)
    def box(name,loc,dim,m,bevel=.025):
        a,b,c=[x/2 for x in dim]
        vs=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
        faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        me=bpy.data.meshes.new('V4_'+name);me.from_pydata(vs,[],faces);me.update();me.materials.append(m)
        uv=me.uv_layers.new(name='LUKA_PBR_UV')
        for p in me.polygons:
            axis=max(range(3),key=lambda i:abs(p.normal[i]));axes=[(1,2),(0,2),(0,1)][axis]
            for li in p.loop_indices:
                q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((q[axes[0]]+loc[axes[0]])/1.6,(q[axes[1]]+loc[axes[1]])/1.6)
        o=link(bpy.data.objects.new('V4_'+name,me));o.location=loc
        if bevel:
            mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=3
            mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
        return o
    def cylinder(name,loc,r,h,m,n=40):
        vs=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for z in [-h/2,h/2] for i in range(n)]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        me=bpy.data.meshes.new('V4_'+name);me.from_pydata(vs,[],fs);me.update();me.materials.append(m)
        for p in me.polygons:p.use_smooth=len(p.vertices)==4
        o=link(bpy.data.objects.new('V4_'+name,me));o.location=loc
        return o
    def text(name,body,loc,size,m=dark,align='CENTER'):
        cu=bpy.data.curves.new('V4_'+name,'FONT');cu.body=body;cu.align_x=align;cu.align_y='CENTER';cu.size=size;cu.extrude=0;cu.materials.append(m)
        o=link(bpy.data.objects.new('V4_'+name,cu));o.location=loc;o.rotation_euler=(pi/2,0,0);return o
    def empty(name,loc):
        o=link(bpy.data.objects.new('V4_'+name,None));o.location=loc;return o
    def parent_keep(o,p):
        mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw
    def key(o,t,loc=None,rot=None,scale=None):
        fr=1+round(t*60)
        if loc is not None:o.location=loc;o.keyframe_insert(data_path='location',frame=fr)
        if rot is not None:o.rotation_euler=rot;o.keyframe_insert(data_path='rotation_euler',frame=fr)
        if scale is not None:o.scale=scale;o.keyframe_insert(data_path='scale',frame=fr)
    # A new, separate retro laboratory: three storytelling stations.
    box('Floor',(0,1,-.14),(18,12,.28),wood)
    box('BackWall',(0,4.5,2.8),(18,.22,5.6),plaster)
    box('WallLower',(0,4.35,.55),(18,.08,1.1),teal)
    for x in [-8.7,8.7]:box('SideWall',(x,.5,2.8),(.22,8,5.6),plaster)
    for x in [-7.5,-2.5,2.5,7.5]:
        box('WindowFrame',(x,4.31,3.65),(3.6,.18,1.6),teal)
        box('WindowGlass',(x,4.19,3.65),(3.36,.06,1.38),glass)
        for dx in [-.56,.56]:box('Mullion',(x+dx,4.14,3.65),(.065,.05,1.42),cream)
        box('WindowSill',(x,4.07,2.86),(3.78,.32,.12),wood)
    for x in [-5.5,0,5.5]:
        box('TableTop',(x,.62,1.25),(3.4,1.55,.12),wood)
        for dx in [-1.45,1.45]:
            for dy in [-.6,.6]:box('TableLeg',(x+dx,.62+dy,.62),(.13,.13,1.21),metal)
        box('TableApron',(x,.62,.99),(3.15,1.36,.2),teal)
        # industrial cabinet behind every station
        box('Cabinet',(x,3.4,.85),(3.6,.75,1.7),teal)
        for dx in [-1.12,0,1.12]:
            box('Drawer',(x+dx,2.99,.9),(1.03,.06,.67),cream)
            box('DrawerHandle',(x+dx,2.91,.91),(.28,.08,.045),metal)
        for k in range(5):
            cx=x-1.25+k*.58
            cylinder('SampleBottle',(cx,3.28,1.88),.12,.34,glass if k%2 else cream)
            cylinder('BottleLid',(cx,3.28,2.08),.124,.07,metal)
        box('Shelf',(x,3.85,2.38),(3.5,.52,.09),wood)
        for k in range(6):
            xx=x-1.25+k*.49
            box('ArchiveBinder',(xx,3.72,2.68),(.33,.31,.49),[teal,red,blue,cream][k%4],.012)
    # First station: failing paper and experiment board.
    box('TestBoard',(-5.5,.82,2.44),(2.55,.13,2.24),teal)
    box('BoardFrameTop',(-5.5,.73,3.57),(2.65,.1,.09),metal)
    text('Date1968','1968',(-5.5,.73,3.29),.26,white)
    text('TestLabel','ADHESIVE TEST',(-5.5,.73,2.98),.18,white)
    note=box('FallingNote',(-5.5,.69,2.54),(.72,.028,.72),yellow,.008)
    text('WeakLabel','LOW TACK',(-5.5,.72,1.64),.18,white)
    # Same initial and final position; visible slip and restore are illustrative demonstrations.
    for t,z,angle in [(0,2.54,0),(.32,2.54,0),(1.32,1.44,.30),(2.1,1.36,.63),(5.2,1.36,.63),(7.0,2.54,0),(8.0,2.54,0),(35,2.54,0),(41,2.54,0)]:
        key(note,t,(-5.5,.69,z),(0,angle,0))
    for j in range(3):
        cylinder('GlueJar',(-6.55+j*.30,.20,1.50),.105,.37,glue)
        cylinder('JarCap',(-6.55+j*.30,.20,1.72),.11,.07,metal)
    # Central station: large open book, with a loose and a reusable bookmark.
    box('BookBase',(0,.50,1.39),(2.33,1.08,.14),red)
    for side in [-1,1]:
        p=box('PageBlock',(side*.55,.49,1.49),(1.08,1.00,.13),ivory,.018)
        p.rotation_euler.y=side*.10
        for k in range(11):
            box('PrintedLine',(side*.55,-.0+k*.078,1.565),( .75 if k%3 else .59,.018,.005),dark,.002)
    # Raised readable page panel for the camera demonstration (symbolic, not literal historic book).
    box('BookDisplay',(0,.90,2.38),(2.36,.13,1.58),red)
    for side in [-1,1]:
        box('DisplayPage',(side*.57,.81,2.38),(1.08,.035,1.46),ivory,.018)
        for j in range(8):box('PageLine',(side*.57,.78,1.87+j*.13),(.77 if j%3 else .59,.008,.023),dark,.003)
    loose=box('LooseBookmark',(-.35,.755,2.73),(.26,.028,.82),cream,.009)
    for t,z,rot in [(0,2.73,0),(12,2.73,0),(14,2.73,0),(15.6,1.48,.55),(18.8,1.48,.55),(41,1.48,.55)]:key(loose,t,(-.35,.755,z),(0,rot,0))
    sticky=box('ReusableBookmark',(.43,.75,1.70),(.32,.035,.78),yellow,.009)
    for t,z,y,ang in [(0,1.7,.75,0),(19,1.7,.75,0),(21,2.72,.745,0),(23,2.72,.745,0),(24,2.88,.23,-.40),(25.4,2.72,.745,0),(27,2.72,.745,0),(41,2.72,.745,0)]:key(sticky,t,(.43,y,z),(0,ang,0))
    text('BookLabel','A BOOKMARK THAT STAYS',(0,.77,3.35),.17,white)
    # Final station: paper pad, memo wall and symbolic 1980 launch.
    box('MemoBoard',(5.5,.86,2.52),(2.9,.13,2.36),teal)
    text('LaunchDate','1980',(5.5,.77,3.36),.34,white)
    memo=[]
    for j in range(6):
        x=4.72+(j%3)*.78;z=1.97+(j//3)*.69
        o=box('MemoNote'+str(j),(x,.76,z),(.60,.035,.58),[yellow,pink,yellow][j%3],.009)
        for t,y in [(0,1.1),(26.8+j*.32,1.1),(27.5+j*.32,.76),(41,.76)]:key(o,t,(x,y,z))
        for k in range(3):box('MemoLine',(x,.733,z+.14-k*.10),(.39,.006,.018),dark,.002)
        memo.append(o)
    for j in range(8):box('PaperPad',(5.5,-.0,1.33+j*.025),(1.04,.78,.023),yellow,.005)
    text('FinalLabel','REMOVABLE. REUSABLE.',(5.5,.75,1.47),.17,white)
    # Recover actual character silhouette from evaluated V3 meshes, not a replacement design.
    actors=[]
    for tag,x in [('Luka',-7.20),('Keeper',-1.95)]:
        orig=next(o for o in src.objects if o.name.split('.')[0]=='LUKA12_'+tag+'_Root')
        base=orig.evaluated_get(dg).matrix_world.translation.copy()
        root=empty(tag+'_Root',(x,-.25,0));root.scale=(.78,.78,.78)
        hp=next(o for o in src.objects if o.name.split('.')[0]=='LUKA12_'+tag+'_Head').evaluated_get(dg).matrix_world.translation-base
        head=empty(tag+'_HeadPivot',(0,0,0));head.parent=root;head.location=hp
        arms={}
        for k in range(2):
            side=-1 if k==0 else 1
            pivot=empty(tag+'_ArmPivot'+str(k),(0,0,0));pivot.parent=root;pivot.location=(side*.35,-.25,2.12);arms[k]=pivot
        count=0
        for o in src.objects:
            if not (o.name.startswith('LUKA12_'+tag+'_') or o.name.startswith('LUKA14_'+tag+'_')) or o.hide_render or o.type!='MESH':continue
            e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,depsgraph=dg)
            # Convert all points to the root-local evaluated pose, including historical transforms.
            me.transform(Matrix.Translation(-base)@e.matrix_world)
            n=o.name.split('.')[0];p=root
            if o.parent and o.parent.name.split('.')[0]=='LUKA12_'+tag+'_Head':p=head;me.transform(Matrix.Translation(-hp))
            if n.startswith('LUKA14_') and any(a in n for a in ['Arm','Hand']):
                k=int(n[-1]);p=arms[k];me.transform(Matrix.Translation(-p.location))
            ob=link(bpy.data.objects.new('V4_'+n,me));ob.parent=p
            count+=1
        # Mild, purpose-driven gesture changes; feet remain in original grounded standing pose.
        for t,v in [(0,0),(1.5,-.11),(3,.06),(5.5,0),(8,.10),(11.5,0),(19,-.10),(23,.08),(27,0),(35,.04),(38,0),(41,0)]:
            key(head,t,rot=(0,v,0))
        for k,p in arms.items():
            side=-1 if k==0 else 1
            for t,v in [(0,0),(1.5,side*.18),(4,side*.04),(6.5,side*.24),(10,0),(13,side*.12),(17,0),(21,side*.22),(25,side*.10),(28,0),(38,0),(41,0)]:
                key(p,t,rot=(0,v,0))
        actors.append({'name':tag,'meshes':count,'motion':'stationary grounded pose with head and shoulder gestures'})
    src.frame_set(old)
    # Light rig: warm task lights plus cooler window bounce.
    def area(name,loc,target,power,color,size):
        d=bpy.data.lights.new('V4_'+name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size
        o=link(bpy.data.objects.new('V4_'+name,d));o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
    for x in [-5.5,0,5.5]:
        area('TaskKey',(x-1.2,-2.5,4.9),(x,.6,1.8),760,(1,.82,.60),3.2)
        area('WindowFill',(x+1.2,3.8,4.3),(x,0,1.5),430,(.55,.77,1),2.8)
        cylinder('Pendant',(x,.8,4.36),.29,.18,metal)
        cylinder('PendantGlow',(x,.8,4.24),.24,.045,lamp)
        area('PendantLight',(x,.8,4.18),(x,.5,1.4),150,(1,.65,.33),.75)
    area('FrontBounce',(0,-6,4),(0,0,1.5),560,(.83,.92,1),7)
    s.world=bpy.data.worlds.new('V4_LabWorld');s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.19,.25,.37,1);bg.inputs['Strength'].default_value=.45
    # Single continuous camera, smooth move/hold beats, exact loop transform.
    c=bpy.data.cameras.new('V4_ContinuousCamera');cam=link(bpy.data.objects.new('V4_ContinuousCamera',c));s.camera=cam;c.lens=38;c.sensor_fit='VERTICAL';c.sensor_height=32;c.clip_start=.08;c.clip_end=120
    target=empty('CameraTarget',(-5.5,.75,2.48))
    con=cam.constraints.new('TRACK_TO');con.target=target;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
    path=[(0,(-5.5,-4.45,2.67),(-5.5,.7,2.48)),(2.2,(-5.5,-4.45,2.67),(-5.5,.7,2.48)),(5.5,(-6.1,-7.0,2.85),(-6.05,.55,1.93)),(9.5,(-6.1,-7.0,2.85),(-6.05,.55,1.93)),(12,(-.6,-6.8,2.85),(-.55,.6,2.0)),(16,(-.6,-6.8,2.85),(-.55,.6,2.0)),(19,(0,-4.4,2.66),(0,.8,2.36)),(26.8,(0,-4.4,2.66),(0,.8,2.36)),(30,(5.5,-5.5,2.75),(5.5,.8,2.3)),(34.5,(5.5,-5.5,2.75),(5.5,.8,2.3)),(38.8,(-5.5,-4.45,2.67),(-5.5,.7,2.48)),(41,(-5.5,-4.45,2.67),(-5.5,.7,2.48))]
    for t,loc,aim in path:key(cam,t,loc);key(target,t,aim)
    # Camera-local subtitle band. Actual lines are timed guide, not recorded narration.
    captions=[(0,2.2,'A scientist tried to make\nstrong glue.'),(2.2,5.5,'Instead, it barely stuck.'),(5.5,8.6,'Spencer Silver found\nsomething unusual.'),(8.6,12,'It held paper, then let go.\nBut what was it for?'),(12,15.5,'Art Fry kept losing\nhis bookmarks.'),(15.5,19,'Permanent glue would\ndamage the pages.'),(19,22.5,'You see, the weakness\nwas the solution.'),(22.5,27,'Stick it. Peel it.\nUse it again.'),(27,31,'The bookmarks became\nreusable messages.'),(31,35,'Post-it Notes launched\nacross America in 1980.'),(35,38.5,'The flaw made\nthe product useful.'),(38.5,41,'And it began with\nthe opposite goal.')]
    for j,(a,b,body) in enumerate(captions):
        o=text('Subtitle'+str(j),body,(0,0,0),.041,white);o.parent=cam;o.location=(0,-.337,-1.0);o.rotation_euler=(0,0,0)
        o.data.space_line=.90
        for fr,hidden in [(1,True),(max(1,round(a*60)),True),(1+round(a*60),False),(1+round(b*60),True)]:
            o.hide_render=hidden;o.keyframe_insert(data_path='hide_render',frame=fr)
    s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=64;s.eevee.use_raytracing=True;s.eevee.volumetric_samples=16
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=60;s.render.fps_base=1;s.frame_start=1;s.frame_end=2460
    s.view_settings.view_transform='AgX';s.view_settings.exposure=.25
    try:s.view_settings.look='AgX - Medium High Contrast'
    except:pass
    s['production_version']='V4.0-alpha1';s['story']='The Glue That Failed';s['audio']='PROVISIONAL GUIDE ONLY';s['reference_benchmark']='NOT TESTED'
    return s,{'actors':actors,'objects':len(s.objects),'camera_keyframes':len(path),'duration':41,'frames':2460,'path':path,'captions':captions}

