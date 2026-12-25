"""Render both native 1080p releases from the approved V07 camera animation. Blender CLI -P."""
import bpy,sys,time,os
from pathlib import Path
s=bpy.context.scene;r=s.render;e=s.eevee
root=Path(bpy.data.filepath).parent/'Final_1080p'
roof=Path(bpy.data.filepath).name=='SICAU_V07_Roof.blend'
tag='roof' if roof else 'main'
out=root/'work'/tag
out.mkdir(exist_ok=True,parents=True)
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==((433,576,24,1) if roof else (1,960,24,1))
assert s.camera and s.render.engine=='BLENDER_EEVEE' and r.use_motion_blur
assert len([m for m in s.timeline_markers if m.camera])==(2 if roof else 14)
assert not any(o.is_missing for o in s.objects)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
print('Render',tag,s.name,len(s.objects),'Native settings',[(n,getattr(e,n,None)) for n in ('taa_render_samples','shadow_pool_size','shadow_ray_count','shadow_step_count','volumetric_samples','volumetric_shadow_samples','volumetric_tile_size','fast_gi_ray_count','motion_blur_steps')],flush=True)
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1.
r.use_border=False;r.use_overwrite=False;r.use_file_extension=True
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=8
e.taa_render_samples=32
e.shadow_ray_count=max(e.shadow_ray_count,2)
e.shadow_pool_size='1024'
e.fast_gi_ray_count=max(4,e.fast_gi_ray_count)
e.volumetric_samples=max(64,e.volumetric_samples)
e.volumetric_shadow_samples=max(8,e.volumetric_shadow_samples)
r.filepath=str(out/('R' if roof else 'F'))
print('Final',r.engine,r.resolution_x,r.resolution_y,r.resolution_percentage,s.frame_start,s.frame_end,r.fps,r.use_motion_blur,r.motion_blur_shutter,[(n,getattr(e,n,None)) for n in ('taa_render_samples','shadow_pool_size','shadow_ray_count','shadow_step_count','volumetric_samples','volumetric_shadow_samples','volumetric_tile_size','fast_gi_ray_count','motion_blur_steps')],flush=True)
s.frame_set(s.frame_start)
r.use_stamp_filename = False
bpy.ops.render.render(animation=True,scene=s.name)
print('COMPLETED',tag,flush=True)
