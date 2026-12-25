import bpy
from pathlib import Path
s=bpy.context.scene
assert s.name.startswith('03 ') and s.frame_start==433 and s.frame_end==576
assert len(s.objects)==13014 and s.render.resolution_percentage==50
assert len(s.timeline_markers)==2 and s.render.use_motion_blur
assert len(bpy.data.libraries)==1 and bpy.data.libraries[0].filepath=='//SICAU_Wenjiang_V07.blend'
assert not any(o.is_missing for o in s.objects)
for effect in s.compositor_effects:
    for n in effect.node_group.nodes:
        if n.type=='R_LAYERS':assert n.scene==s
for f in (433,504,505,576):
    s.frame_set(f)
    assert s.camera.name.startswith('西康楼' if f<505 else '第五教学楼')
    assert s.camera.animation_data and not s.camera.library
    print(f,s.camera.name,list(s.camera.location))
print('Roof scene valid',flush=True)
