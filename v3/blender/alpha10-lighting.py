import bpy, math
from mathutils import Vector
def apply(s):
    if s.world.users>1:s.world=s.world.copy()
    for o in s.objects:
        if o.type=='LIGHT' and o.data.users>1:o.data=o.data.copy()
    # Warm practical sources, lower saturation, cold broad sky and directional shadow.
    settings={
      'LUKA05_LanternLight0':(360,(1,.64,.32),.13),
      'LUKA05_LanternLight1':(210,(1,.58,.29),.14),
      'LUKA05_LanternLight2':(150,(1,.57,.28),.15),
      'LUKA05_Moon':(930,(.56,.70,1),3.8),
      'LUKA05_SoftFill':(110,(.72,.83,1),6.0),
      'LUKA05_WarmKey':(35,(1,.71,.44),2.8),
      'LUKA10_LanternBounce':(90,(1,.69,.39),1.25),
      'LUKA10_BlueRim':(125,(.56,.72,1),4.5),
      'LUKA12_WorkshopKey':(190,(1,.78,.52),2.8),
      'LUKA12_WindowMoon':(550,(.54,.72,1),1.9),
      'LUKA12_BenchLight':(230,(1,.65,.32),.8),
      'LUKA12_WorkshopFill':(45,(.72,.81,1),4.0),
      'LUKA12_TokenLight':(42,(1,.67,.35),.24),
      'LUKA17_HangingLamp':(280,(1,.65,.35),.12)}
    for o in s.objects:
        if o.type!='LIGHT':continue
        name=o.name.split('.')[0]
        if name not in settings:continue
        energy,color,size=settings[name];d=o.data
        d.energy=energy;d.color=color;d.use_shadow=True
        if d.type=='AREA':d.size=size
        elif d.type=='POINT':d.shadow_soft_size=size
        if hasattr(d,'use_shadow_jitter'):d.use_shadow_jitter=True
    for n in s.world.node_tree.nodes:
        if n.type=='BACKGROUND':n.inputs['Strength'].default_value=.50
    e=s.eevee;e.use_raytracing=True;e.use_shadows=True
    e.taa_render_samples=64;e.volumetric_samples=32
    if hasattr(e,'shadow_ray_count'):e.shadow_ray_count=4
    if hasattr(e,'shadow_step_count'):e.shadow_step_count=8
    if hasattr(e,'use_volumetric_shadows'):e.use_volumetric_shadows=True
    if hasattr(e,'ray_tracing_options'):
        q=e.ray_tracing_options;q.use_denoise=True;q.trace_max_roughness=.65
    s.view_settings.view_transform='AgX';s.view_settings.exposure=.30
    # Only change the look if Blender exposes this exact enum value.
    try:s.view_settings.look='AgX - Medium High Contrast'
    except (TypeError,ValueError):pass
    return {'light_count':len(settings),'raytracing':e.use_raytracing,'shadow_ray_count':e.shadow_ray_count,'render_samples':e.taa_render_samples,'look':s.view_settings.look,'exposure':s.view_settings.exposure}
