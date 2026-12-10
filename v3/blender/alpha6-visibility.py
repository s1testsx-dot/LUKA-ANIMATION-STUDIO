import bpy
def apply(scene):
    ink=bpy.data.materials.new('LUKA_A6_LimbInk')
    ink.use_nodes=True
    nt=ink.node_tree;nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.078,.055,.066,1);em.inputs['Strength'].default_value=1
    out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs['Surface'])
    limbs=[]
    for o in list(scene.objects):
        name=o.name.split('.')[0]
        if o.type=='MESH' and name.startswith(('LUKA14_Luka_','LUKA14_Keeper_')) and any(k in name for k in ('Arm','Leg','Hand','Foot')):
            if o.data.users>1:o.data=o.data.copy()
            o.data.materials.clear();o.data.materials.append(ink)
            limbs.append(o.name)
    # Move captions down from walking legs, retain center alignment and stroke layers.
    captions=[]
    for o in scene.objects:
        if o.type=='FONT' and 'Caption' in o.name and o.parent and o.parent.type=='CAMERA':
            if o.data.users>1:o.data=o.data.copy()
            o.location.y*=1.24
            captions.append(o.name)
    return {'limbs':len(limbs),'captions':len(captions),'ink_linear_rgb':[.078,.055,.066],'caption_y_multiplier':1.24}
