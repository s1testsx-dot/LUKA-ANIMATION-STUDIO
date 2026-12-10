import bpy
from pathlib import Path
def render_chunk(s,folder,start,end):
    r=s.render;i=r.image_settings
    orig=(s.frame_start,s.frame_end,s.frame_step,s.frame_current,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.fps,r.fps_base,s.eevee.taa_render_samples,s.eevee.volumetric_samples,i.media_type,i.file_format,s.eevee.use_raytracing,r.use_overwrite)
    frames=list(range(start,end+1,4))
    try:
        r.resolution_x=270;r.resolution_y=480;r.resolution_percentage=100;r.fps=60;r.fps_base=1
        s.eevee.taa_render_samples=4;s.eevee.volumetric_samples=8;s.eevee.use_raytracing=False
        i.media_type='IMAGE';i.file_format='PNG';r.use_overwrite=False
        s.frame_start=start;s.frame_end=end;s.frame_step=4;r.filepath=str(folder/'frame_')
        bpy.ops.render.render(animation=True)
        missing=[n for n in frames if not (folder/('frame_%04d.png'%n)).is_file() or (folder/('frame_%04d.png'%n)).stat().st_size<100]
        return {'first':start,'last':end,'expected':len(frames),'missing':missing,'existing':len(frames)-len(missing)}
    finally:
        s.frame_start,s.frame_end,s.frame_step,fr,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.fps,r.fps_base,s.eevee.taa_render_samples,s.eevee.volumetric_samples,media,fmt,s.eevee.use_raytracing,r.use_overwrite=orig
        i.media_type=media;i.file_format=fmt;s.frame_set(fr)
