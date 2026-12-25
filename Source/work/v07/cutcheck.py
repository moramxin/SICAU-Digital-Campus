from pathlib import Path
import bpy
D=Path(__file__).resolve().parent
src=(D.parent/'real'/'checkcut5.py').read_text(encoding='utf8')
src=src.replace('166,516,817','166,443,477,524,751,817').replace("D/'qa'/","Path(bpy.data.filepath).parent/'work'/'cutcheck'/")
exec(compile(src,'checkcut5.py','exec'))
