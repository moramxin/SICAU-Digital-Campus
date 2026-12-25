"""Render an actual still sequence at 960x540, retaining all 960 camera, tree and pedestrian samples."""
from pathlib import Path
import bpy,sys
O=Path(bpy.data.filepath).parent
S=bpy.context.scene;r=S.render
q=O/'work/frames'
q.mkdir(exist_ok=True,parents=True)
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=6
r.resolution_percentage=25;S.eevee.taa_render_samples=5;S.eevee.shadow_ray_count=1
S.eevee.shadow_pool_size='512';S.eevee.fast_gi_ray_count=2
S.eevee.volumetric_samples=36;S.eevee.volumetric_shadow_samples=4
r.filepath=str(q/'F')
r.use_overwrite=False
assert (S.frame_start,S.frame_end,r.fps,r.resolution_x,r.resolution_y,r.use_motion_blur)==(1,960,24,3840,2160,True)
S.frame_set(1)
r.use_stamp_filename = False
bpy.ops.render.render(animation=True)
