import bpy, math, random
from mathutils import Vector, noise
from math import exp, sin, cos, pi
def apply(s,folder):
    for o in s.objects:
        if any(k in o.name for k in ('LUKA05_NearHill','LUKA05_DistantHill','LUKA10_TerrainRidge')):
            o.hide_render=True;o.hide_viewport=True
    images={}
    for aid in ['rock_face_03','aerial_grass_rock']:
        for key,cs in [('diff','sRGB'),('rough','Non-Color'),('nor_gl','Non-Color')]:
            n=aid+'_'+key+'_2k.jpg'
            im=bpy.data.images.load(str(folder/'textures_polyhaven'/n),check_existing=False);im.colorspace_settings.name=cs
            assert tuple(im.size)==(2048,2048);im.pack();images[(aid,key)]=im
    def material(name,scale,haze):
        m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
        uv=n.new('ShaderNodeUVMap');uv.uv_map='MountainUV'
        geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],sep.inputs[0])
        ramp=n.new('ShaderNodeMapRange');ramp.clamp=True;ramp.inputs['From Min'].default_value=.45;ramp.inputs['From Max'].default_value=.88;l.new(sep.outputs['Z'],ramp.inputs['Value'])
        tex={}
        for aid in ['rock_face_03','aerial_grass_rock']:
            for k in ['diff','rough','nor_gl']:
                t=n.new('ShaderNodeTexImage');t.image=images[(aid,k)];t.extension='REPEAT';l.new(uv.outputs['UV'],t.inputs['Vector']);tex[(aid,k)]=t
        for k in ['diff','rough','nor_gl']:
            mix=n.new('ShaderNodeMixRGB');l.new(ramp.outputs['Result'],mix.inputs[0]);l.new(tex[('rock_face_03',k)].outputs['Color'],mix.inputs[1]);l.new(tex[('aerial_grass_rock',k)].outputs['Color'],mix.inputs[2])
            if k=='diff':
                tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.55,.62,.72,1);l.new(mix.outputs[0],tint.inputs[1])
                atm=n.new('ShaderNodeMixRGB');atm.inputs[0].default_value=haze;atm.inputs[2].default_value=(.075,.12,.205,1);l.new(tint.outputs[0],atm.inputs[1]);l.new(atm.outputs[0],bs.inputs['Base Color'])
                bs.inputs['Emission Color'].default_value=(.065,.10,.17,1);bs.inputs['Emission Strength'].default_value=haze*.30
            elif k=='rough':l.new(mix.outputs[0],bs.inputs['Roughness'])
            else:
                nm=n.new('ShaderNodeNormalMap');nm.uv_map='MountainUV';nm.inputs['Strength'].default_value=.65*(1-haze);l.new(mix.outputs[0],nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal'])
        return m
    def ridge(x,y,seed):
        val=0;freq=.19;am=1
        for i in range(5):
            v=noise.noise(Vector((x*freq+seed,y*freq+seed*.27,seed*.13+i*7.2)),noise_basis='PERLIN_ORIGINAL')
            val+=am*(.58*v+.42*(1-abs(v))-.22);freq*=2.07;am*=.47
        return val
    layers=[
      ('Near',(-27,27,4.8,17.5),181,73,[(-14,11,8.2,7.5,5.8),(15,12.6,6.4,7.8,5.6),(-24,14,10,6,5)],.07,2.6),
      ('Middle',(-44,44,16.3,37),211,81,[(-27,25,15,10,8),(-8,28,10.5,8,9),(10,27,12.8,10,8),(31,27,17.2,8,10)],.24,4.4),
      ('Far',(-90,90,36,85),241,81,[(-58,59,30,19,18),(-24,57,34,15,17),(4,62,26,13,17),(33,58,39,17,18),(68,61,31,18,21)],.60,8.0)]
    out=[]
    for idx,(name,bounds,nx,ny,peaks,haze,scale) in enumerate(layers):
        xmin,xmax,ymin,ymax=bounds;vs=[];faces=[]
        for iy in range(ny):
            ty=iy/(ny-1);y=ymin+(ymax-ymin)*ty
            for ix in range(nx):
                tx=ix/(nx-1);x=xmin+(xmax-xmin)*tx
                # Overlapping irregular peak envelopes, ridged erosion and a ground-level border.
                z=0
                for j,(px,py,h,sx,sy) in enumerate(peaks):
                    warp=1.1*sin(y*.30+j*2)+.6*sin(x*.53+j)
                    xx=(x-px+warp)/sx;yy=(y-py)/sy
                    radial=math.sqrt(xx*xx+yy*yy)
                    v=h*exp(-1.75*radial**1.38)
                    z=max(z,v)
                edge=min(1,tx*10,(1-tx)*10,ty*8,(1-ty)*8);edge=max(0,edge);edge=edge*edge*(3-2*edge)
                detail=ridge(x,y,11+idx*19)
                # Directional gullies with multiple nonuniform wavelengths.
                gull=.14*sin(x*.83+y*.32+1.5*sin(y*.21))+.06*sin(x*2.1-y*.53)
                z=max(0,z*(.87+.32*detail+gull)+detail*.35)*edge-.17
                if idx==0:z*=.78
                vs.append((x,y,z))
        for iy in range(ny-1):
            for ix in range(nx-1):
                i=iy*nx+ix;faces.append((i,i+1,i+1+nx,i+nx))
        me=bpy.data.meshes.new('LUKA_A12_'+name+'_Terrain');me.from_pydata(vs,[],faces);me.update()
        uv=me.uv_layers.new(name='MountainUV')
        for poly in me.polygons:
            poly.use_smooth=True
            for j in poly.loop_indices:
                p=me.vertices[me.loops[j].vertex_index].co
                uv.data[j].uv=(p.x/scale,(p.y+.48*p.z)/scale)
        me.materials.append(material('LUKA_A12_'+name+'_PBR',scale,haze))
        o=bpy.data.objects.new('LUKA_A12_Mountain_'+name,me);s.collection.objects.link(o)
        out.append({'layer':name,'vertices':len(vs),'faces':len(faces),'max_height':round(max(v[2] for v in vs),2)})
    return {'layers':out,'packed_new_maps':len(images),'method':'ridged multiscale heightfield with slope-blended photographic PBR and distance-layer atmospheric tint'}
