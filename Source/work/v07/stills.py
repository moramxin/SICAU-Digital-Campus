"""4K proofs including the original trajectory and the technical stills."""
import bpy,runpy,sys
from pathlib import Path
D=Path(__file__).parent
sys.argv=['blender','--','full','443','681','817','249','166','309','380','566','751','79','619','455','804','886']
runpy.run_path(str(D/'test.py'))
sys.argv=['blender','--','full']+['D%02d'%n for n in [1,2,4,5,7,9,10,12,13,14,15,16,18,19,21,23,24,26,29,32,34,35,37]]
runpy.run_path(str(D/'inserts.py'))
