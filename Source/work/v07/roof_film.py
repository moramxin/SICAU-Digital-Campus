"""Open the published double-scene file in Blender and run with -P roof_film.py for this extra reel."""
import bpy,math,sys
from mathutils import Vector as V
from pathlib import Path
O=Path(bpy.data.filepath).parent;folder=O/'work/roof_reel'
folder.mkdir(parents=True,exist_ok=True)
sc=next(s for s in bpy.data.scenes if s.name.startswith("02 "))
bpy.context.window.scene=sc
def origin(code):
    return next(x.camera for x in sc.timeline_markers if x.camera and x.camera.get('code')==code)
a=origin('D02');b=origin('D05')
sc.timeline_markers.clear()
sc.frame_start=433;sc.frame_end=576
for ref,st,delta,z,dolly,lens,label in [(a,433,.236,3.48,2.34,35,'西康楼 · 晨雾与天线'),(b,505,.255,1.01,1.2,46,'第五教学楼 · 供水机组')]:
    c=ref.copy();c.data=ref.data.copy();c.name=label
    sc.collection.objects.link(c)
    mark=sc.timeline_markers.new(label,frame=st);mark.camera=c
    p=ref.location.copy()
    goal=p+ref.rotation_euler.to_matrix()@V((0,0,-ref.data.dof.focus_distance))
    e=p-goal;ang=math.atan2(e.y,e.x);dist=math.hypot(e.x,e.y)
    c.data.lens=lens;c.data.dof.aperture_fstop=4.5
    for j in [0,9,18,27,36,45,54,63,71]:
        t=j/71;u=2*(.62*t+.38*t*t*(3-2*t))-1
        h=ang+u*delta
        ray=dist-dolly*u
        c.location=goal+V((math.cos(h)*ray,math.sin(h)*ray,e.z-z*u))
        look=goal-c.location
        c.rotation_euler=look.to_track_quat('-Z','Y').to_euler()
        c.data.dof.focus_distance=look.length
        c.keyframe_insert('location',frame=st+j);c.keyframe_insert('rotation_euler',frame=st+j)
        c.data.dof.keyframe_insert('focus_distance',frame=st+j)
    if ref==a:sc.camera=c
sc.name='03  |  西康楼与五教 · 屋顶六秒';sc.frame_set(433)
r=sc.render;r.resolution_percentage=25;r.use_motion_blur=True;r.motion_blur_shutter=.38
sc.eevee.taa_render_samples=6;sc.eevee.shadow_ray_count=1;sc.eevee.shadow_pool_size='512'
sc.eevee.fast_gi_ray_count=2;sc.eevee.volumetric_samples=36;sc.eevee.volumetric_shadow_samples=4
r.image_settings.compression=6;r.filepath=str(folder/'R')
r.use_overwrite=False
r.use_stamp_filename = False
if 'edit' not in sys.argv:bpy.ops.render.render(animation=True,scene=sc.name)
