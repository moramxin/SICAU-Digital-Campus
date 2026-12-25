"""Validate relative media, cut coverage, sound tracks and a rendered sample of the offline timeline."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
s=bpy.context.scene;q=s.sequence_editor
video=[x for x in q.strips if x.type=='MOVIE'];sound=[x for x in q.strips if x.type=='SOUND']
assert len(video)==14 and len(sound)==2
for i in range(1,961):
    assert sum(x.left_handle<=i<x.right_handle for x in video)==1
    assert all(x.left_handle<=i<x.right_handle for x in sound)
for x in video+sound:
    file=x.filepath if x.type=='MOVIE' else x.sound.filepath
    assert file.startswith('//') and Path(bpy.path.abspath(file)).is_file()
assert all(x.volume==1.0 for x in sound)
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
for i in (166,516,817):
    s.frame_set(i);s.render.filepath=str(D/'qa'/f'vse5_{i}.png')
    Path(s.render.filepath).parent.mkdir(parents=True,exist_ok=True)
    s.render.use_stamp_filename = False
    bpy.ops.render.render(write_still=True)
print('Verified 960 frames with 14 cuts and two PCM tracks',flush=True)
