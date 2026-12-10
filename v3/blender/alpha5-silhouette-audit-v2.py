# LUKA V3 Alpha 5: projected limb separation diagnostic.
# Uses evaluated Blender meshes and the actual shot camera. No scene edits or renders.
import bpy, json, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def audit(scene, step=6):
    ranges=[(361,720),(2521,2880)]
    candidates=(-0.18,-0.12,-0.06,0.0,0.06,0.12,0.18)
    stats={str(v):{'samples':0,'near_overlap':0,'min_distance_px':1e9,'out_of_frame':0} for v in candidates}
    def obj(n):
        return next(o for o in scene.objects if o.name.split('.')[0]==n)
    legs=[obj('LUKA14_Luka_Leg'+str(i)) for i in range(2)]
    old=scene.frame_current
    try:
        for start,end in ranges:
            for frame in range(start,end+1,step):
                scene.frame_set(frame)
                dg=bpy.context.evaluated_depsgraph_get()
                cam=scene.camera
                curves=[]
                for o in legs:
                    e=o.evaluated_get(dg);m=e.to_mesh()
                    try:
                        assert len(m.vertices)==50
                        curves.append([e.matrix_world@((m.vertices[j].co+m.vertices[49-j].co)*0.5) for j in range(10,25)])
                    finally:
                        e.to_mesh_clear()
                for delta in candidates:
                    pr=[]
                    for i,curve in enumerate(curves):
                        sign=2*i-1
                        pts=[world_to_camera_view(scene,cam,p+Vector((0,sign*delta,0))) for p in curve]
                        pr.append([(p.x*scene.render.resolution_x,p.y*scene.render.resolution_y) for p in pts])
                    # sample centerlines only below the upper leg; 12px is a diagnostic, not a pass/fail art threshold.
                    dist=min(math.hypot(a[0]-b[0],a[1]-b[1]) for a in pr[0] for b in pr[1])
                    st=stats[str(delta)];st['samples']+=1
                    st['near_overlap']+=int(dist<12)
                    st['min_distance_px']=min(st['min_distance_px'],dist)
                    st['out_of_frame']+=int(any(x<0 or x>scene.render.resolution_x or y<0 or y>scene.render.resolution_y for line in pr for x,y in line))
    finally:
        scene.frame_set(old)
    for st in stats.values():st['min_distance_px']=round(st['min_distance_px'],4)
    return {'scene':scene.name,'frame_step':step,'ranges':ranges,'threshold_px':12,'metric':'sampled projected lower-leg centerline proximity, not full silhouette or aesthetic QA','candidates':stats}

if __name__=='__main__':
    print(json.dumps(audit(bpy.context.scene),indent=2))
