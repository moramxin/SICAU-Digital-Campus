import bpy
from pathlib import Path
s=bpy.context.scene
a=next(c for c in bpy.data.scenes if c!=s)
print('Scenes',len(bpy.data.scenes),s.name,a.name,s.frame_current,a.frame_current,flush=True)
assert s.name.startswith('SICAU') and s.camera and len([m for m in s.timeline_markers if m.camera])==14 and len(s.objects)==12989
assert len(a.objects)==13012 and len(a.timeline_markers)==23 and a.camera.name.startswith('D02')
assert s.render.resolution_percentage==50 and a.render.resolution_percentage==100 and s.world!=a.world
assert not any(i for i in bpy.data.images if i.source=='FILE' and not i.packed_file)
assert s.render.use_motion_blur and s.render.engine=='BLENDER_EEVEE' and not a.render.use_motion_blur
assert all(o.name in a.objects for o in s.objects)
assert (a.frame_start,a.frame_end)==(433,455)
for k in range(433,456):
    a.frame_set(k)
    marker=next(i for i in a.timeline_markers if i.frame==k)
    assert a.camera==marker.camera
for c in [a,s]:
    for eff in c.compositor_effects:
        for n in eff.node_group.nodes:
            if n.type=='R_LAYERS':
                print('Layer scene',c.name,n.scene.name if n.scene else 'none',flush=True)
                assert n.scene is None or n.scene==c
print('Verified 23 photo markers',flush=True)
a.frame_set(433);s.frame_set(443)
if 'render' in __import__('sys').argv:
    output=Path(bpy.data.filepath).parent/'cameraTest';output.mkdir(exist_ok=True)
    for sc,i in [(a,433),(a,446),(s,443)]:
        bpy.context.window.scene=sc
        r=sc.render;r.resolution_percentage=20;r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
        r.use_motion_blur=False;sc.eevee.taa_render_samples=4;sc.frame_set(i)
        r.use_stamp_filename = False
        r.filepath=str(output/('V07_%d.png'%i));bpy.ops.render.render(scene=sc.name,write_still=True)
print('CAMERAS OK',flush=True)
