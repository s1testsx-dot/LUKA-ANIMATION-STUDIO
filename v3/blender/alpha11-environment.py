import bpy,random,math
from mathutils import Vector
from math import sin,cos,pi
def apply(s,folder):
    rng=random.Random(11281)
    if s.world.users>1:s.world=s.world.copy()
    nt=s.world.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    old=bg.inputs['Color'].links[0].from_socket if bg.inputs['Color'].is_linked else None
    im=bpy.data.images.load(str(folder/'textures_polyhaven'/'qwantani_night_puresky_2k.hdr'),check_existing=False);im.pack()
    env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=im
    # Normalize the photographic sky's typical upper hemisphere luminance for the stylized exposure.
    import numpy as np
    w,h=im.size;a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)
    lum=a[h//2:,:,:3].mean(axis=2);med=float(np.median(lum));gain=min(50,max(.01,.095/max(med,1e-6)))
    scale=nt.nodes.new('ShaderNodeMixRGB');scale.blend_type='MULTIPLY';scale.inputs[0].default_value=1;scale.inputs[2].default_value=(gain,gain,gain,1)
    nt.links.new(env.outputs['Color'],scale.inputs[1])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.72
    if old:nt.links.new(old,mix.inputs[1])
    else:mix.inputs[1].default_value=(.05,.075,.13,1)
    nt.links.new(scale.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bg.inputs['Color'])
    # Curved, tapered, double-sided blades: single batched mesh, varied heights and colors.
    materials=[]
    for j,col in enumerate([(.055,.082,.036,1),(.095,.133,.051,1),(.16,.18,.075,1),(.25,.22,.085,1),(.045,.065,.033,1)]):
        m=bpy.data.materials.new('LUKA_A11_Grass_'+str(j));m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=col;b.inputs['Roughness'].default_value=.83;materials.append(m)
    vs=[];fs=[];mi=[]
    blade_count=0
    for j in range(2350):
        x=rng.uniform(-17,17)
        side=1 if rng.random()<.8 else -1
        y=side*rng.uniform(2.15,8.2)-.2
        if side<0 and y<-4.1:continue
        if 2.1<x<5.4 and 1.8<y<4.6:continue
        clump=rng.uniform(.65,1.15);n=rng.randrange(5,11)
        for k in range(n):
            bx=x+rng.uniform(-.11,.11);by=y+rng.uniform(-.11,.11)
            z=-.025;h=rng.uniform(.14,.55)*clump;angle=rng.uniform(0,2*pi);bend=rng.uniform(.09,.27)*clump;wid=rng.uniform(.009,.024)
            dx,dy=cos(angle),sin(angle);wx,wy=-dy,dx
            start=len(vs)
            for step in range(5):
                t=step/4;px=bx+dx*bend*t*t;py=by+dy*bend*t*t;pz=z+h*t
                width=wid*(1-t)**.65+.0003
                vs.extend([(px+wx*width,py+wy*width,pz),(px-wx*width,py-wy*width,pz)])
            mat=rng.choices(range(5),[29,26,18,9,18])[0]
            for a in range(4):
                b=start+a*2;fs.append((b,b+1,b+3,b+2));mi.append(mat)
            blade_count+=1
    mesh=bpy.data.meshes.new('LUKA_A11_GrassGeometry');mesh.from_pydata(vs,[],fs);mesh.update()
    for m in materials:mesh.materials.append(m)
    for p,j in zip(mesh.polygons,mi):p.material_index=j
    o=bpy.data.objects.new('LUKA_A11_GrassField',mesh);s.collection.objects.link(o)
    # Small irregular soil stones, with material from the existing terrain.
    stone_mat=next(m for m in bpy.data.materials if m.name.startswith('LUKA_A9_PBR_terrain'))
    # Use a plain rough mineral material for tiny stones rather than UV-less PBR maps.
    m=bpy.data.materials.new('LUKA_A11_Pebbles');m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.16,.13,.09,1);b.inputs['Roughness'].default_value=.91
    vs=[];fs=[]
    for j in range(270):
        x=rng.uniform(-16,16);y=rng.choice([-1,1])*rng.uniform(1.55,3.25)-.2;size=rng.uniform(.015,.085)
        start=len(vs);z=.005
        for k in range(6):
            t=k*pi/3;v=size*rng.uniform(.8,1.2);vs.append((x+v*cos(t),y+v*sin(t),z+rng.uniform(.0,.018)))
        vs.append((x+rng.uniform(-.02,.02),y,z+size*.8))
        for k in range(6):fs.append((start+k,start+(k+1)%6,start+6))
        fs.append(tuple(start+k for k in reversed(range(6))))
    me=bpy.data.meshes.new('LUKA_A11_PebbleGeometry');me.from_pydata(vs,[],fs);me.update();me.materials.append(m)
    ob=bpy.data.objects.new('LUKA_A11_RoadsidePebbles',me);s.collection.objects.link(ob)
    return {'hdri_size':list(im.size),'hdri_median':med,'hdri_gain':gain,'sky_mix':.72,'grass_blades':blade_count,'grass_faces':len(mesh.polygons),'pebbles':270,'new_mesh_objects':2}
