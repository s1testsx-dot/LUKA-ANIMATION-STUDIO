import bpy,struct
def chunk(s,folder,a,b):
 r=s.render;i=r.image_settings
 old=(s.frame_start,s.frame_end,s.frame_step,s.frame_current,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.fps,r.fps_base,s.eevee.taa_render_samples,s.eevee.volumetric_samples,s.eevee.use_raytracing,i.media_type,i.file_format,r.use_overwrite)
 folder.mkdir(exist_ok=True)
 try:
  r.resolution_x=270;r.resolution_y=480;r.resolution_percentage=100;r.fps=30;r.fps_base=1;s.eevee.taa_render_samples=4;s.eevee.volumetric_samples=8;s.eevee.use_raytracing=False
  i.media_type='IMAGE';i.file_format='PNG';r.use_overwrite=False;s.frame_start=a;s.frame_end=b;s.frame_step=1;r.filepath=str(folder/'frame_')
  bpy.ops.render.render(animation=True)
  ok=[]
  for fr in range(a,b+1):
   p=folder/('frame_%04d.png'%fr)
   if p.is_file():
    with p.open('rb') as q:h=q.read(24)
    if h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(270,480):ok.append(fr)
  return {'first':a,'last':b,'count':len(ok),'expected':b-a+1,'missing':[fr for fr in range(a,b+1) if fr not in ok]}
 finally:
  s.frame_start,s.frame_end,s.frame_step,fr,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.fps,r.fps_base,s.eevee.taa_render_samples,s.eevee.volumetric_samples,s.eevee.use_raytracing,media,fmt,r.use_overwrite=old;i.media_type=media;i.file_format=fmt;s.frame_set(fr)
