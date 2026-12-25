"""Blender -b --factory-startup -P roof_edit.py -- <path to SICAU_Wenjiang_V07.blend>"""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector as V
D=Path(__file__).resolve().parent
target=Path(sys.argv[-1]).resolve()
O=target.parent
assert target.name=='SICAU_Wenjiang_V07.blend'
empty=bpy.context.scene
with bpy.data.libraries.load(str(target),link=True) as (src,out):
    out.scenes=[n for n in src.scenes if n.startswith("02 ")]
linked=out.scenes[0]
sc=linked.copy()
sc.use_fake_user=True
sc.world=linked.world.copy()
for effect in sc.compositor_effects:
    effect.node_group=effect.node_group.copy()
    for n in effect.node_group.nodes:
        if n.type=='R_LAYERS':n.scene=sc
bpy.context.window.scene=sc
bpy.data.scenes.remove(empty)
code=(D/'roof_film.py').read_text(encoding='utf8')
exec(code[code.index('def origin'):code.index('r.image_settings.compression')])
r.resolution_percentage=50;sc.eevee.taa_render_samples=24
r.image_settings.media_type='VIDEO';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.filepath='//Roof_Edit.mp4'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.clip_end=5200;space.clip_start=.10
        space.region_3d.view_perspective='CAMERA'
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
sc.frame_set(433)
assert len(sc.timeline_markers)==2 and not sc.library and not sc.camera.library
for lib in bpy.data.libraries:
    assert Path(lib.filepath).resolve()==target
    lib.filepath='//'+target.name
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'SICAU_V07_Roof.blend'),compress=True,relative_remap=False)
print('LINKED',sc.name,len(sc.objects),flush=True)
