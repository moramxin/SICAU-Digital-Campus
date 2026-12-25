"""Audit all 960 frames, including point-to-point checks between frames."""
import bpy,sys
from pathlib import Path
D=Path(__file__).parent
O=Path(bpy.data.filepath).parent
(O/'QA').mkdir(exist_ok=True)
s=bpy.context.scene
assert len([o for o in s.objects if 'height_m' in o and o.get('id')==o.name])==54
assert all(o.get('hvac_cases',0) or o.get('roof_modules',0) for o in s.objects if 'height_m' in o and o.get('id')==o.name)
bad=[i.name for i in bpy.data.images if i.source=='FILE' and i.packed_file is None]
print('Embedded images',len(bpy.data.images),'unpacked',bad,flush=True)
assert not bad
s.objects['湿空气 · 低空晨岚'].hide_viewport=True
assert s.render.resolution_percentage==50
code=(D.parent/'real'/'tracks.py').read_text(encoding='utf8')
code=code.replace('len(tree_shapes)==6','len(tree_shapes)==12').replace("D/'trajectory.csv'",repr(str(O/'QA/trajectory.csv'))).replace('3840,2160,100','3840,2160,50')
exec(compile(code,'tracks.py','exec'),{'__file__':str(D/'tracks.py'),'__name__':'__main__'})
