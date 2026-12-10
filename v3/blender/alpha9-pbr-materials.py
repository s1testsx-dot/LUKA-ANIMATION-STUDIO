import bpy
from pathlib import Path
from collections import Counter
def apply(scene,folder):
    specs={
      'road':('dirt',1.6,(.82,.78,.72,1),.65),
      'terrain':('dry_ground_rocks',2.8,(.66,.72,.58,1),.70),
      'meadow':('dry_ground_rocks',2.2,(.42,.53,.31,1),.55),
      'floor':('wood_planks',2.0,(.82,.74,.65,1),.48),
      'wood':('wood_plank_wall',1.7,(.74,.65,.56,1),.55),
      'plaster':('painted_plaster_wall',2.5,(.78,.81,.84,1),.40)}
    mats={};images={}
    for key,(asset,meters,tint,strength) in specs.items():
        mat=bpy.data.materials.new('LUKA_A9_PBR_'+key);mat.use_nodes=True
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='LUKA_PBR_UV';uv.location=(-800,0)
        for j,(suffix,colorspace) in enumerate([('diff','sRGB'),('rough','Non-Color'),('nor_gl','Non-Color')]):
            name=asset+'_'+suffix+'_2k.jpg'
            if name not in images:
                im=bpy.data.images.load(str(folder/'textures_polyhaven'/name),check_existing=False)
                im.colorspace_settings.name=colorspace
                assert tuple(im.size)==(2048,2048),name
                im.pack();images[name]=im
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=images[name];tex.extension='REPEAT';tex.location=(-570,320-j*300)
            nt.links.new(uv.outputs['UV'],tex.inputs['Vector'])
            if suffix=='diff':
                mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=tint;mul.location=(-280,320)
                nt.links.new(tex.outputs['Color'],mul.inputs[1]);nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
            elif suffix=='rough':nt.links.new(tex.outputs['Color'],bs.inputs['Roughness'])
            else:
                n=nt.nodes.new('ShaderNodeNormalMap');n.uv_map='LUKA_PBR_UV';n.inputs['Strength'].default_value=strength;n.location=(-270,-240)
                nt.links.new(tex.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
        mats[key]=mat
    counts=Counter();changed=[]
    for o in list(scene.objects):
        if o.type!='MESH' or not o.data.materials or o.hide_render:continue
        name=o.name.split('.')[0];m=o.data.materials[0];mn=m.name if m else ''
        if any(x in name for x in ['Luka_','Keeper_','Caption','DistantHill','FarRidge']):continue
        if 'Footpath' in name:key='road'
        elif 'Meadow' in name:key='meadow'
        elif 'Hill' in mn:key='terrain'
        elif 'FloorPlank' in name:key='floor'
        elif 'Plaster' in mn:key='plaster'
        elif any(x in mn for x in ['WeatheredWood','Walnut','AgedOak','DarkWood','LUKA12_Oak']):key='wood'
        else:continue
        if o.data.users>1:o.data=o.data.copy()
        mesh=o.data;uv=mesh.uv_layers.get('LUKA_PBR_UV') or mesh.uv_layers.new(name='LUKA_PBR_UV')
        uv.active_render=True;meters=specs[key][1]
        M=o.matrix_world;N=M.to_3x3().inverted_safe().transposed()
        for poly in mesh.polygons:
            normal=N@poly.normal;axis=max(range(3),key=lambda i:abs(normal[i]))
            axes=[(1,2),(0,2),(0,1)][axis]
            if normal[axis]<0:axes=axes[::-1]
            for li in poly.loop_indices:
                p=M@mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv=(p[axes[0]]/meters,p[axes[1]]/meters)
        for slot in range(len(mesh.materials)):
            if slot==0:mesh.materials[slot]=mats[key]
        counts[key]+=1;changed.append(name)
    return {'material_assignments':dict(counts),'objects_changed':len(changed),'packed_images':len(images),'material_count':len(mats),'character_geometry_changed':False}
