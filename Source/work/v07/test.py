import bpy,sys
from pathlib import Path
s=bpy.context.scene;r=s.render
args=sys.argv[sys.argv.index('--')+1:]
O=Path(__file__).resolve().parents[3]
full='full' in args
op=O/('Stills' if full else 'work/'+args[0]);op.mkdir(exist_ok=True,parents=True)
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=14
r.use_motion_blur=False;r.resolution_percentage=100 if full else 30
s.eevee.taa_render_samples=32 if full else 8;s.eevee.shadow_ray_count=2 if full else 1
for i in args:
 if i.isdigit():
    r.use_stamp_filename = False
    s.frame_set(int(i));r.filepath=str(op/('EEVEE_%04d.png'%int(i)));bpy.ops.render.render(write_still=True)
